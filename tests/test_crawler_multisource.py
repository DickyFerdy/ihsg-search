"""Unit test untuk ekstraksi multi-sumber, kontrol background pipeline, dan Hybrid 1x pass."""

import copy
import threading
import unittest

import config
from crawler.crawler import _compile_source_rules, _matches_source_rules, _sleep_with_stop
from crawler.extractor import extract_article
from retrieval.background import BackgroundPipelineManager
from retrieval.hybrid import HybridRetriever


class _StubRetriever:
    def __init__(self, results):
        self._results = results
        self.calls = 0

    def search(self, query: str, k: int = 10):
        self.calls += 1
        return self._results[:k]


class TestMultiSourceAndBackground(unittest.TestCase):
    def setUp(self):
        self._saved_config = {
            "BM25_K1": config.BM25_K1,
            "BM25_B": config.BM25_B,
            "EMBED_MODEL": config.EMBED_MODEL,
            "EMBED_MAX_LEN": config.EMBED_MAX_LEN,
            "EMBED_BATCH": config.EMBED_BATCH,
            "RRF_K": config.RRF_K,
            "CANDIDATES": config.CANDIDATES,
            "CRAWL_SOURCES": copy.deepcopy(config.CRAWL_SOURCES),
        }

    def tearDown(self):
        for k, v in self._saved_config.items():
            setattr(config, k, v)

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

    def test_source_rules_matching(self):
        sources = [{"name": "Bisnis", "enabled": True, "sitemap_urls": [], "seed_urls": ["https://market.bisnis.com"], "url_pattern": ""}]
        rules = _compile_source_rules(sources)
        self.assertTrue(_matches_source_rules("https://market.bisnis.com/read/2026/ihsg-naik", rules))
        self.assertFalse(_matches_source_rules("https://other.example.com/read/2026/ihsg-naik", rules))

    def test_sleep_with_stop_event(self):
        ev = threading.Event()
        ev.set()
        self.assertTrue(_sleep_with_stop(5.0, ev))

    def test_background_manager_add_source_and_guards(self):
        mgr = BackgroundPipelineManager()
        ok, _ = mgr.add_source("Kontan", "https://investasi.kontan.co.id")
        self.assertTrue(ok)
        self.assertEqual(len(mgr.sources), 2)

        ok_bad_regex, msg_bad = mgr.add_source("Bad", "https://example.com", "[unclosed")
        self.assertFalse(ok_bad_regex)
        self.assertIn("regex", msg_bad.lower())

        # Mengubah model tanpa confirm_rebuild harus ditolak agar indeks evaluasi aman
        ok_no_confirm, msg_no_confirm = mgr.apply_search_settings(1.5, 0.75, "other/model", 256, 64, 60, 100, confirm_rebuild=False)
        self.assertFalse(ok_no_confirm)
        self.assertIn("konfirmasi", msg_no_confirm.lower())

        ok_apply, msg_apply = mgr.apply_search_settings(1.8, 0.7, config.EMBED_MODEL, config.EMBED_MAX_LEN, 64, 40, 120)
        self.assertTrue(ok_apply)
        self.assertIn("berhasil", msg_apply.lower())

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


if __name__ == "__main__":
    unittest.main()
