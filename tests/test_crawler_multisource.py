"""Unit test untuk ekstraksi multi-sumber dan kontrol background pipeline."""

import threading
import unittest

from crawler.crawler import _matches_source_rules, _compile_source_rules, _sleep_with_stop
from crawler.extractor import extract_article
from retrieval.background import BackgroundPipelineManager


class TestMultiSourceAndBackground(unittest.TestCase):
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
        sources = [
            {
                "name": "Bisnis Market",
                "enabled": True,
                "sitemap_urls": [],
                "seed_urls": ["https://market.bisnis.com"],
                "url_pattern": "",
            }
        ]
        rules = _compile_source_rules(sources)
        self.assertTrue(_matches_source_rules("https://market.bisnis.com/read/2026/ihsg-naik", rules))
        self.assertFalse(_matches_source_rules("https://other.example.com/read/2026/ihsg-naik", rules))

    def test_sleep_with_stop_event(self):
        ev = threading.Event()
        ev.set()
        self.assertTrue(_sleep_with_stop(5.0, ev))

    def test_background_manager_add_source_and_settings(self):
        mgr = BackgroundPipelineManager()
        ok, _ = mgr.add_source("Kontan", "https://investasi.kontan.co.id")
        self.assertTrue(ok)
        self.assertEqual(len(mgr.sources), 2)

        ok_bad_regex, msg_bad = mgr.add_source("Bad", "https://example.com", "[unclosed")
        self.assertFalse(ok_bad_regex)
        self.assertIn("regex", msg_bad.lower())

        msg = mgr.apply_search_settings(
            bm25_k1=1.8,
            bm25_b=0.7,
            embed_model="intfloat/multilingual-e5-small",
            embed_max_len=256,
            embed_batch=64,
            rrf_k=40,
            candidates=120,
        )
        self.assertIn("berhasil", msg.lower())


if __name__ == "__main__":
    unittest.main()
