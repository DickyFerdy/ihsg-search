"""Modul evaluasi efisiensi sistem retrieval (latensi, memori RSS, dan ukuran indeks).

Mengukur latensi pencarian per kueri (dengan pemanasan dan rotasi urutan sistem),
estimasi konsumsi memori RSS pada subproses Python bersih, serta ukuran berkas indeks.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

import config
from evaluation.effectiveness import load_queries, summarize_effectiveness

SYSTEM_ORDER = ["BM25", "Dense", "Hybrid"]


def measure_latency(
    bm25_retriever,
    dense_retriever,
    hybrid_retriever,
    queries: list[tuple[str, str]],
    depth: int = None,
    n_rounds: int = 5,
) -> pd.DataFrame:
    """Mengukur latensi pencarian (ms/kueri) dengan pemanasan wajib dan putaran bergilir."""
    depth = depth if depth is not None else config.CANDIDATES
    systems = [
        ("BM25", bm25_retriever),
        ("Dense", dense_retriever),
        ("Hybrid", hybrid_retriever),
    ]

    # Pemanasan wajib agar cache stemming dan model dense sudah hangat sebelum diukur
    for _, retriever in systems:
        for _, query_str in queries:
            retriever.search(query_str, k=depth)

    samples: dict[str, dict[str, list[float]]] = {
        name: {qid: [] for qid, _ in queries}
        for name, _ in systems
    }

    for r in range(n_rounds):
        offset = r % len(systems)
        rotated = systems[offset:] + systems[:offset]
        for system_name, retriever in rotated:
            for qid, query_str in queries:
                start = time.perf_counter()
                retriever.search(query_str, k=depth)
                elapsed_ms = (time.perf_counter() - start) * 1000.0
                samples[system_name][qid].append(elapsed_ms)

    rows = []
    for system_name in SYSTEM_ORDER:
        medians = [
            float(np.median(samples[system_name][qid]))
            for qid, _ in queries
            if samples[system_name][qid]
        ]
        rows.append({
            "system": system_name,
            "latency_mean_ms": float(np.mean(medians)) if medians else 0.0,
            "latency_p95_ms": float(np.percentile(medians, 95)) if medians else 0.0,
        })

    return pd.DataFrame(rows, columns=["system", "latency_mean_ms", "latency_p95_ms"])


def measure_index_sizes(
    bm25_path=None,
    faiss_path=None,
    dense_ids_path=None,
) -> dict[str, float]:
    """Menghitung ukuran berkas indeks di disk dalam satuan MB."""
    bm25_p = Path(bm25_path or config.PATH_BM25_TOKENS)
    faiss_p = Path(faiss_path or config.PATH_FAISS_INDEX)
    dense_ids_p = Path(dense_ids_path or config.PATH_DENSE_IDS)

    def _size_mb(path: Path) -> float:
        return path.stat().st_size / (1024 * 1024) if path.exists() else 0.0

    bm25_mb = _size_mb(bm25_p)
    dense_mb = _size_mb(faiss_p) + _size_mb(dense_ids_p)
    return {
        "BM25": bm25_mb,
        "Dense": dense_mb,
        "Hybrid": bm25_mb + dense_mb,
    }


def measure_memory_isolated(
    corpus_path=None,
    bm25_path=None,
    faiss_path=None,
    dense_ids_path=None,
    project_root=None,
) -> dict[str, float]:
    """Mengukur selisih RSS proses pada subproses Python bersih agar torch/e5 terukur penuh."""
    root = Path(project_root) if project_root else Path(__file__).resolve().parent.parent
    c_path = Path(corpus_path or config.PATH_CORPUS)
    b_path = Path(bm25_path or config.PATH_BM25_TOKENS)
    f_path = Path(faiss_path or config.PATH_FAISS_INDEX)
    d_path = Path(dense_ids_path or config.PATH_DENSE_IDS)

    script = (
        "import json, os, psutil\n"
        "from pathlib import Path\n"
        "proc = psutil.Process(os.getpid())\n"
        "rss_mb = lambda: proc.memory_info().rss / (1024 * 1024)\n"
        "rss_base = rss_mb()\n"
        "from retrieval.bm25 import load_corpus, build_or_load_bm25_index\n"
        f"corpus = load_corpus(Path({repr(str(c_path))}))\n"
        f"_ = build_or_load_bm25_index(corpus, index_path=Path({repr(str(b_path))}))\n"
        "rss_bm25 = rss_mb()\n"
        "from retrieval.dense import build_or_load_dense_index\n"
        f"dense_ret = build_or_load_dense_index(corpus, index_path=Path({repr(str(f_path))}), ids_path=Path({repr(str(d_path))}))\n"
        "_ = dense_ret.model\n"
        "rss_dense = rss_mb()\n"
        "bm25_mb = max(0.0, rss_bm25 - rss_base)\n"
        "dense_mb = max(0.0, rss_dense - rss_bm25)\n"
        "print('MEMORY_JSON:' + json.dumps({'BM25': bm25_mb, 'Dense': dense_mb, 'Hybrid': bm25_mb + dense_mb}))\n"
    )

    proc = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(root),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Pengukuran memori subproses gagal:\n{proc.stderr}")

    for line in proc.stdout.splitlines():
        if line.startswith("MEMORY_JSON:"):
            return json.loads(line[len("MEMORY_JSON:"):])

    raise RuntimeError(f"Keluaran MEMORY_JSON tidak ditemukan. stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")


def evaluate_efficiency(
    bm25_retriever,
    dense_retriever,
    hybrid_retriever,
    queries_path=None,
    per_query_path=None,
    summary_path=None,
    depth: int = None,
    eval_k: int = None,
    n_rounds: int = 5,
    system_memory: dict[str, float] | None = None,
    index_sizes: dict[str, float] | None = None,
    force: bool = False,
) -> pd.DataFrame:
    """Mengukur efisiensi (latensi, memori, ukuran indeks) dan menggabungkannya dengan ringkasan efektivitas."""
    queries_p = Path(queries_path or config.PATH_QUERIES)
    per_query_p = Path(per_query_path or config.PATH_PER_QUERY)
    summary_p = Path(summary_path or config.PATH_SUMMARY)
    depth = depth if depth is not None else config.CANDIDATES
    eval_k = eval_k if eval_k is not None else config.EVAL_K

    if summary_p.exists() and not force:
        print(
            f"Memuat ringkasan evaluasi yang sudah ada dari {summary_p} "
            "(gunakan force=True untuk mengukur ulang)."
        )
        summary_df = pd.read_csv(summary_p)
        print(summary_df.to_string(index=False))
        return summary_df

    if not per_query_p.exists():
        raise RuntimeError(
            "Hasil efektivitas (results/per_query.csv) belum tersedia. Jalankan Langkah 8 terlebih dahulu."
        )

    eff_df = summarize_effectiveness(pd.read_csv(per_query_p), eval_k=eval_k)
    queries = load_queries(queries_p)
    latency_df = measure_latency(
        bm25_retriever,
        dense_retriever,
        hybrid_retriever,
        queries,
        depth=depth,
        n_rounds=n_rounds,
    )
    mem_map = system_memory if system_memory is not None else measure_memory_isolated()
    size_map = index_sizes if index_sizes is not None else measure_index_sizes()

    merged = eff_df.merge(latency_df, on="system", how="left")
    merged["memory_mb"] = merged["system"].map(lambda s: float(mem_map.get(s, 0.0)))
    merged["index_size_mb"] = merged["system"].map(lambda s: float(size_map.get(s, 0.0)))

    ndcg_col = f"ndcg@{eval_k}"
    p_col = f"p@{eval_k}"
    columns = [
        "system",
        "n_queries",
        ndcg_col,
        "map",
        "mrr",
        p_col,
        "latency_mean_ms",
        "latency_p95_ms",
        "memory_mb",
        "index_size_mb",
    ]
    merged = merged[columns]

    summary_p.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(summary_p, index=False)
    print(f"Ringkasan efektivitas dan efisiensi disimpan ke {summary_p}.")
    print(merged.to_string(index=False))
    return merged
