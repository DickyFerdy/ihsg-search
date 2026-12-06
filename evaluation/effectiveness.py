"""Modul evaluasi efektivitas retrieval (nDCG@k, MAP, MRR, P@k).

Menghitung metrik relevansi per kueri serta ringkasan rata-rata per sistem
untuk membandingkan BM25, Dense, dan Hybrid RRF pada protokol yang sama.
"""

import csv
import math
from pathlib import Path

import pandas as pd

import config

SYSTEM_ORDER = ["BM25", "Dense", "Hybrid"]


def ndcg_at_k(ranked_docids: list[str], qrel_for_query: dict[str, int], k: int = 10) -> float:
    """Menghitung Normalized Discounted Cumulative Gain pada cutoff k."""
    if k <= 0 or not qrel_for_query:
        return 0.0

    dcg = 0.0
    for pos, docid in enumerate(ranked_docids[:k], start=1):
        rel = qrel_for_query.get(docid, 0)
        if rel > 0:
            dcg += (2 ** rel - 1) / math.log2(pos + 1)

    ideal_rels = sorted(qrel_for_query.values(), reverse=True)[:k]
    idcg = 0.0
    for pos, rel in enumerate(ideal_rels, start=1):
        if rel > 0:
            idcg += (2 ** rel - 1) / math.log2(pos + 1)

    return dcg / idcg if idcg > 0.0 else 0.0


def average_precision(ranked_docids: list[str], qrel_for_query: dict[str, int], depth: int = 100) -> float:
    """Menghitung Average Precision (AP) dengan batas kedalaman pencarian depth."""
    total_relevant = sum(1 for rel in qrel_for_query.values() if rel >= 1)
    if total_relevant == 0:
        return 0.0

    hits = 0
    precision_sum = 0.0
    for pos, docid in enumerate(ranked_docids[:depth], start=1):
        if qrel_for_query.get(docid, 0) >= 1:
            hits += 1
            precision_sum += hits / pos

    return precision_sum / total_relevant


def reciprocal_rank(ranked_docids: list[str], qrel_for_query: dict[str, int], depth: int = 100) -> float:
    """Menghitung Reciprocal Rank (RR) dari dokumen relevan pertama."""
    for pos, docid in enumerate(ranked_docids[:depth], start=1):
        if qrel_for_query.get(docid, 0) >= 1:
            return 1.0 / pos
    return 0.0


def precision_at_k(ranked_docids: list[str], qrel_for_query: dict[str, int], k: int = 10) -> float:
    """Menghitung Precision pada cutoff k (P@k)."""
    if k <= 0:
        return 0.0
    hits = sum(1 for docid in ranked_docids[:k] if qrel_for_query.get(docid, 0) >= 1)
    return hits / k


def load_queries(queries_path=None) -> list[tuple[str, str]]:
    """Membaca daftar kueri uji (qid, query) dari berkas CSV."""
    path = Path(queries_path or config.PATH_QUERIES)
    if not path.exists():
        raise FileNotFoundError(f"Berkas kueri tidak ditemukan: {path}")

    queries = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "qid" in row and "query" in row:
                queries.append((row["qid"].strip(), row["query"].strip()))
            elif len(row) >= 2:
                vals = list(row.values())
                queries.append((vals[0].strip(), vals[1].strip()))
    return queries


def summarize_effectiveness(per_query_df: pd.DataFrame, eval_k: int = None) -> pd.DataFrame:
    """Menghitung ringkasan rata-rata metrik efektivitas per sistem."""
    eval_k = eval_k if eval_k is not None else config.EVAL_K
    ndcg_col = f"ndcg@{eval_k}"
    p_col = f"p@{eval_k}"

    present_systems = list(per_query_df["system"].unique()) if not per_query_df.empty else []
    ordered_systems = [s for s in SYSTEM_ORDER if s in present_systems]
    for s in present_systems:
        if s not in ordered_systems:
            ordered_systems.append(s)

    rows = []
    for system_name in ordered_systems:
        sub = per_query_df[per_query_df["system"] == system_name]
        rows.append({
            "system": system_name,
            "n_queries": int(len(sub)),
            ndcg_col: float(sub[ndcg_col].mean()),
            "map": float(sub["ap"].mean()),
            "mrr": float(sub["rr"].mean()),
            p_col: float(sub[p_col].mean()),
        })

    return pd.DataFrame(rows, columns=["system", "n_queries", ndcg_col, "map", "mrr", p_col])


def evaluate_effectiveness(
    bm25_retriever,
    dense_retriever,
    hybrid_retriever,
    qrels: dict[str, dict[str, int]] | None,
    queries_path=None,
    per_query_path=None,
    depth: int = None,
    eval_k: int = None,
    force: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Mengevaluasi efektivitas BM25, Dense, dan Hybrid RRF pada seluruh kueri uji."""
    # Wajib diperiksa sebelum cek cache agar notebook langsung menolak jika qrels belum siap
    if not qrels:
        raise RuntimeError(
            "Ground truth (qrels) belum tersedia. Selesaikan pelabelan manual dan jalankan Langkah 7 terlebih dahulu."
        )

    queries_path = Path(queries_path or config.PATH_QUERIES)
    per_query_path = Path(per_query_path or config.PATH_PER_QUERY)
    depth = depth if depth is not None else config.CANDIDATES
    eval_k = eval_k if eval_k is not None else config.EVAL_K
    ndcg_col = f"ndcg@{eval_k}"
    p_col = f"p@{eval_k}"

    if per_query_path.exists() and not force:
        print(
            f"Memuat hasil evaluasi efektivitas yang sudah ada dari {per_query_path} "
            "(gunakan force=True untuk menghitung ulang)."
        )
        per_query_df = pd.read_csv(per_query_path)
        summary_df = summarize_effectiveness(per_query_df, eval_k=eval_k)
        print(summary_df.to_string(index=False))
        return per_query_df, summary_df

    queries = load_queries(queries_path)
    if not queries:
        raise ValueError(f"Berkas kueri kosong: {queries_path}")

    systems = [
        ("BM25", bm25_retriever),
        ("Dense", dense_retriever),
        ("Hybrid", hybrid_retriever),
    ]

    rows = []
    skipped_queries = []
    evaluated_count = 0

    for qid, query_str in queries:
        qrel_q = qrels.get(qid, {})
        if sum(1 for rel in qrel_q.values() if rel >= 1) == 0:
            skipped_queries.append((qid, query_str))
            continue

        evaluated_count += 1
        for system_name, retriever in systems:
            results = retriever.search(query_str, k=depth)
            ranked_docids = [doc_id for doc_id, _ in results]
            rows.append({
                "qid": qid,
                "query": query_str,
                "system": system_name,
                ndcg_col: ndcg_at_k(ranked_docids, qrel_q, k=eval_k),
                "ap": average_precision(ranked_docids, qrel_q, depth=depth),
                "rr": reciprocal_rank(ranked_docids, qrel_q, depth=depth),
                p_col: precision_at_k(ranked_docids, qrel_q, k=eval_k),
            })

    print(f"Kueri dievaluasi: {evaluated_count} dari {len(queries)} kueri.")
    if skipped_queries:
        skipped_desc = ", ".join(f"{qid} ({q})" for qid, q in skipped_queries)
        print(f"Kueri dilewati (tanpa dokumen relevan rel >= 1): {skipped_desc}")

    columns = ["qid", "query", "system", ndcg_col, "ap", "rr", p_col]
    per_query_df = pd.DataFrame(rows, columns=columns)
    per_query_path.parent.mkdir(parents=True, exist_ok=True)
    per_query_df.to_csv(per_query_path, index=False)
    print(f"Hasil per kueri disimpan ke {per_query_path}.")

    summary_df = summarize_effectiveness(per_query_df, eval_k=eval_k)
    print("\nRingkasan Efektivitas Rata-rata per Sistem:")
    print(summary_df.to_string(index=False))

    return per_query_df, summary_df
