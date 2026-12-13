"""Manajer pipeline background untuk Web UI Streamlit.

Memungkinkan Web UI terbuka seketika sambil menjalankan pemuatan/pembangunan
indeks BM25, Dense FAISS, serta proses crawling multi-sumber di background thread,
lengkap dengan kontrol hentikan crawler dan pembaruan parameter runtime.
"""

from __future__ import annotations

import copy
import re
import threading
import traceback

import config
from crawler.crawler import _count_existing_corpus, run_crawler
from retrieval.bm25 import BM25Retriever, build_or_load_bm25_index, load_corpus
from retrieval.dense import build_or_load_dense_index
from retrieval.hybrid import HybridRetriever


class BackgroundPipelineManager:
    """Mengelola state, konfigurasi runtime, dan background thread untuk crawler, BM25, dan Dense FAISS."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._index_thread: threading.Thread | None = None
        self._crawler_thread: threading.Thread | None = None
        self._crawler_stop_event = threading.Event()

        self.corpus: list[dict] = []
        self.corpus_lookup: dict[str, dict] = {}
        self.url_to_snippet: dict[str, str] = {}
        self.corpus_count: int = _count_existing_corpus()

        self.bm25_state: str = "idle"  # idle | building | ready | empty | error
        self.bm25_error: str = ""
        self.bm25_trace: str = ""
        self.bm25_retriever = None

        self.dense_state: str = "idle"  # idle | building | ready | empty | error
        self.dense_status: str = ""
        self.dense_progress: float = 0.0
        self.dense_error: str = ""
        self.dense_trace: str = ""
        self.dense_retriever = None
        self.hybrid_retriever = None

        self.crawler_state: str = "idle"  # idle | running | stopping | done | error
        self.crawler_status: str = "Siap dijalankan dari Web UI."
        self.crawler_detail: str = ""
        self.crawler_error: str = ""
        self.crawler_saved: int = self.corpus_count
        self.crawler_target: int = int(config.TARGET_DOCS)

        self.sources: list[dict] = copy.deepcopy(getattr(config, "CRAWL_SOURCES", []))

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
                self.bm25_trace = ""
                self.dense_state = "building"
                self.dense_status = "Memuat korpus dan menyiapkan indeks BM25..."
                self.dense_progress = 0.1
                self.dense_error = ""
                self.dense_trace = ""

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
                    self.dense_progress = 0.0
                    self.dense_status = "Korpus kosong. Jalankan crawler terlebih dahulu."
                return

            # Tahap 1: BM25
            try:
                bm25_ret = build_or_load_bm25_index(corpus)
                with self._lock:
                    self.bm25_retriever = bm25_ret
                    self.bm25_state = "ready"
                    self.dense_progress = 0.25
            except Exception as exc:
                with self._lock:
                    self.bm25_state = "error"
                    self.bm25_error = str(exc)
                    self.bm25_trace = traceback.format_exc()
                    self.dense_state = "error"
                    self.dense_error = f"Gagal sebelum Dense: {exc}"
                    self.dense_trace = self.bm25_trace
                return

            # Tahap 2: Dense FAISS + model embedding
            try:
                with self._lock:
                    self.dense_status = f"Membangun/memuat indeks FAISS untuk {len(corpus)} artikel ({config.EMBED_MODEL})..."
                    self.dense_progress = 0.5
                dense_ret = build_or_load_dense_index(corpus)
                if dense_ret.index is not None:
                    with self._lock:
                        self.dense_status = "Memuat bobot model SentenceTransformer ke memori..."
                        self.dense_progress = 0.85
                    _ = dense_ret.model
                hybrid_ret = HybridRetriever(
                    bm25_ret,
                    dense_ret,
                    candidates=int(config.CANDIDATES),
                    k_rrf=int(config.RRF_K),
                )
                with self._lock:
                    self.dense_retriever = dense_ret
                    self.hybrid_retriever = hybrid_ret
                    self.dense_state = "ready"
                    self.dense_progress = 1.0
                    self.dense_status = f"Siap ({len(corpus)} vektor)."
            except Exception as exc:
                with self._lock:
                    self.dense_state = "error"
                    self.dense_error = str(exc)
                    self.dense_trace = traceback.format_exc()
                    self.dense_status = f"Error: {exc}"
        except Exception as exc:
            with self._lock:
                self.bm25_state = "error"
                self.bm25_error = str(exc)
                self.bm25_trace = traceback.format_exc()
                self.dense_state = "error"
                self.dense_error = str(exc)
                self.dense_trace = self.bm25_trace

    def apply_search_settings(
        self,
        bm25_k1: float,
        bm25_b: float,
        embed_model: str,
        embed_max_len: int,
        embed_batch: int,
        rrf_k: int,
        candidates: int,
        confirm_rebuild: bool = False,
    ) -> tuple[bool, str]:
        """Menerapkan parameter search engine secara aman dan memperbarui retriever/indeks."""
        embed_model_clean = (embed_model or "").strip() or config.EMBED_MODEL

        need_dense_rebuild = (
            embed_model_clean != config.EMBED_MODEL
            or int(embed_max_len) != int(config.EMBED_MAX_LEN)
        )
        need_bm25_reinit = (
            float(bm25_k1) != float(config.BM25_K1)
            or float(bm25_b) != float(config.BM25_B)
        )

        if need_dense_rebuild:
            with self._lock:
                if self._index_thread is not None and self._index_thread.is_alive():
                    return False, "Indeks masih sedang dibangun di background. Tunggu hingga selesai sebelum mengubah model Dense."
            if not confirm_rebuild:
                return False, "Perubahan model atau max sequence length akan membangun ulang indeks Dense FAISS. Centang konfirmasi terlebih dahulu."

        config.BM25_K1 = float(bm25_k1)
        config.BM25_B = float(bm25_b)
        config.EMBED_MODEL = embed_model_clean
        config.EMBED_MAX_LEN = int(embed_max_len)
        config.EMBED_BATCH = int(embed_batch)
        config.RRF_K = int(rrf_k)
        config.CANDIDATES = int(candidates)
        config.save_user_settings()

        if need_dense_rebuild:
            for p in (config.PATH_FAISS_INDEX, config.PATH_DENSE_IDS):
                if p.exists():
                    p.unlink()
            with self._lock:
                self.dense_state = "building"
                self.dense_retriever = None
                self.hybrid_retriever = None
            self.ensure_indexing_started(force_rebuild=True)
            return True, "Parameter disimpan. Indeks Dense FAISS sedang dibangun ulang di background."

        with self._lock:
            if need_bm25_reinit and self.bm25_retriever is not None:
                self.bm25_retriever = BM25Retriever(
                    self.bm25_retriever.doc_ids,
                    self.bm25_retriever.corpus_tokens,
                    k1=float(bm25_k1),
                    b=float(bm25_b),
                )
            if self.bm25_retriever is not None and self.dense_retriever is not None:
                self.hybrid_retriever = HybridRetriever(
                    self.bm25_retriever,
                    self.dense_retriever,
                    candidates=int(candidates),
                    k_rrf=int(rrf_k),
                )

        return True, "Parameter search engine berhasil diterapkan secara langsung."

    def set_sources(self, sources: list[dict]) -> None:
        """Memperbarui daftar sumber crawling aktif dan menyimpannya ke disk."""
        with self._lock:
            self.sources = copy.deepcopy(sources)
            config.CRAWL_SOURCES = copy.deepcopy(sources)
        config.save_user_settings()

    def add_source(self, name: str, url: str, url_pattern: str = "") -> tuple[bool, str]:
        """Menambahkan sumber crawling baru (sitemap XML atau halaman indeks berita)."""
        name_clean = (name or "").strip()
        url_clean = (url or "").strip()
        if not name_clean or not url_clean:
            return False, "Nama sumber dan URL wajib diisi."
        if not url_clean.startswith(("http://", "https://")):
            return False, "URL harus diawali http:// atau https://."

        pattern_clean = (url_pattern or "").strip()
        if pattern_clean:
            try:
                re.compile(pattern_clean)
            except re.error as exc:
                return False, f"Pola regex URL tidak valid: {exc}"

        is_sitemap = url_clean.lower().endswith(".xml") or "sitemap" in url_clean.lower()
        new_src = {
            "name": name_clean,
            "enabled": True,
            "sitemap_urls": [url_clean] if is_sitemap else [],
            "seed_urls": [] if is_sitemap else [url_clean],
            "url_pattern": pattern_clean,
        }
        with self._lock:
            self.sources.append(new_src)
            config.CRAWL_SOURCES = copy.deepcopy(self.sources)
        config.save_user_settings()
        return True, f"Sumber '{name_clean}' berhasil ditambahkan."

    def start_crawler(
        self,
        target_docs: int,
        crawl_delay: float,
        max_fetches: int,
        contact_email: str,
        use_corpus_urls: bool = True,
        min_text_len: int | None = None,
        require_ihsg: bool | None = None,
    ) -> tuple[bool, str]:
        """Memulai crawler di background thread dengan batas jeda minimal 2.0 detik."""
        email_clean = (contact_email or "").strip()
        if not email_clean:
            return False, "contact_email wajib diisi sebelum memulai crawler."
        if float(crawl_delay) < 2.0:
            return False, "crawl_delay tidak boleh kurang dari 2.0 detik (aturan etika crawler)."

        min_len = int(config.CRAWL_MIN_TEXT_LEN if min_text_len is None else min_text_len)
        req_ihsg = bool(config.CRAWL_REQUIRE_IHSG if require_ihsg is None else require_ihsg)

        with self._lock:
            if self._crawler_thread is not None and self._crawler_thread.is_alive():
                return False, "Crawler sedang berjalan di background."

            self._crawler_stop_event.clear()
            self.crawler_state = "running"
            self.crawler_error = ""
            self.crawler_status = "Mempersiapkan crawler..."
            self.crawler_detail = f"Target: {target_docs} artikel | Delay: {crawl_delay}s"
            self.crawler_saved = _count_existing_corpus()
            self.crawler_target = int(target_docs)
            sources_snapshot = copy.deepcopy(self.sources)

            self._crawler_thread = threading.Thread(
                target=self._run_crawler_worker,
                args=(
                    int(target_docs),
                    float(crawl_delay),
                    int(max_fetches),
                    email_clean,
                    bool(use_corpus_urls),
                    min_len,
                    req_ihsg,
                    sources_snapshot,
                ),
                name="ihsg-crawler-worker",
                daemon=True,
            )
            self._crawler_thread.start()

        return True, "Crawler dimulai di background."

    def stop_crawler(self) -> tuple[bool, str]:
        """Meminta crawler yang sedang berjalan untuk berhenti secara bersih."""
        with self._lock:
            if self._crawler_thread is None or not self._crawler_thread.is_alive():
                return False, "Crawler sedang tidak berjalan."
            self._crawler_stop_event.set()
            self.crawler_state = "stopping"
            self.crawler_status = "Menghentikan crawler secara bersih..."
        return True, "Permintaan hentikan crawler dikirim."

    def _run_crawler_worker(
        self,
        target_docs: int,
        crawl_delay: float,
        max_fetches: int,
        contact_email: str,
        use_corpus_urls: bool,
        min_text_len: int,
        require_ihsg: bool,
        sources_snapshot: list[dict],
    ) -> None:
        """Worker background untuk menjalankan run_crawler dengan callback progres dan stop_event."""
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
                min_text_len=min_text_len,
                require_ihsg=require_ihsg,
                ui_updater=_ui_updater,
                stop_event=self._crawler_stop_event,
                sources=sources_snapshot,
                update_corpus_urls=False,
            )
            after_count = _count_existing_corpus()
            with self._lock:
                self.corpus_count = after_count
                self.crawler_saved = after_count
                self.crawler_state = "done"

            if after_count > before_count or self.bm25_state != "ready" or self.dense_state != "ready":
                self.ensure_indexing_started(force_rebuild=True)
        except Exception as exc:
            with self._lock:
                self.crawler_state = "error"
                self.crawler_error = str(exc)
                self.crawler_status = f"Crawler gagal: {exc}"

    def get_snapshot(self) -> dict:
        """Mengembalikan salinan state pipeline secara thread-safe untuk UI."""
        with self._lock:
            return {
                "corpus_count": self.corpus_count,
                "corpus_lookup": self.corpus_lookup,
                "url_to_snippet": self.url_to_snippet,
                "bm25_state": self.bm25_state,
                "bm25_error": self.bm25_error,
                "bm25_trace": self.bm25_trace,
                "bm25": self.bm25_retriever,
                "dense_state": self.dense_state,
                "dense_status": self.dense_status,
                "dense_progress": self.dense_progress,
                "dense_error": self.dense_error,
                "dense_trace": self.dense_trace,
                "dense": self.dense_retriever,
                "hybrid": self.hybrid_retriever,
                "crawler_state": self.crawler_state,
                "crawler_status": self.crawler_status,
                "crawler_detail": self.crawler_detail,
                "crawler_error": self.crawler_error,
                "crawler_saved": self.crawler_saved,
                "crawler_target": self.crawler_target,
                "sources": copy.deepcopy(self.sources),
                "is_busy": (
                    self.bm25_state == "building"
                    or self.dense_state == "building"
                    or self.crawler_state in ("running", "stopping")
                ),
            }
