"""Antarmuka web interaktif berbasis Streamlit untuk mesin pencari berita IHSG.

Mendukung startup instan dengan pembangunan indeks dan crawler di background,
serta mode demonstrasi kelas (perbandingan 3 metode dan transparansi IR).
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


@st.cache_resource(max_entries=1)
def get_pipeline_manager() -> BackgroundPipelineManager:
    """Mengembalikan singleton manager untuk pipeline background."""
    manager = BackgroundPipelineManager()
    manager.ensure_indexing_started()
    return manager


@st.cache_data(max_entries=4)
def load_eval_table(path_str: str) -> pd.DataFrame | None:
    """Membaca tabel evaluasi CSV bila berkas tersedia."""
    path = Path(path_str)
    if not path.exists():
        return None
    return pd.read_csv(path)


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
                "Baca di CNBC Indonesia",
                row["url"],
                icon=":material/open_in_new:",
            )


def _render_sidebar(manager: BackgroundPipelineManager, snap: dict) -> None:
    """Merender status sistem real-time dan kontrol crawler background di sidebar."""
    with st.sidebar:
        st.subheader("Status sistem")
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
            f"- **BM25 Okapi:** {bm25_label}\n"
            f"- **Dense FAISS:** {dense_label}"
        )

        if snap["is_busy"]:
            st.info("Proses background sedang berjalan. Anda tetap dapat memakai fitur yang sudah siap.", icon=":material/sync:")
            if st.button("Segarkan status", icon=":material/refresh:", use_container_width=True):
                st.rerun()

        st.divider()
        with st.expander("Crawler korpus (Background)", expanded=(snap["crawler_state"] == "running")):
            c_email = st.text_input("contact_email", value=config.CONTACT_EMAIL, key="bg_crawl_email")
            c_target = st.number_input("target_docs", min_value=1, max_value=100000, value=int(config.TARGET_DOCS), step=50, key="bg_crawl_target")
            c_delay = st.number_input("crawl_delay (detik)", min_value=2.0, max_value=60.0, value=max(2.0, float(config.CRAWL_DELAY)), step=0.5, key="bg_crawl_delay")
            c_max_fetch = st.number_input("max_fetches", min_value=1, max_value=100000, value=int(config.MAX_FETCHES), step=100, key="bg_crawl_max_fetch")
            c_repro = st.checkbox("Gunakan corpus_urls.txt (Mode Reproduksi)", value=True, key="bg_crawl_repro")

            is_crawling = snap["crawler_state"] == "running"
            if st.button(
                "Jalankan Crawler di Background",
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

            if snap["crawler_state"] in ("running", "done", "error"):
                target_val = max(int(snap["crawler_target"]), 1)
                saved_val = min(max(int(snap["crawler_saved"]), 0), target_val)
                st.progress(saved_val / target_val, text=f"{saved_val}/{target_val} artikel")
                st.caption(snap["crawler_status"])
                if snap["crawler_detail"]:
                    st.caption(snap["crawler_detail"])

        st.divider()
        st.caption("Sumber korpus: CNBC Indonesia kanal `/market/`")
        st.markdown(
            "**Metode tersedia**\n"
            "- **BM25 Okapi:** Pencarian leksikal (`k1=1.5`, `b=0.75`)\n"
            "- **Dense FAISS:** Semantik `intfloat/multilingual-e5-small`\n"
            "- **Hybrid RRF:** Gabungan BM25 + Dense (`k=60`, `100` kandidat)"
        )


manager = get_pipeline_manager()
snap = manager.get_snapshot()
_render_sidebar(manager, snap)

st.title("Mesin pencari berita IHSG")
st.caption(
    "Perbandingan pencarian leksikal BM25, semantik Dense FAISS, dan Hybrid RRF pada korpus berita CNBC Indonesia."
)

search_tab, eval_tab = st.tabs(["Pencarian berita", "Ringkasan evaluasi"])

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

        col_m, col_k = st.columns([3, 2], vertical_alignment="bottom")
        with col_m:
            method_choice = st.segmented_control(
                "Metode pencarian",
                options=METHOD_OPTIONS,
                default=st.session_state["active_method"],
                key="method_choice",
            )
        with col_k:
            top_k = st.slider(
                "Jumlah hasil teratas (top-k)",
                min_value=5,
                max_value=30,
                value=st.session_state["active_k"],
                step=1,
                key="top_k_slider",
            )

    if submitted:
        st.session_state["active_query"] = st.session_state["query_input"].strip()
        st.session_state["active_method"] = method_choice or "Hybrid RRF"
        st.session_state["active_k"] = top_k

    active_query = st.session_state["active_query"]
    active_method = st.session_state["active_method"]
    active_k = st.session_state["active_k"]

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
                        df_b, ms_b = run_single_search(snap, active_query, "BM25 Okapi", active_k)
                        st.caption(f"{len(df_b)} hasil | {ms_b:.1f} ms")
                        if df_b.empty:
                            st.info("Tidak ada kecocokan leksikal.")
                        else:
                            _render_result_cards(df_b, hl_words, compact=True)
                    else:
                        st.info("Indeks BM25 sedang disiapkan...")

                with c_dense:
                    st.subheader("Dense FAISS")
                    if snap["dense_state"] == "ready":
                        df_d, ms_d = run_single_search(snap, active_query, "Dense FAISS", active_k)
                        st.caption(f"{len(df_d)} hasil | {ms_d:.1f} ms")
                        if df_d.empty:
                            st.info("Tidak ada hasil.")
                        else:
                            _render_result_cards(df_d, hl_words, compact=True)
                    elif snap["dense_state"] == "error":
                        st.error(f"Dense error: {snap['dense_error']}")
                    else:
                        st.info("Dense FAISS sedang dibangun di background. Klik 'Segarkan status' di sidebar setelah selesai.")

                with c_hybrid:
                    st.subheader("Hybrid RRF")
                    if snap["dense_state"] == "ready":
                        df_h, ms_h = run_single_search(snap, active_query, "Hybrid RRF", active_k)
                        rrf_map = _get_rrf_rank_breakdown(snap, active_query)
                        st.caption(f"{len(df_h)} hasil | {ms_h:.1f} ms")
                        if df_h.empty:
                            st.info("Tidak ada hasil.")
                        else:
                            _render_result_cards(df_h, hl_words, url_to_docid=url_to_docid, rrf_breakdown=rrf_map, compact=True)
                    elif snap["dense_state"] == "error":
                        st.error(f"Hybrid error: {snap['dense_error']}")
                    else:
                        st.info("Menunggu Dense FAISS selesai dibangun di background...")
            else:
                need_dense = active_method in ("Dense FAISS", "Hybrid RRF")
                if active_method == "BM25 Okapi" and snap["bm25_state"] != "ready":
                    st.info("Indeks BM25 sedang dibangun di background. Klik 'Segarkan status' di sidebar sebentar lagi.")
                elif need_dense and snap["dense_state"] != "ready":
                    st.warning(
                        f"**{active_method}** masih menunggu model/indeks Dense selesai dibangun di background "
                        f"({snap['dense_status'] or 'memproses...'}). "
                        "Sementara menunggu, Anda dapat langsung mencoba **BM25 Okapi**.",
                        icon=":material/hourglass_top:",
                    )
                else:
                    results_df, elapsed_ms = run_single_search(snap, active_query, active_method, active_k)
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
    summary_df = load_eval_table(str(config.PATH_SUMMARY))
    sig_df = load_eval_table(str(config.PATH_SIGNIFICANCE))
    err_df = load_eval_table(str(config.PATH_ERROR_ANALYSIS))

    if summary_df is None:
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
