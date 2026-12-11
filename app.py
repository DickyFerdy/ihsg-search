"""Antarmuka web interaktif berbasis Streamlit untuk mesin pencari berita IHSG."""

import time
from pathlib import Path

import pandas as pd
import streamlit as st

import config
from retrieval.bm25 import build_or_load_bm25_index, load_corpus
from retrieval.dense import build_or_load_dense_index
from retrieval.hybrid import HybridRetriever, cari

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
def load_search_engine() -> dict:
    """Memuat korpus, indeks BM25, indeks Dense FAISS, dan model e5 sekali saja."""
    corpus = load_corpus()
    corpus_lookup = {doc["id"]: doc for doc in corpus}
    url_to_snippet = {
        doc.get("url", ""): (doc.get("text", "")[:240]).strip()
        for doc in corpus
    }

    bm25_retriever = build_or_load_bm25_index(corpus)
    dense_retriever = build_or_load_dense_index(corpus)
    _ = dense_retriever.model
    hybrid_retriever = HybridRetriever(bm25_retriever, dense_retriever)

    return {
        "corpus_count": len(corpus),
        "corpus_lookup": corpus_lookup,
        "url_to_snippet": url_to_snippet,
        "bm25": bm25_retriever,
        "dense": dense_retriever,
        "hybrid": hybrid_retriever,
    }


@st.cache_data(max_entries=4)
def load_corpus_count() -> int:
    """Menghitung jumlah artikel pada korpus tanpa memuat PyTorch."""
    corpus_path = Path(config.PATH_CORPUS)
    if not corpus_path.exists():
        return 0
    count = 0
    with open(corpus_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                count += 1
    return count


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


def run_search(query: str, method_label: str, k: int) -> tuple[pd.DataFrame, float]:
    """Menjalankan pencarian berita dan mengembalikan hasil beserta latensi (ms)."""
    engine = load_search_engine()
    metode = METHOD_MAP[method_label]

    start = time.perf_counter()
    results_df = cari(
        query=query,
        metode=metode,
        k=k,
        bm25_retriever=engine["bm25"],
        dense_retriever=engine["dense"],
        hybrid_retriever=engine["hybrid"],
        corpus_lookup=engine["corpus_lookup"],
    )
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    if not results_df.empty:
        url_map = engine["url_to_snippet"]
        results_df = results_df.copy()
        results_df["cuplikan"] = results_df["url"].map(
            lambda u: (url_map.get(u, "") + "...") if url_map.get(u, "") else "-"
        )
        results_df = results_df[["rank", "skor", "tanggal", "judul", "cuplikan", "url"]]

    return results_df, elapsed_ms


def _apply_example() -> None:
    """Mengisi kotak pencarian ketika pengguna memilih salah satu contoh kueri."""
    chosen = st.session_state.get("example_query")
    if chosen:
        st.session_state["query_input"] = chosen
        st.session_state["active_query"] = chosen


with st.sidebar:
    st.subheader("Informasi sistem")
    corpus_total = load_corpus_count()
    st.metric("Artikel terindeks", f"{corpus_total:,}")
    st.caption("Sumber korpus: CNBC Indonesia kanal `/market/`")
    st.markdown(
        "**Metode tersedia**\n"
        "- **BM25 Okapi:** Pencarian leksikal berbasis kata kunci (`k1=1.5`, `b=0.75`)\n"
        "- **Dense FAISS:** Pencarian semantik dengan `intfloat/multilingual-e5-small`\n"
        "- **Hybrid RRF:** Penggabungan peringkat BM25 + Dense (`k=60`, `100` kandidat)"
    )

st.title("Mesin pencari berita IHSG")
st.caption(
    "Perbandingan pencarian leksikal BM25, semantik Dense FAISS, dan Hybrid RRF pada korpus berita CNBC Indonesia."
)

search_tab, eval_tab = st.tabs(
    ["Pencarian berita", "Ringkasan evaluasi"],
    on_change="rerun",
)

if search_tab.open:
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
                    width="stretch",
                )

            col_m, col_k = st.columns([3, 2], vertical_alignment="bottom")
            with col_m:
                method_choice = st.segmented_control(
                    "Metode pencarian",
                    options=list(METHOD_MAP.keys()),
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

        if corpus_total == 0:
            results_slot.warning(
                "Korpus berita belum tersedia (`data/corpus.jsonl` kosong atau tidak ditemukan). "
                "Jalankan Langkah 3 dan Langkah 4 pada `ihsg_search.ipynb` terlebih dahulu.",
                icon=":material/warning:",
            )
        elif not active_query:
            results_slot.info(
                "Masukkan kata kunci atau pilih contoh kueri di atas untuk memulai pencarian.",
                icon=":material/info:",
            )
        else:
            with results_slot:
                with st.spinner("Memuat model dan mencari berita..."):
                    results_df, elapsed_ms = run_search(active_query, active_method, active_k)

                m1, m2, m3 = st.columns(3)
                m1.metric("Metode", active_method, border=True, height="stretch")
                m2.metric("Hasil ditemukan", f"{len(results_df)} artikel", border=True, height="stretch")
                m3.metric("Waktu pencarian", f"{elapsed_ms:.1f} ms", border=True, height="stretch")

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
                        for _, row in results_df.iterrows():
                            with st.container(border=True):
                                st.caption(
                                    f"Peringkat #{int(row['rank'])} | "
                                    f"Tanggal: {format_tanggal(str(row['tanggal']))} | "
                                    f"Skor: {float(row['skor']):.4f}"
                                )
                                st.markdown(f"**{row['judul']}**")
                                st.write(row["cuplikan"])
                                st.link_button(
                                    "Baca di CNBC Indonesia",
                                    row["url"],
                                    icon=":material/open_in_new:",
                                )
                    else:
                        display_df = results_df.copy()
                        display_df["tanggal"] = display_df["tanggal"].map(
                            lambda d: format_tanggal(str(d))
                        )
                        st.dataframe(
                            display_df,
                            hide_index=True,
                            alt="Tabel hasil pencarian berita IHSG",
                            column_config={
                                "rank": st.column_config.NumberColumn("Peringkat", format="%d"),
                                "skor": st.column_config.NumberColumn("Skor", format="%.6f"),
                                "tanggal": st.column_config.TextColumn("Tanggal"),
                                "judul": st.column_config.TextColumn("Judul berita"),
                                "cuplikan": st.column_config.TextColumn("Cuplikan"),
                                "url": st.column_config.LinkColumn("Sumber", display_text="Buka artikel"),
                            },
                        )

if eval_tab.open:
    with eval_tab:
        summary_df = load_eval_table(str(config.PATH_SUMMARY))
        sig_df = load_eval_table(str(config.PATH_SIGNIFICANCE))

        if summary_df is None:
            st.info(
                "Hasil evaluasi belum tersedia. Jalankan Langkah 8 sampai 10 pada notebook terlebih dahulu.",
                icon=":material/info:",
            )
        else:
            st.subheader("Ringkasan efektivitas dan efisiensi")
            st.dataframe(
                summary_df,
                hide_index=True,
                alt="Tabel ringkasan efektivitas dan efisiensi sistem retrieval",
            )

            ndcg_cols = [c for c in summary_df.columns if c.startswith("ndcg@")]
            if ndcg_cols:
                ndcg_col = ndcg_cols[0]
                st.subheader(f"Perbandingan {ndcg_col}")
                st.bar_chart(
                    summary_df,
                    x="system",
                    y=ndcg_col,
                    alt="Perbandingan rata-rata nDCG@10 antara BM25, Dense, dan Hybrid",
                )

            if sig_df is not None:
                st.subheader("Uji signifikansi statistik")
                st.dataframe(
                    sig_df,
                    hide_index=True,
                    alt="Tabel hasil uji signifikansi paired t-test dan Wilcoxon",
                )
