"""Audit kualitas relevance judgement (Qrels) untuk Langkah 7."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import config
from evaluation.qrels import read_csv_robust

VALID_LABELS = {"0", "1", "2"}


def audit_qrels(
    qrels_path: str | Path | None = None,
    queries_path: str | Path | None = None,
    corpus_path: str | Path | None = None,
    min_queries: int = 20,
) -> dict[str, Any]:
    """Periksa kualitas file qrels dan konsistensi ID kueri/dokumen.

    Pemeriksaan corpus bersifat opsional karena corpus.jsonl tidak di-commit
    ke repositori. Jika tersedia, setiap docid pada qrels dicocokkan ke corpus.
    """
    qrels_path = Path(qrels_path or config.PATH_QRELS)
    queries_path = Path(queries_path or config.PATH_QUERIES)
    corpus_path = Path(corpus_path or config.PATH_CORPUS)

    errors: list[str] = []
    warnings: list[str] = []

    qrels_rows = read_csv_robust(qrels_path)
    query_rows = read_csv_robust(queries_path)
    if not qrels_path.is_file():
        errors.append(f"File qrels tidak ditemukan: {qrels_path}")
    if not queries_path.is_file():
        errors.append(f"File queries tidak ditemukan: {queries_path}")

    qrel_columns = set(qrels_rows[0]) if qrels_rows else set()
    query_columns = set(query_rows[0]) if query_rows else set()
    if not {"qid", "docid", "rel"}.issubset(qrel_columns):
        errors.append("Kolom qrels wajib: qid, docid, rel.")
    if not {"qid", "query"}.issubset(query_columns):
        errors.append("Kolom queries wajib: qid, query.")

    invalid_rows: list[dict[str, Any]] = []
    qid_docid_counts: Counter[tuple[str, str]] = Counter()
    label_counts: Counter[str] = Counter()
    qrels_qids: set[str] = set()
    qrels_docids: set[str] = set()
    relevant_per_qid: Counter[str] = Counter()

    for row_number, row in enumerate(qrels_rows, start=2):
        qid = str(row.get("qid", "")).strip()
        docid = str(row.get("docid", "")).strip()
        rel = str(row.get("rel", "")).strip()
        problems = []
        if not qid:
            problems.append("qid kosong")
        else:
            qrels_qids.add(qid)
        if not docid:
            problems.append("docid kosong")
        else:
            qrels_docids.add(docid)
        if rel not in VALID_LABELS:
            problems.append("rel harus bernilai 0, 1, atau 2")
        if qid and docid:
            qid_docid_counts[(qid, docid)] += 1
        if problems:
            invalid_rows.append({"row": row_number, "problems": problems})
            continue
        label_counts[rel] += 1
        if int(rel) >= 1:
            relevant_per_qid[qid] += 1

    duplicate_pairs = [
        {"qid": qid, "docid": docid, "count": count}
        for (qid, docid), count in sorted(qid_docid_counts.items())
        if count > 1
    ]
    if invalid_rows:
        errors.append(f"Ditemukan {len(invalid_rows)} baris qrels yang tidak valid.")
    if duplicate_pairs:
        errors.append(f"Ditemukan {len(duplicate_pairs)} pasangan qid-docid duplikat.")

    query_id_counts = Counter(
        str(row.get("qid", "")).strip()
        for row in query_rows
        if str(row.get("qid", "")).strip()
    )
    query_qids = set(query_id_counts)
    duplicate_query_ids = sorted(qid for qid, count in query_id_counts.items() if count > 1)
    missing_qrels_qids = sorted(query_qids - qrels_qids)
    unknown_qrels_qids = sorted(qrels_qids - query_qids)
    if duplicate_query_ids:
        errors.append(f"QID duplikat pada queries.csv: {duplicate_query_ids}")
    if missing_qrels_qids:
        errors.append(f"QID pada queries.csv belum memiliki judgement: {missing_qrels_qids}")
    if unknown_qrels_qids:
        errors.append(f"QID pada qrels.csv tidak ditemukan di queries.csv: {unknown_qrels_qids}")
    if len(query_qids) < min_queries:
        errors.append(f"Jumlah query unik {len(query_qids)} kurang dari minimum {min_queries}.")

    no_relevant_qids = sorted(qid for qid in qrels_qids if relevant_per_qid[qid] == 0)
    if no_relevant_qids:
        warnings.append(f"Query tanpa dokumen relevan (rel >= 1): {no_relevant_qids}")

    corpus_checked = corpus_path.is_file()
    unknown_docids: list[str] = []
    corpus_doc_count: int | None = None
    corpus_errors: list[str] = []
    if corpus_checked:
        corpus_ids: set[str] = set()
        with corpus_path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue
                try:
                    doc = json.loads(line)
                except json.JSONDecodeError:
                    corpus_errors.append(f"JSON tidak valid pada baris {line_number}")
                    continue
                if not isinstance(doc, dict) or not str(doc.get("id", "")).strip():
                    corpus_errors.append(f"Field id kosong/tidak valid pada baris {line_number}")
                    continue
                corpus_ids.add(str(doc["id"]).strip())
        corpus_doc_count = len(corpus_ids)
        unknown_docids = sorted(qrels_docids - corpus_ids)
        if unknown_docids:
            errors.append(f"{len(unknown_docids)} docid qrels tidak ditemukan dalam corpus.jsonl.")
        if corpus_errors:
            warnings.append(f"Ada {len(corpus_errors)} baris corpus.jsonl yang perlu diperiksa.")
    else:
        warnings.append("Pencocokan docid dilewati: data/corpus.jsonl belum tersedia.")

    if not corpus_checked:
        corpus_status = "DILEWATI"
    elif unknown_docids:
        corpus_status = "GAGAL"
    elif corpus_errors:
        corpus_status = "PERINGATAN"
    else:
        corpus_status = "LULUS"

    checks = [
        {"name": "File dan kolom", "status": "LULUS" if not any("File " in e or "Kolom " in e for e in errors) else "GAGAL"},
        {"name": "Jumlah query uji", "status": "LULUS" if len(query_qids) >= min_queries else "GAGAL"},
        {"name": "Label relevance", "status": "LULUS" if not invalid_rows else "GAGAL"},
        {"name": "Duplikasi pasangan qid-docid", "status": "LULUS" if not duplicate_pairs else "GAGAL"},
        {"name": "Konsistensi query ID", "status": "LULUS" if not (duplicate_query_ids or missing_qrels_qids or unknown_qrels_qids) else "GAGAL"},
        {"name": "Docid terhadap corpus", "status": corpus_status},
    ]

    return {
        "passed": not errors,
        "total_judgements": len(qrels_rows),
        "unique_qids": len(qrels_qids),
        "unique_query_ids": len(query_qids),
        "unique_docids": len(qrels_docids),
        "label_distribution": {label: label_counts.get(label, 0) for label in ("0", "1", "2")},
        "duplicate_pairs": duplicate_pairs,
        "invalid_rows": invalid_rows,
        "duplicate_query_ids": duplicate_query_ids,
        "missing_qrels_qids": missing_qrels_qids,
        "unknown_qrels_qids": unknown_qrels_qids,
        "queries_without_relevant_docs": no_relevant_qids,
        "corpus_checked": corpus_checked,
        "corpus_doc_count": corpus_doc_count,
        "unknown_docids": unknown_docids,
        "corpus_errors": corpus_errors,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
    }


def print_qrels_audit(report: dict[str, Any]) -> None:
    """Cetak ringkasan audit untuk ditampilkan dalam notebook."""
    print("=" * 58)
    print(f"AUDIT QRELS: {'LULUS' if report['passed'] else 'GAGAL'}")
    print("=" * 58)
    print(f"Total judgement : {report['total_judgements']}")
    print(f"Query unik      : {report['unique_query_ids']}")
    print(f"Dokumen unik    : {report['unique_docids']}")
    print(f"Distribusi rel  : {report['label_distribution']}")
    print("\nPemeriksaan:")
    for check in report["checks"]:
        print(f"[{check['status']}] {check['name']}")
    for message in report["errors"]:
        print(f"ERROR: {message}")
    for message in report["warnings"]:
        print(f"PERINGATAN: {message}")
    print("=" * 58)
