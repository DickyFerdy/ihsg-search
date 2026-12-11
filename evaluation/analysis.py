"""Modul uji signifikansi statistik dan analisis error per kueri.

Menyediakan uji t berpasangan dan uji Wilcoxon pada nDCG@k antar pasangan sistem,
pemetaan kueri terbaik dan terburuk (Hybrid vs BM25), serta helper inspeksi hasil teratas.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import config

SYSTEM_PAIRS = [("Hybrid", "BM25"), ("Hybrid", "Dense"), ("Dense", "BM25")]


def compute_significance(
    per_query_df: pd.DataFrame,
    metric_col: str = None,
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Menghitung uji t berpasangan dan Wilcoxon untuk setiap pasangan sistem pada metrik uji."""
    metric_col = metric_col or f"ndcg@{config.EVAL_K}"
    pivoted = per_query_df.pivot(index="qid", columns="system", values=metric_col)

    rows = []
    for sys_a, sys_b in SYSTEM_PAIRS:
        pair_df = pivoted[[sys_a, sys_b]].dropna()
        a = pair_df[sys_a].to_numpy(dtype=float)
        b = pair_df[sys_b].to_numpy(dtype=float)
        diff = a - b

        mean_a = float(np.mean(a)) if len(a) > 0 else 0.0
        mean_b = float(np.mean(b)) if len(b) > 0 else 0.0
        mean_diff = float(np.mean(diff)) if len(diff) > 0 else 0.0
        n_queries = int(len(diff))

        if n_queries < 2 or np.allclose(diff, 0.0):
            t_stat, t_pvalue = 0.0, 1.0
        elif np.allclose(diff, mean_diff):
            t_stat, t_pvalue = float(np.sign(mean_diff) * np.inf), 0.0
        else:
            res_t = stats.ttest_rel(a, b)
            t_stat, t_pvalue = float(res_t.statistic), float(res_t.pvalue)

        if n_queries == 0 or np.allclose(diff, 0.0):
            w_stat, w_pvalue = 0.0, 1.0
        else:
            res_w = stats.wilcoxon(a, b)
            w_stat, w_pvalue = float(res_w.statistic), float(res_w.pvalue)

        rows.append({
            "system_a": sys_a,
            "system_b": sys_b,
            "metric": metric_col,
            "n_queries": n_queries,
            "mean_a": mean_a,
            "mean_b": mean_b,
            "mean_diff": mean_diff,
            "t_stat": t_stat,
            "t_pvalue": t_pvalue,
            "significant_t": bool(t_pvalue < alpha),
            "wilcoxon_stat": w_stat,
            "wilcoxon_pvalue": w_pvalue,
            "significant_wilcoxon": bool(w_pvalue < alpha),
        })

    columns = [
        "system_a",
        "system_b",
        "metric",
        "n_queries",
        "mean_a",
        "mean_b",
        "mean_diff",
        "t_stat",
        "t_pvalue",
        "significant_t",
        "wilcoxon_stat",
        "wilcoxon_pvalue",
        "significant_wilcoxon",
    ]
    return pd.DataFrame(rows, columns=columns)


def compute_error_analysis(
    per_query_df: pd.DataFrame,
    metric_col: str = None,
    top_n: int = 5,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Mengurutkan kueri berdasarkan selisih nDCG Hybrid dikurangi BM25 dan mengambil top-N terburuk/terbaik."""
    metric_col = metric_col or f"ndcg@{config.EVAL_K}"
    query_map = (
        per_query_df[["qid", "query"]]
        .drop_duplicates(subset=["qid"])
        .set_index("qid")["query"]
        .to_dict()
    )
    pivoted = per_query_df.pivot(index="qid", columns="system", values=metric_col)
    required_systems = ["BM25", "Dense", "Hybrid"]
    missing = [s for s in required_systems if s not in pivoted.columns]
    if missing:
        raise ValueError(f"Kolom sistem belum lengkap pada hasil evaluasi: {missing}")

    rows = []
    for qid, row in pivoted[required_systems].dropna().iterrows():
        bm25_val = float(row["BM25"])
        dense_val = float(row["Dense"])
        hybrid_val = float(row["Hybrid"])
        rows.append({
            "qid": qid,
            "query": query_map.get(qid, ""),
            "bm25_ndcg": bm25_val,
            "dense_ndcg": dense_val,
            "hybrid_ndcg": hybrid_val,
            "diff_hybrid_bm25": hybrid_val - bm25_val,
            "diff_hybrid_dense": hybrid_val - dense_val,
            "catatan_penyebab": "",  # Diisi manual manusia setelah membuka hasil teratas tiap kueri
        })

    columns = [
        "qid",
        "query",
        "bm25_ndcg",
        "dense_ndcg",
        "hybrid_ndcg",
        "diff_hybrid_bm25",
        "diff_hybrid_dense",
        "catatan_penyebab",
    ]
    error_df = pd.DataFrame(rows, columns=columns)
    error_df = error_df.sort_values(by=["diff_hybrid_bm25", "qid"], ascending=[True, True]).reset_index(drop=True)

    worst_df = error_df.head(top_n).reset_index(drop=True)
    best_df = (
        error_df.tail(top_n)
        .sort_values(by=["diff_hybrid_bm25", "qid"], ascending=[False, True])
        .reset_index(drop=True)
    )
    return error_df, worst_df, best_df


def inspect_query_top_results(
    query: str,
    bm25_retriever,
    dense_retriever,
    hybrid_retriever,
    corpus_lookup: dict,
    qrels_for_query: dict[str, int] | None = None,
    k: int = 10,
) -> pd.DataFrame:
    """Membantu manusia membuka daftar hasil teratas tiap sistem untuk kueri tertentu."""
    systems = [
        ("BM25", bm25_retriever),
        ("Dense", dense_retriever),
        ("Hybrid", hybrid_retriever),
    ]
    rows = []
    for system_name, retriever in systems:
        for rank, (doc_id, score) in enumerate(retriever.search(query, k=k), start=1):
            doc = corpus_lookup.get(doc_id, {})
            rel_val = qrels_for_query.get(doc_id, -1) if qrels_for_query is not None else None
            rows.append({
                "system": system_name,
                "rank": rank,
                "docid": doc_id,
                "rel": rel_val,
                "score": float(score),
                "title": doc.get("title", "-"),
            })

    return pd.DataFrame(rows, columns=["system", "rank", "docid", "rel", "score", "title"])


def run_significance_and_error_analysis(
    per_query_path=None,
    significance_path=None,
    error_analysis_path=None,
    eval_k: int = None,
    top_n: int = 5,
    alpha: float = 0.05,
    force: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Menjalankan uji signifikansi statistik dan membuat tabel analisis error secara idempoten."""
    per_query_p = Path(per_query_path or config.PATH_PER_QUERY)
    sig_p = Path(significance_path or config.PATH_SIGNIFICANCE)
    err_p = Path(error_analysis_path or config.PATH_ERROR_ANALYSIS)
    eval_k = eval_k if eval_k is not None else config.EVAL_K
    metric_col = f"ndcg@{eval_k}"

    if not per_query_p.exists():
        raise RuntimeError(
            "Hasil efektivitas (results/per_query.csv) belum tersedia. Jalankan Langkah 8 terlebih dahulu."
        )

    if sig_p.exists() and err_p.exists() and not force:
        print(
            f"Memuat hasil signifikansi dari {sig_p} dan analisis error dari {err_p} "
            "(gunakan force=True untuk menghitung ulang)."
        )
        sig_df = pd.read_csv(sig_p)
        error_df = pd.read_csv(err_p, keep_default_na=False)
        error_df = error_df.sort_values(by=["diff_hybrid_bm25", "qid"], ascending=[True, True]).reset_index(drop=True)
        worst_df = error_df.head(top_n).reset_index(drop=True)
        best_df = (
            error_df.tail(top_n)
            .sort_values(by=["diff_hybrid_bm25", "qid"], ascending=[False, True])
            .reset_index(drop=True)
        )
        print("\nHasil Uji Signifikansi:")
        print(sig_df.to_string(index=False))
        return sig_df, error_df, worst_df, best_df

    per_query_df = pd.read_csv(per_query_p)
    sig_df = compute_significance(per_query_df, metric_col=metric_col, alpha=alpha)
    error_df, worst_df, best_df = compute_error_analysis(per_query_df, metric_col=metric_col, top_n=top_n)

    sig_p.parent.mkdir(parents=True, exist_ok=True)
    sig_df.to_csv(sig_p, index=False)
    error_df.to_csv(err_p, index=False)

    print(f"Hasil uji signifikansi disimpan ke {sig_p}.")
    print(f"Hasil analisis error disimpan ke {err_p}.")
    print("\nHasil Uji Signifikansi:")
    print(sig_df.to_string(index=False))
    print(f"\n{top_n} Kueri Terburuk (selisih {metric_col} Hybrid - BM25):")
    print(worst_df.drop(columns=["catatan_penyebab"]).to_string(index=False))
    print(f"\n{top_n} Kueri Terbaik (selisih {metric_col} Hybrid - BM25):")
    print(best_df.drop(columns=["catatan_penyebab"]).to_string(index=False))
    print("\nCatatan: Kolom 'catatan_penyebab' pada error_analysis.csv diisi manual setelah memeriksa hasil teratas tiap kueri.")

    return sig_df, error_df, worst_df, best_df
