"""Antarmuka web interaktif berbasis Streamlit untuk mesin pencari berita IHSG.

Mendukung startup instan dengan pembangunan indeks dan crawler di background,
tab Pengaturan lengkap (BM25, Dense, RRF, Crawler, Multi-Sumber), tombol hentikan
crawler, top-k hingga 100, auto-sync metode pencarian, serta mode demo kelas.
"""

import html as html_lib
import re
import time
from pathlib import Path

import pandas as pd
import streamlit as st

import config
from preprocess.text import preprocess
from retrieval.background import BackgroundPipelineManager
from retrieval.hybrid import cari

METHOD_OPTIONS = [
    "Bandingkan Semua (3 Kolom)",
    "Hybrid RRF",
    "BM25 Okapi",
    "Dense FAISS",
]

METHOD_MAP = {
    "Hybrid RRF": "hybrid_rrf",
    "BM25 Okapi": "bm25",
    "Dense FAISS": "dense",
}

EXAMPLE_QUERIES = [
    "IHSG anjlok",
    "suku bunga Bank Indonesia",
    "IPO saham baru di BEI",
    "asing net sell saham",
    "harga minyak dan komoditas",
]

st.set_page_config(
    page_title="Pencarian berita IHSG",
    page_icon=":material/search:",
    layout="wide",
)

st.session_state.setdefault("query_input", "")
st.session_state.setdefault("active_query", "")
st.session_state.setdefault("active_method", "Hybrid RRF")
st.session_state.setdefault("active_k", 10)

# Terapkan sinkronisasi pengaturan crawler sebelum widget sidebar dibuat
_pending_sync = st.session_state.pop("_pending_crawl_sync", None)
if _pending_sync:
    for _sync_key, _sync_val in _pending_sync.items():
        st.session_state[_sync_key] = _sync_val


@st.cache_resource(max_entries=1)
def get_pipeline_manager() -> BackgroundPipelineManager:
    """Mengembalikan singleton manager untuk pipeline background."""
    manager = BackgroundPipelineManager()
    manager.ensure_indexing_started()
    return manager


@st.cache_data(max_entries=4)
def load_eval_table(path_str: str) -> tuple[pd.DataFrame | None, str | None]:
    """Membaca tabel evaluasi CSV secara aman, mengembalikan (DataFrame, pesan_error)."""
    path = Path(path_str)
    if not path.exists():
        return None, None
    try:
        return pd.read_csv(path), None
    except (pd.errors.EmptyDataError, pd.errors.ParserError, OSError, ValueError) as exc:
        return None, f"Gagal membaca {path.name}: {exc}"


def render_loading_state(title: str, detail: str = "", progress: float | None = None) -> None:
    """Menampilkan indikator loading yang rapi dan konsisten selama proses background berjalan."""
    with st.container(border=True):
        st.info(f"**{title}**", icon=":material/hourglass_top:")
        if progress is not None:
            st.progress(min(max(float(progress), 0.0), 1.0))
        if detail:
            st.caption(detail)
        st.caption("Tampilan akan diperbarui otomatis setelah selesai.")


def render_error_state(
    title: str,
    error_msg: str,
    trace: str = "",
    retry_label: str | None = None,
    on_retry=None,
    key: str = "err_retry",
) -> None:
    """Menampilkan pesan error yang rapi beserta detail teknis opsional dan tombol coba lagi."""
    st.error(f"**{title}:** {error_msg}", icon=":material/error:")
    if trace:
        with st.expander("Detail teknis", expanded=False):
            st.code(trace)
    if retry_label and on_retry is not None:
        if st.button(retry_label, key=key, icon=":material/refresh:"):
            on_retry()
            st.rerun()


def format_tanggal(raw_date: str) -> str:
    """Merapikan format stempel waktu ISO untuk tampilan antarmuka."""
    if not raw_date or raw_date == "-":
        return "-"
    cleaned = raw_date.strip().replace("T", " ")
    return cleaned[:16] if len(cleaned) >= 16 else cleaned


def highlight_terms(text: str, terms: list[str]) -> str:
    """Menyorot kata kunci kueri pada teks dengan tag <mark> secara aman."""
    escaped = html_lib.escape(text or "")
    clean_terms = sorted({t for t in terms if len(t) >= 2}, key=len, reverse=True)
    if not clean_terms:
        return escaped
    pattern = re.compile(r"(" + "|".join(re.escape(t) for t in clean_terms) + r")", re.IGNORECASE)
    return pattern.sub(r"<mark style='padding:0 2px;border-radius:3px;'>\1</mark>", escaped)


def _extract_highlight_words(query: str) -> list[str]:
    """Menggabungkan kata kueri asli dan token hasil praproses untuk penyorotan."""
    raw_words = re.findall(r"[a-zA-Z0-9]+", query.lower())
    proc_words = preprocess(query)
    return list(dict.fromkeys(raw_words + proc_words))


def run_single_search(snap: dict, query: str, method_label: str, k: int) -> tuple[pd.DataFrame, float]:
    """Menjalankan pencarian pada satu metode menggunakan snapshot retriever yang siap."""
    metode = METHOD_MAP[method_label]
    start = time.perf_counter()
    results_df = cari(
        query=query,
        metode=metode,
        k=k,
        bm25_retriever=snap["bm25"],
        dense_retriever=snap["dense"],
        hybrid_retriever=snap["hybrid"],
        corpus_lookup=snap["corpus_lookup"],
    )
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    if not results_df.empty:
        url_map = snap["url_to_snippet"]
        results_df = results_df.copy()
        results_df["cuplikan"] = results_df["url"].map(
            lambda u: (url_map.get(u, "") + "...") if url_map.get(u, "") else "-"
        )
        results_df = results_df[["rank", "skor", "tanggal", "judul", "cuplikan", "url"]]

    return results_df, elapsed_ms


def _get_rrf_rank_breakdown(snap: dict, query: str) -> dict[str, str]:
    """Menghitung asal peringkat BM25 & Dense untuk tiap doc_id pada mode Hybrid."""
    if snap["bm25"] is None or snap["dense"] is None:
        return {}
    bm25_res = snap["bm25"].search(query, k=config.CANDIDATES)
    dense_res = snap["dense"].search(query, k=config.CANDIDATES)
    bm25_ranks = {doc_id: rank for rank, (doc_id, _) in enumerate(bm25_res, start=1)}
    dense_ranks = {doc_id: rank for rank, (doc_id, _) in enumerate(dense_res, start=1)}

    all_ids = set(bm25_ranks) | set(dense_ranks)
    breakdown = {}
    for doc_id in all_ids:
        b_str = f"BM25 #{bm25_ranks[doc_id]}" if doc_id in bm25_ranks else "BM25 -"
        d_str = f"Dense #{dense_ranks[doc_id]}" if doc_id in dense_ranks else "Dense -"
        breakdown[doc_id] = f"{b_str} | {d_str}"
    return breakdown


def _apply_example() -> None:
    """Mengisi kotak pencarian ketika pengguna memilih salah satu contoh kueri."""
    chosen = st.session_state.get("example_query")
    if chosen:
        st.session_state["query_input"] = chosen
        st.session_state["active_query"] = chosen


def _render_result_cards(
    results_df: pd.DataFrame,
    hl_words: list[str],
    url_to_docid: dict[str, str] | None = None,
    rrf_breakdown: dict[str, str] | None = None,
    compact: bool = False,
) -> None:
    """Merender hasil pencarian dalam format kartu dengan highlight kata kunci."""
    for _, row in results_df.iterrows():
        with st.container(border=True):
            meta_parts = [
                f"Peringkat #{int(row['rank'])}",
                f"Tanggal: {format_tanggal(str(row['tanggal']))}",
                f"Skor: {float(row['skor']):.4f}",
            ]
            if url_to_docid and rrf_breakdown:
                doc_id = url_to_docid.get(row["url"], "")
                if doc_id in rrf_breakdown:
                    meta_parts.append(rrf_breakdown[doc_id])

            st.caption(" | ".join(meta_parts))
            st.markdown(highlight_terms(str(row["judul"]), hl_words), unsafe_allow_html=True)
            if not compact:
                st.markdown(
                    f"<div style='font-size:0.9rem;opacity:0.88;margin-bottom:6px;'>"
                    f"{highlight_terms(str(row['cuplikan']), hl_words)}</div>",
                    unsafe_allow_html=True,
                )
            st.link_button(
                "Baca di sumber asli",
                row["url"],
                icon=":material/open_in_new:",
            )


def _render_live_status_content(snap: dict) -> None:
    """Merender metrik artikel terindeks, status retriever, dan progres crawler."""
    st.metric("Artikel terindeks", f"{snap['corpus_count']:,}")

    bm25_label = {
        "ready": "Siap digunakan",
        "building": "Membangun indeks...",
        "empty": "Menunggu korpus",
        "error": f"Error: {snap['bm25_error']}",
    }.get(snap["bm25_state"], "Menunggu")

    dense_label = {
        "ready": "Siap digunakan",
        "building": snap["dense_status"] or "Membangun di background...",
        "empty": "Menunggu korpus",
        "error": f"Error: {snap['dense_error']}",
    }.get(snap["dense_state"], "Menunggu")

    st.markdown(
        f"- **BM25 Okapi:** {bm25_label} (`k1={config.BM25_K1}`, `b={config.BM25_B}`)\n"
        f"- **Dense FAISS:** {dense_label}\n"
        f"- **Hybrid RRF:** `k={config.RRF_K}`, `candidates={config.CANDIDATES}`"
    )

    if snap["crawler_state"] in ("running", "stopping", "done", "error"):
        target_val = max(int(snap["crawler_target"]), 1)
        saved_val = min(max(int(snap["crawler_saved"]), 0), target_val)
        st.progress(saved_val / target_val, text=f"Crawler: {saved_val}/{target_val} artikel")
        st.caption(snap["crawler_status"])
        if snap["crawler_detail"]:
            st.caption(snap["crawler_detail"])

    if snap["is_busy"]:
        st.info("Sinkronisasi otomatis aktif selama proses background berjalan.", icon=":material/sync:")


@st.fragment(run_every=1.5)
def _render_live_status_polling(manager: BackgroundPipelineManager) -> None:
    """Fragment polling otomatis setiap 1.5 detik saat ada proses background aktif."""
    live_snap = manager.get_snapshot()
    _render_live_status_content(live_snap)
    if not live_snap["is_busy"] and st.session_state.get("_was_busy"):
        st.session_state["_was_busy"] = False
        st.rerun(scope="app")


def _render_sidebar(manager: BackgroundPipelineManager, snap: dict) -> None:
    """Merender status sistem real-time dan kontrol crawler background di sidebar."""
    with st.sidebar:
        st.subheader("Status sistem")
        if snap["is_busy"]:
            st.session_state["_was_busy"] = True
            _render_live_status_polling(manager)
        else:
            st.session_state["_was_busy"] = False
            _render_live_status_content(snap)

        st.divider()
        is_crawling = snap["crawler_state"] in ("running", "stopping")
        with st.expander("Crawler korpus (Background)", expanded=is_crawling):
            c_email = st.text_input("contact_email", value=config.CONTACT_EMAIL, key="bg_crawl_email")
            c_target = st.number_input("target_docs", min_value=1, max_value=100000, value=int(config.TARGET_DOCS), step=50, key="bg_crawl_target")
            c_delay = st.number_input("crawl_delay (detik)", min_value=0.0, max_value=60.0, value=float(config.CRAWL_DELAY), step=0.2, key="bg_crawl_delay")
            c_max_fetch = st.number_input("max_fetches", min_value=1, max_value=100000, value=int(config.MAX_FETCHES), step=100, key="bg_crawl_max_fetch")
            c_repro = st.checkbox("Gunakan corpus_urls.txt (Mode Reproduksi)", value=True, key="bg_crawl_repro")

            col_start, col_stop = st.columns(2)
            with col_start:
                if st.button(
                    "Mulai",
                    type="primary",
                    icon=":material/cloud_download:",
                    disabled=is_crawling,
                    use_container_width=True,
                ):
                    ok, msg = manager.start_crawler(
                        target_docs=int(c_target),
                        crawl_delay=float(c_delay),
                        max_fetches=int(c_max_fetch),
                        contact_email=c_email,
                        use_corpus_urls=bool(c_repro),
                    )
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            with col_stop:
                if st.button(
                    "Stop",
                    type="secondary",
                    icon=":material/stop_circle:",
                    disabled=not is_crawling,
                    use_container_width=True,
                ):
                    ok, msg = manager.stop_crawler()
                    if ok:
                        st.warning(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        st.divider()
        active_src_names = [s["name"] for s in snap["sources"] if s.get("enabled", True)]
        st.caption(f"Sumber aktif ({len(active_src_names)}): {', '.join(active_src_names) or '-'}")


def _render_settings_tab(manager: BackgroundPipelineManager, snap: dict) -> None:
    """Merender tab Pengaturan lengkap untuk Search Engine, Crawler, dan Multi-Sumber."""
    st.subheader("Pengaturan Search Engine")
    with st.form("search_settings_form", border=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**BM25 Okapi**")
            bm25_k1 = st.number_input("BM25 k1", min_value=0.1, max_value=5.0, value=float(config.BM25_K1), step=0.1)
            bm25_b = st.number_input("BM25 b", min_value=0.0, max_value=1.0, value=float(config.BM25_B), step=0.05)

        with col2:
            st.markdown("**Dense FAISS**")
            embed_model = st.text_input("Model Embedding", value=str(config.EMBED_MODEL))
            embed_max_len = st.number_input("Max Sequence Length", min_value=64, max_value=512, value=int(config.EMBED_MAX_LEN), step=32)
            embed_batch = st.number_input("Batch Size Embedding", min_value=8, max_value=256, value=int(config.EMBED_BATCH), step=8)

        with col3:
            st.markdown("**Hybrid RRF**")
            rrf_k = st.number_input("RRF k", min_value=1, max_value=200, value=int(config.RRF_K), step=5)
            candidates = st.number_input("Kandidat per Retriever", min_value=10, max_value=500, value=int(config.CANDIDATES), step=10)

        btn_col1, btn_col2 = st.columns([2, 1])
        with btn_col1:
            save_search_btn = st.form_submit_button("Simpan & Terapkan Parameter Search Engine", type="primary", use_container_width=True)
        with btn_col2:
            reset_search_btn = st.form_submit_button("Reset Default", use_container_width=True)

    if save_search_btn:
        msg = manager.apply_search_settings(
            bm25_k1=bm25_k1,
            bm25_b=bm25_b,
            embed_model=embed_model,
            embed_max_len=int(embed_max_len),
            embed_batch=int(embed_batch),
            rrf_k=int(rrf_k),
            candidates=int(candidates),
        )
        st.success(msg)
        st.rerun()

    if reset_search_btn:
        msg = manager.apply_search_settings(
            bm25_k1=1.5,
            bm25_b=0.75,
            embed_model="intfloat/multilingual-e5-small",
            embed_max_len=256,
            embed_batch=64,
            rrf_k=60,
            candidates=100,
        )
        st.info("Parameter search engine dikembalikan ke default.")
        st.rerun()

    st.subheader("Pengaturan Crawler & Filter Artikel")
    with st.form("crawler_settings_form", border=True):
        cc1, cc2 = st.columns(2)
        with cc1:
            set_email = st.text_input("Contact Email (User-Agent)", value=str(config.CONTACT_EMAIL))
            set_target = st.number_input("Target Dokumen", min_value=1, max_value=100000, value=int(config.TARGET_DOCS), step=100)
            set_delay = st.number_input("Crawl Delay (detik, bebas mulai 0.0)", min_value=0.0, max_value=60.0, value=float(config.CRAWL_DELAY), step=0.2)
        with cc2:
            set_max_fetch = st.number_input("Max Fetches per Sesi", min_value=1, max_value=100000, value=int(config.MAX_FETCHES), step=100)
            set_min_len = st.number_input("Panjang Minimal Teks (karakter)", min_value=50, max_value=5000, value=int(getattr(config, "CRAWL_MIN_TEXT_LEN", 300)), step=50)
            set_req_ihsg = st.checkbox("Wajib mengandung kata kunci IHSG / Indeks Harga Saham Gabungan", value=bool(getattr(config, "CRAWL_REQUIRE_IHSG", True)))

        if st.form_submit_button("Simpan Pengaturan Crawler", type="primary"):
            email_clean = set_email.strip()
            config.CONTACT_EMAIL = email_clean
            config.TARGET_DOCS = int(set_target)
            config.CRAWL_DELAY = float(set_delay)
            config.MAX_FETCHES = int(set_max_fetch)
            config.CRAWL_MIN_TEXT_LEN = int(set_min_len)
            config.CRAWL_REQUIRE_IHSG = bool(set_req_ihsg)
            # Jadwalkan sinkronisasi ke widget sidebar pada awal rerun berikutnya
            st.session_state["_pending_crawl_sync"] = {
                "bg_crawl_email": email_clean,
                "bg_crawl_target": int(set_target),
                "bg_crawl_delay": float(set_delay),
                "bg_crawl_max_fetch": int(set_max_fetch),
            }
            st.session_state["_crawler_settings_saved"] = True
            st.rerun()

    if st.session_state.pop("_crawler_settings_saved", False):
        st.success("Pengaturan crawler berhasil diperbarui dan disinkronkan ke sidebar.")

    st.subheader("Sumber Crawling (Multi-Sumber)")
    sources = snap["sources"]
    updated_sources = []
    for idx, src in enumerate(sources):
        with st.container(border=True):
            sc1, sc2 = st.columns([4, 1])
            with sc1:
                enabled = st.checkbox(
                    f"**{src['name']}**",
                    value=bool(src.get("enabled", True)),
                    key=f"src_enabled_{idx}",
                )
                urls_preview = ", ".join(list(src.get("sitemap_urls") or []) + list(src.get("seed_urls") or []))
                st.caption(f"URL: `{urls_preview}` | Pola Regex: `{src.get('url_pattern') or '(otomatis per domain)'}`")
            with sc2:
                keep = True
                if idx > 0:
                    if st.button("Hapus", key=f"src_del_{idx}", icon=":material/delete:", use_container_width=True):
                        keep = False
            if keep:
                src_copy = dict(src)
                src_copy["enabled"] = enabled
                updated_sources.append(src_copy)

    if updated_sources != sources:
        manager.set_sources(updated_sources)
        st.rerun()

    with st.form("add_source_form", border=True):
        st.markdown("**Tambah Sumber Crawling Baru**")
        new_name = st.text_input("Nama sumber", placeholder="Contoh: Bisnis Market / Kontan Investasi")
        new_url = st.text_input("URL Sitemap XML atau Halaman Awal Berita", placeholder="Contoh: https://market.bisnis.com atau https://.../sitemap.xml")
        new_pattern = st.text_input("Pola Regex URL artikel (opsional)", placeholder="Kosongkan untuk deteksi otomatis artikel di domain yang sama")
        if st.form_submit_button("Tambah Sumber", icon=":material/add:", type="primary"):
            ok, msg = manager.add_source(new_name, new_url, new_pattern)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


manager = get_pipeline_manager()
snap = manager.get_snapshot()
_render_sidebar(manager, snap)

st.title("Mesin pencari berita IHSG")
st.caption(
    "Perbandingan pencarian leksikal BM25, semantik Dense FAISS, dan Hybrid RRF pada korpus berita pasar modal."
)

search_tab, eval_tab, settings_tab = st.tabs(["Pencarian berita", "Ringkasan evaluasi", "Pengaturan"])

with search_tab:
    st.pills(
        "Contoh kueri",
        EXAMPLE_QUERIES,
        key="example_query",
        on_change=_apply_example,
    )

    with st.form("search_form", border=True):
        col_q, col_btn = st.columns([5, 1], vertical_alignment="bottom")
        with col_q:
            st.text_input(
                "Kata kunci pencarian",
                key="query_input",
                type="search",
                placeholder="Contoh: IHSG anjlok, suku bunga Bank Indonesia, IPO saham",
            )
        with col_btn:
            submitted = st.form_submit_button(
                "Cari",
                key="search_submit",
                type="primary",
                icon=":material/search:",
                use_container_width=True,
            )

    # Kontrol metode & top-k di luar st.form agar otomatis sinkron tanpa tekan Enter
    col_m, col_k = st.columns([3, 2], vertical_alignment="bottom")
    with col_m:
        st.segmented_control(
            "Metode pencarian (otomatis sinkron)",
            options=METHOD_OPTIONS,
            key="active_method",
        )
    with col_k:
        st.slider(
            "Jumlah hasil teratas (top-k)",
            min_value=5,
            max_value=100,
            step=1,
            key="active_k",
        )

    if submitted:
        st.session_state["active_query"] = st.session_state["query_input"].strip()

    active_query = st.session_state["active_query"]
    active_method = st.session_state.get("active_method") or "Hybrid RRF"
    active_k = int(st.session_state.get("active_k") or 10)

    results_slot = st.container()

    if snap["corpus_count"] == 0:
        results_slot.warning(
            "Korpus berita belum tersedia (`data/corpus.jsonl` kosong atau tidak ditemukan). "
            "Anda dapat menjalankan **Crawler korpus (Background)** di sidebar atau Langkah 3 pada notebook.",
            icon=":material/warning:",
        )
    elif not active_query:
        results_slot.info(
            "Masukkan kata kunci atau pilih contoh kueri di atas untuk memulai pencarian.",
            icon=":material/info:",
        )
    else:
        with results_slot:
            hl_words = _extract_highlight_words(active_query)
            url_to_docid = {
                doc.get("url", ""): doc_id
                for doc_id, doc in snap["corpus_lookup"].items()
            }

            with st.expander("Lihat Preprocessing & Penjelasan Peringkat (Demo IR)", expanded=False):
                tokens = preprocess(active_query)
                st.markdown(f"**Kueri asli:** `{active_query}`")
                st.markdown(f"**Token hasil preprocessing (`preprocess()`):** `{tokens}`")
                st.caption(
                    "Tahapan: Case folding -> hapus URL -> tokenisasi `[a-z][a-z0-9]*` -> "
                    "normalisasi (`idx->bei`, `usd/dollar->dolar`, `rp->rupiah`) -> hapus stopword -> "
                    "stemming Sastrawi (istilah domain seperti `ihsg`, `bei`, `ojk`, `bi`, `ipo` dilindungi)."
                )

            if active_method == "Bandingkan Semua (3 Kolom)":
                c_bm25, c_dense, c_hybrid = st.columns(3)

                with c_bm25:
                    st.subheader("BM25 Okapi")
                    if snap["bm25_state"] == "ready":
                        try:
                            with st.spinner("Mencari di BM25..."):
                                df_b, ms_b = run_single_search(snap, active_query, "BM25 Okapi", active_k)
                            st.caption(f"{len(df_b)} hasil | {ms_b:.1f} ms")
                            if df_b.empty:
                                st.info("Tidak ada kecocokan leksikal.")
                            else:
                                _render_result_cards(df_b, hl_words, compact=True)
                        except Exception as exc:
                            render_error_state("Pencarian BM25 gagal", str(exc), key="retry_bm25_search")
                    elif snap["bm25_state"] == "error":
                        render_error_state(
                            "Indeks BM25 gagal dibangun",
                            snap["bm25_error"],
                            trace=snap.get("bm25_trace", ""),
                            retry_label="Coba Bangun Ulang Indeks",
                            on_retry=lambda: manager.ensure_indexing_started(force_rebuild=True),
                            key="retry_bm25_3col",
                        )
                    else:
                        render_loading_state("Menyiapkan indeks BM25...", progress=0.2)

                with c_dense:
                    st.subheader("Dense FAISS")
                    if snap["dense_state"] == "ready":
                        try:
                            with st.spinner("Mencari di Dense FAISS..."):
                                df_d, ms_d = run_single_search(snap, active_query, "Dense FAISS", active_k)
                            st.caption(f"{len(df_d)} hasil | {ms_d:.1f} ms")
                            if df_d.empty:
                                st.info("Tidak ada hasil.")
                            else:
                                _render_result_cards(df_d, hl_words, compact=True)
                        except Exception as exc:
                            render_error_state("Pencarian Dense gagal", str(exc), key="retry_dense_search")
                    elif snap["dense_state"] == "error":
                        render_error_state(
                            "Indeks Dense gagal dibangun",
                            snap["dense_error"],
                            trace=snap.get("dense_trace", ""),
                            retry_label="Coba Bangun Ulang Indeks",
                            on_retry=lambda: manager.ensure_indexing_started(force_rebuild=True),
                            key="retry_dense_3col",
                        )
                    else:
                        render_loading_state(
                            "Membangun indeks Dense FAISS...",
                            detail=snap.get("dense_status", ""),
                            progress=snap.get("dense_progress", 0.4),
                        )

                with c_hybrid:
                    st.subheader("Hybrid RRF")
                    if snap["dense_state"] == "ready":
                        try:
                            with st.spinner("Menggabungkan peringkat RRF..."):
                                df_h, ms_h = run_single_search(snap, active_query, "Hybrid RRF", active_k)
                                rrf_map = _get_rrf_rank_breakdown(snap, active_query)
                            st.caption(f"{len(df_h)} hasil | {ms_h:.1f} ms")
                            if df_h.empty:
                                st.info("Tidak ada hasil.")
                            else:
                                _render_result_cards(df_h, hl_words, url_to_docid=url_to_docid, rrf_breakdown=rrf_map, compact=True)
                        except Exception as exc:
                            render_error_state("Pencarian Hybrid gagal", str(exc), key="retry_hybrid_search")
                    elif snap["dense_state"] == "error":
                        render_error_state(
                            "Hybrid RRF tidak tersedia",
                            snap["dense_error"],
                            trace=snap.get("dense_trace", ""),
                            retry_label="Coba Bangun Ulang Indeks",
                            on_retry=lambda: manager.ensure_indexing_started(force_rebuild=True),
                            key="retry_hybrid_3col",
                        )
                    else:
                        render_loading_state(
                            "Menunggu Dense FAISS untuk Hybrid RRF...",
                            detail=snap.get("dense_status", ""),
                            progress=snap.get("dense_progress", 0.4),
                        )
            else:
                need_dense = active_method in ("Dense FAISS", "Hybrid RRF")
                if active_method == "BM25 Okapi" and snap["bm25_state"] == "error":
                    render_error_state(
                        "Indeks BM25 gagal dibangun",
                        snap["bm25_error"],
                        trace=snap.get("bm25_trace", ""),
                        retry_label="Coba Bangun Ulang Indeks",
                        on_retry=lambda: manager.ensure_indexing_started(force_rebuild=True),
                        key="retry_bm25_single",
                    )
                elif active_method == "BM25 Okapi" and snap["bm25_state"] != "ready":
                    render_loading_state("Sedang menyiapkan indeks BM25...", progress=0.2)
                elif need_dense and snap["dense_state"] == "error":
                    render_error_state(
                        f"{active_method} gagal dimuat",
                        snap["dense_error"],
                        trace=snap.get("dense_trace", ""),
                        retry_label="Coba Bangun Ulang Indeks",
                        on_retry=lambda: manager.ensure_indexing_started(force_rebuild=True),
                        key="retry_dense_single",
                    )
                elif need_dense and snap["dense_state"] != "ready":
                    render_loading_state(
                        f"{active_method} sedang dibangun di background...",
                        detail=(snap.get("dense_status") or "Memproses embedding...") + " Sementara menunggu, Anda dapat langsung mencoba metode BM25 Okapi.",
                        progress=snap.get("dense_progress", 0.4),
                    )
                else:
                    try:
                        with st.spinner(f"Mencari dengan {active_method}..."):
                            results_df, elapsed_ms = run_single_search(snap, active_query, active_method, active_k)
                    except Exception as exc:
                        render_error_state(f"Pencarian {active_method} gagal", str(exc), key="retry_single_search")
                        results_df = None
                        elapsed_ms = 0.0

                    if results_df is not None:
                        m1, m2, m3 = st.columns(3)
                        m1.metric("Metode", active_method, border=True)
                        m2.metric("Hasil ditemukan", f"{len(results_df)} artikel", border=True)
                        m3.metric("Waktu pencarian", f"{elapsed_ms:.1f} ms", border=True)

                        if results_df.empty:
                            st.warning(
                                "Tidak ada artikel yang cocok dengan kata kunci tersebut.",
                                icon=":material/search_off:",
                            )
                        else:
                            view_mode = (
                                st.segmented_control(
                                    "Mode tampilan",
                                    ["Kartu", "Tabel"],
                                    default="Kartu",
                                    key="view_mode",
                                )
                                or "Kartu"
                            )
                            if view_mode == "Kartu":
                                rrf_map = _get_rrf_rank_breakdown(snap, active_query) if active_method == "Hybrid RRF" else None
                                _render_result_cards(
                                    results_df,
                                    hl_words,
                                    url_to_docid=url_to_docid,
                                    rrf_breakdown=rrf_map,
                                    compact=False,
                                )
                            else:
                                display_df = results_df.copy()
                                display_df["tanggal"] = display_df["tanggal"].map(lambda d: format_tanggal(str(d)))
                                st.dataframe(
                                    display_df,
                                    hide_index=True,
                                    column_config={
                                        "rank": st.column_config.NumberColumn("Peringkat", format="%d"),
                                        "skor": st.column_config.NumberColumn("Skor", format="%.6f"),
                                        "tanggal": st.column_config.TextColumn("Tanggal"),
                                        "judul": st.column_config.TextColumn("Judul berita"),
                                        "cuplikan": st.column_config.TextColumn("Cuplikan"),
                                        "url": st.column_config.LinkColumn("Sumber", display_text="Buka artikel"),
                                    },
                                )

with eval_tab:
    summary_df, summary_err = load_eval_table(str(config.PATH_SUMMARY))
    sig_df, sig_err = load_eval_table(str(config.PATH_SIGNIFICANCE))
    err_df, err_file_err = load_eval_table(str(config.PATH_ERROR_ANALYSIS))

    for err_msg in (summary_err, sig_err, err_file_err):
        if err_msg:
            render_error_state("Gagal memuat berkas evaluasi", err_msg, key=f"eval_err_{hash(err_msg)}")

    if summary_df is None:
        if not summary_err:
            st.info(
                "Hasil evaluasi belum tersedia. Jalankan Langkah 8 sampai 10 pada notebook terlebih dahulu.",
                icon=":material/info:",
            )
    else:
        st.subheader("Ringkasan efektivitas dan efisiensi")
        st.dataframe(summary_df, hide_index=True)

        ndcg_cols = [c for c in summary_df.columns if c.startswith("ndcg@")]
        if ndcg_cols:
            ndcg_col = ndcg_cols[0]
            st.subheader(f"Perbandingan {ndcg_col}")
            st.bar_chart(summary_df, x="system", y=ndcg_col)

        if sig_df is not None:
            st.subheader("Uji signifikansi statistik")
            st.dataframe(sig_df, hide_index=True)

        if err_df is not None:
            st.subheader("Analisis error per kueri (Hybrid vs BM25)")
            err_filter = st.radio(
                "Filter tampilan analisis error",
                ["Semua kueri", "Top 5 Terbaik (Hybrid unggul)", "Top 5 Terburuk (BM25 unggul)"],
                horizontal=True,
                key="err_filter",
            )
            diff_col = next((c for c in err_df.columns if "diff" in c.lower() or "selisih" in c.lower()), None)
            if diff_col and err_filter == "Top 5 Terbaik (Hybrid unggul)":
                st.dataframe(err_df.sort_values(diff_col, ascending=False).head(5), hide_index=True)
            elif diff_col and err_filter == "Top 5 Terburuk (BM25 unggul)":
                st.dataframe(err_df.sort_values(diff_col, ascending=True).head(5), hide_index=True)
            else:
                st.dataframe(err_df, hide_index=True)

with settings_tab:
    _render_settings_tab(manager, snap)
