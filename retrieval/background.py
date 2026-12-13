"""Manajer pipeline background untuk Web UI Streamlit.

Memungkinkan Web UI terbuka seketika sambil menjalankan pemuatan/pembangunan
indeks BM25, Dense FAISS, serta proses crawling di background thread.
"""

from __future__ import annotations

import threading
from pathlib import Path

import config
from crawler.crawler import _count_existing_corpus, run_crawler
from retrieval.bm25 import build_or_load_bm25_index, load_corpus
from retrieval.dense import build_or_load_dense_index
from retrieval.hybrid import HybridRetriever


class BackgroundPipelineManager:
    """Mengelola state dan background thread untuk crawler, BM25, dan Dense FAISS."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._index_thread: threading.Thread | None = None
        self._crawler_thread: threading.Thread | None = None

        self.corpus: list[dict] = []
        self.corpus_lookup: dict[str, dict] = {}
        self.url_to_snippet: dict[str, str] = {}
        self.corpus_count: int = _count_existing_corpus()

        self.bm25_state: str = "idle"  # idle | building | ready | empty | error
        self.bm25_error: str = ""
        self.bm25_retriever = None

        self.dense_state: str = "idle"  # idle | building | ready | empty | error
        self.dense_status: str = ""
        self.dense_error: str = ""
        self.dense_retriever = None
        self.hybrid_retriever = None

        self.crawler_state: str = "idle"  # idle | running | done | error
        self.crawler_status: str = "Siap dijalankan dari Web UI."
        self.crawler_detail: str = ""
        self.crawler_saved: int = self.corpus_count
        self.crawler_target: int = int(config.TARGET_DOCS)

    def ensure_indexing_started(self, force_rebuild: bool = False) -> None:
        """Memulai pembangunan/pemuatan indeks di background jika belum berjalan."""
        with self._lock:
            if self._index_thread is not None and self._index_thread.is_alive():
                return
            if not force_rebuild and self.bm25_state == "ready" and self.dense_state == "ready":
                return
            self._index_thread = threading.Thread(
                target=self._run_indexing_worker,
                name="ihsg-index-worker",
                daemon=True,
            )
            self._index_thread.start()

    def _run_indexing_worker(self) -> None:
        """Worker background: muat korpus -> bangun/muat BM25 -> bangun/muat Dense + Hybrid."""
        try:
            with self._lock:
                self.bm25_state = "building"
                self.bm25_error = ""
                self.dense_state = "building"
                self.dense_status = "Menunggu korpus dan indeks BM25..."
                self.dense_error = ""

            corpus = load_corpus()
            corpus_lookup = {doc["id"]: doc for doc in corpus}
            url_to_snippet = {
                doc.get("url", ""): (doc.get("text", "")[:240]).strip()
                for doc in corpus
            }

            with self._lock:
                self.corpus = corpus
                self.corpus_lookup = corpus_lookup
                self.url_to_snippet = url_to_snippet
                self.corpus_count = len(corpus)

            if not corpus:
                with self._lock:
                    self.bm25_state = "empty"
                    self.dense_state = "empty"
                    self.dense_status = "Korpus kosong. Jalankan crawler terlebih dahulu."
                return

            # Tahap 1: BM25 (cepat ~1 detik)
            try:
                bm25_ret = build_or_load_bm25_index(corpus)
                with self._lock:
                    self.bm25_retriever = bm25_ret
                    self.bm25_state = "ready"
            except Exception as exc:
                with self._lock:
                    self.bm25_state = "error"
                    self.bm25_error = str(exc)
                    self.dense_state = "error"
                    self.dense_error = f"Gagal sebelum Dense: {exc}"
                return

            # Tahap 2: Dense FAISS + model embedding (lebih berat)
            try:
                with self._lock:
                    self.dense_status = "Memuat/membangun indeks FAISS dan model multilingual-e5-small..."
                dense_ret = build_or_load_dense_index(corpus)
                if dense_ret.index is not None:
                    with self._lock:
                        self.dense_status = "Memuat bobot model SentenceTransformer..."
                    _ = dense_ret.model
                hybrid_ret = HybridRetriever(bm25_ret, dense_ret)
                with self._lock:
                    self.dense_retriever = dense_ret
                    self.hybrid_retriever = hybrid_ret
                    self.dense_state = "ready"
                    self.dense_status = f"Siap ({len(corpus)} vektor)."
            except Exception as exc:
                with self._lock:
                    self.dense_state = "error"
                    self.dense_error = str(exc)
                    self.dense_status = f"Error: {exc}"
        except Exception as exc:
            with self._lock:
                self.bm25_state = "error"
                self.bm25_error = str(exc)
                self.dense_state = "error"
                self.dense_error = str(exc)

    def start_crawler(
        self,
        target_docs: int,
        crawl_delay: float,
        max_fetches: int,
        contact_email: str,
        use_corpus_urls: bool = True,
    ) -> tuple[bool, str]:
        """Memulai crawler di background thread dan otomatis re-index setelah selesai."""
        email_clean = (contact_email or "").strip()
        if not email_clean:
            return False, "contact_email wajib diisi sebelum memulai crawler."
        if float(crawl_delay) < 2.0:
            return False, "crawl_delay minimal 2.0 detik sesuai etika crawling."

        with self._lock:
            if self._crawler_thread is not None and self._crawler_thread.is_alive():
                return False, "Crawler sedang berjalan di background."

            self.crawler_state = "running"
            self.crawler_status = "Mempersiapkan crawler..."
            self.crawler_detail = f"Target: {target_docs} artikel | Delay: {crawl_delay}s"
            self.crawler_saved = _count_existing_corpus()
            self.crawler_target = int(target_docs)

            self._crawler_thread = threading.Thread(
                target=self._run_crawler_worker,
                args=(int(target_docs), float(crawl_delay), int(max_fetches), email_clean, bool(use_corpus_urls)),
                name="ihsg-crawler-worker",
                daemon=True,
            )
            self._crawler_thread.start()

        return True, "Crawler dimulai di background."

    def _run_crawler_worker(
        self,
        target_docs: int,
        crawl_delay: float,
        max_fetches: int,
        contact_email: str,
        use_corpus_urls: bool,
    ) -> None:
        """Worker background untuk menjalankan run_crawler dengan callback progres."""
        def _ui_updater(
            status_msg: str,
            detail_msg: str = "",
            saved: int | None = None,
            bar_style: str | None = None,
            new_max: int | None = None,
        ) -> None:
            with self._lock:
                self.crawler_status = status_msg
                if detail_msg:
                    self.crawler_detail = detail_msg
                if saved is not None:
                    self.crawler_saved = int(saved)
                    self.corpus_count = max(self.corpus_count, int(saved))
                if new_max is not None:
                    self.crawler_target = max(int(new_max), 1)

        try:
            before_count = _count_existing_corpus()
            run_crawler(
                target_docs=target_docs,
                crawl_delay=crawl_delay,
                max_fetches=max_fetches,
                contact_email=contact_email,
                use_corpus_urls=use_corpus_urls,
                ui_updater=_ui_updater,
            )
            after_count = _count_existing_corpus()
            with self._lock:
                self.corpus_count = after_count
                self.crawler_saved = after_count
                self.crawler_state = "done"

            # Re-index otomatis jika ada artikel baru atau indeks belum siap
            if after_count > before_count or self.bm25_state != "ready" or self.dense_state != "ready":
                self.ensure_indexing_started(force_rebuild=True)
        except Exception as exc:
            with self._lock:
                self.crawler_state = "error"
                self.crawler_status = f"Crawler gagal: {exc}"

    def is_busy(self) -> bool:
        """Mengembalikan True jika ada proses background yang masih aktif."""
        with self._lock:
            return (
                self.bm25_state == "building"
                or self.dense_state == "building"
                or self.crawler_state == "running"
            )

    def get_snapshot(self) -> dict:
        """Mengembalikan salinan state pipeline secara thread-safe untuk UI."""
        with self._lock:
            return {
                "corpus_count": self.corpus_count,
                "corpus_lookup": self.corpus_lookup,
                "url_to_snippet": self.url_to_snippet,
                "bm25_state": self.bm25_state,
                "bm25_error": self.bm25_error,
                "bm25": self.bm25_retriever,
                "dense_state": self.dense_state,
                "dense_status": self.dense_status,
                "dense_error": self.dense_error,
                "dense": self.dense_retriever,
                "hybrid": self.hybrid_retriever,
                "crawler_state": self.crawler_state,
                "crawler_status": self.crawler_status,
                "crawler_detail": self.crawler_detail,
                "crawler_saved": self.crawler_saved,
                "crawler_target": self.crawler_target,
                "is_busy": (
                    self.bm25_state == "building"
                    or self.dense_state == "building"
                    or self.crawler_state == "running"
                ),
            }
