"""Unit test untuk ekstraksi multi-sumber, kontrol background pipeline, dan optimasi indeks."""

import copy
import tempfile
import threading
import unittest
from pathlib import Path

import numpy as np

import config
from crawler.crawler import (
    _compile_source_rules,
    _matches_source_rules,
    _sleep_with_stop,
    _source_already_in_queue,
    run_crawler,
)
from crawler.extractor import extract_article
from retrieval.background import BackgroundPipelineManager
from retrieval.bm25 import BM25Retriever
from retrieval.dense import build_or_load_dense_index
from retrieval.hybrid import HybridRetriever


class _StubRetriever:
    def __init__(self, results):
        self._results = results
        self.calls = 0

    def search(self, query: str, k: int = 10):
        self.calls += 1
        return self._results[:k]


class _FakeEmbedModel:
    def __init__(self):
        self.max_seq_length = 256
        self.encoded_counts = []

    def encode(self, texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False):
        self.encoded_counts.append(len(texts))
        rng = np.random.default_rng(42)
        vecs = rng.normal(size=(len(texts), 8)).astype(np.float32)
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        return vecs / np.maximum(norms, 1e-8)


class TestMultiSourceAndBackground(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._saved_config = {
            "CRAWL_DELAY": config.CRAWL_DELAY,
            "BM25_K1": config.BM25_K1,
            "BM25_B": config.BM25_B,
            "EMBED_MODEL": config.EMBED_MODEL,
            "EMBED_MAX_LEN": config.EMBED_MAX_LEN,
            "EMBED_BATCH": config.EMBED_BATCH,
            "RRF_K": config.RRF_K,
            "CANDIDATES": config.CANDIDATES,
            "CRAWL_SOURCES": copy.deepcopy(config.CRAWL_SOURCES),
            "PATH_USER_SETTINGS": config.PATH_USER_SETTINGS,
        }
        config.PATH_USER_SETTINGS = Path(self._tmpdir.name) / "user_settings.json"

    def tearDown(self):
        for k, v in self._saved_config.items():
            setattr(config, k, v)
        self._tmpdir.cleanup()

    def test_extract_article_generic_html(self):
        html = """
        <html>
          <head>
            <meta property="og:title" content="IHSG Menguat Didorong Saham Perbankan" />
            <meta property="article:published_time" content="2026-12-13T08:00:00+07:00" />
          </head>
          <body>
            <article>
              <p>Indeks Harga Saham Gabungan atau IHSG dibuka menguat signifikan pada perdagangan pagi ini di Bursa Efek Indonesia seiring sentimen positif global.</p>
              <p>Sejumlah analis memperkirakan arus dana investor asing masih berpotensi masuk ke saham perbankan berkapitalisasi besar sepanjang pekan ini.</p>
            </article>
          </body>
        </html>
        """
        doc = extract_article(html, "https://market.bisnis.com/read/20261213/7/12345/ihsg-menguat", min_text_len=100)
        self.assertIsNotNone(doc)
        self.assertEqual(doc["title"], "IHSG Menguat Didorong Saham Perbankan")
        self.assertEqual(doc["date"], "2026-12-13T08:00:00+07:00")
        self.assertIn("IHSG", doc["text"])

    def test_source_rules_and_same_domain_detection(self):
        sources = [
            {"name": "Bisnis Market", "enabled": True, "sitemap_urls": [], "seed_urls": ["https://market.bisnis.com/read"], "url_pattern": ""},
            {"name": "Bisnis Finansial", "enabled": True, "sitemap_urls": [], "seed_urls": ["https://market.bisnis.com/finansial"], "url_pattern": ""},
        ]
        rules = _compile_source_rules(sources)
        self.assertTrue(_matches_source_rules("https://market.bisnis.com/read/2026/ihsg-naik", rules))
        self.assertFalse(_matches_source_rules("https://other.example.com/read/2026/ihsg-naik", rules))
        # Kanal baru pada domain yang sama tidak boleh dianggap sudah ada di antrean
        self.assertTrue(_source_already_in_queue(rules[0], ["https://market.bisnis.com/read/1"], set()))
        self.assertFalse(_source_already_in_queue(rules[1], ["https://market.bisnis.com/read/1"], set()))

    def test_sleep_with_stop_event(self):
        ev = threading.Event()
        ev.set()
        self.assertTrue(_sleep_with_stop(5.0, ev))

    def test_background_manager_add_source_settings_and_persistence(self):
        mgr = BackgroundPipelineManager()
        ok, _ = mgr.add_source("Kontan", "https://investasi.kontan.co.id")
        self.assertTrue(ok)
        self.assertEqual(len(mgr.sources), 2)
        self.assertTrue(config.PATH_USER_SETTINGS.exists())

        ok_bad_regex, msg_bad = mgr.add_source("Bad", "https://example.com", "[unclosed")
        self.assertFalse(ok_bad_regex)
        self.assertIn("regex", msg_bad.lower())

        ok_no_confirm, msg_no_confirm = mgr.apply_search_settings(1.5, 0.75, "other/model", 256, 64, 60, 100, confirm_rebuild=False)
        self.assertFalse(ok_no_confirm)
        self.assertIn("konfirmasi", msg_no_confirm.lower())

        ok_apply, _ = mgr.apply_search_settings(1.8, 0.7, config.EMBED_MODEL, config.EMBED_MAX_LEN, 64, 40, 120)
        self.assertTrue(ok_apply)

        # Pastikan load_user_settings() memulihkan nilai yang tersimpan
        config.RRF_K = 999
        config.load_user_settings()
        self.assertEqual(config.RRF_K, 40)

    def test_hybrid_search_with_details_single_pass(self):
        bm25 = _StubRetriever([("d1", 10.0), ("d2", 8.0)])
        dense = _StubRetriever([("d2", 0.9), ("d3", 0.8)])
        hybrid = HybridRetriever(bm25, dense, candidates=10, k_rrf=60)
        fused, breakdown = hybrid.search_with_details("ihsg", k=5)

        self.assertEqual(bm25.calls, 1)
        self.assertEqual(dense.calls, 1)
        self.assertEqual(fused[0][0], "d2")
        self.assertEqual(breakdown["d2"], "BM25 #2 | Dense #1")
        self.assertEqual(breakdown["d1"], "BM25 #1 | Dense -")

    def test_bm25_nlargest_topk(self):
        retriever = BM25Retriever(["d1", "d2", "d3"], [["ihsg", "naik"], ["saham", "turun"], ["ihsg", "ihsg", "menguat"]])
        res = retriever.search("ihsg", k=1)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0][0], "d3")

    def test_dense_incremental_index_addition(self):
        fake_model = _FakeEmbedModel()
        idx_path = Path(self._tmpdir.name) / "faiss.index"
        ids_path = Path(self._tmpdir.name) / "dense_ids.json"

        corpus_v1 = [
            {"id": "d1", "title": "IHSG Naik", "text": "Indeks harga saham gabungan menguat."},
            {"id": "d2", "title": "Saham Bank", "text": "Saham perbankan ikut mendorong IHSG."},
        ]
        build_or_load_dense_index(corpus_v1, index_path=idx_path, ids_path=ids_path, model_instance=fake_model)
        self.assertEqual(fake_model.encoded_counts, [2])

        corpus_v2 = corpus_v1 + [{"id": "d3", "title": "Asing Net Buy", "text": "Investor asing mencatat beli bersih."}]
        ret_v2 = build_or_load_dense_index(corpus_v2, index_path=idx_path, ids_path=ids_path, model_instance=fake_model)
        # Hanya 1 dokumen baru yang di-encode secara inkremental
        self.assertEqual(fake_model.encoded_counts, [2, 1])
        self.assertEqual(ret_v2.index.ntotal, 3)

    def test_crawl_delay_minimum_enforced_and_clamped(self):
        mgr = BackgroundPipelineManager()
        ok, msg = mgr.start_crawler(
            target_docs=10,
            crawl_delay=0.5,
            max_fetches=20,
            contact_email="test@example.com",
        )
        self.assertFalse(ok)
        self.assertIn("2.0", msg)

        with self.assertRaises(ValueError):
            run_crawler(
                target_docs=10,
                crawl_delay=1.0,
                max_fetches=20,
                contact_email="test@example.com",
            )

        config.PATH_USER_SETTINGS.write_text('{"CRAWL_DELAY": 0.2}', encoding="utf-8")
        config.load_user_settings()
        self.assertEqual(config.CRAWL_DELAY, 2.0)


if __name__ == "__main__":
    unittest.main()
