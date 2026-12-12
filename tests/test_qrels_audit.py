import csv
import json
import tempfile
import unittest
from pathlib import Path

from evaluation.qrels_audit import audit_qrels


class QrelsAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.qrels = self.root / "qrels.csv"
        self.queries = self.root / "queries.csv"
        self.corpus = self.root / "corpus.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def write_csv(self, path, fields, rows):
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def test_valid_qrels(self):
        self.write_csv(self.qrels, ["qid", "docid", "rel"], [
            {"qid": "q1", "docid": "d1", "rel": "2"},
            {"qid": "q1", "docid": "d2", "rel": "0"},
            {"qid": "q2", "docid": "d3", "rel": "1"},
        ])
        self.write_csv(self.queries, ["qid", "query"], [
            {"qid": "q1", "query": "IHSG"}, {"qid": "q2", "query": "saham"},
        ])
        self.corpus.write_text("".join(json.dumps({"id": d}) + "\n" for d in ["d1", "d2", "d3"]), encoding="utf-8")
        report = audit_qrels(self.qrels, self.queries, self.corpus, min_queries=2)
        self.assertTrue(report["passed"])
        self.assertEqual(report["label_distribution"], {"0": 1, "1": 1, "2": 1})

    def test_invalid_label_duplicate_pair_and_mismatched_qid(self):
        self.write_csv(self.qrels, ["qid", "docid", "rel"], [
            {"qid": "q1", "docid": "d1", "rel": "2"},
            {"qid": "q1", "docid": "d1", "rel": "2"},
            {"qid": "q9", "docid": "d9", "rel": "5"},
        ])
        self.write_csv(self.queries, ["qid", "query"], [
            {"qid": "q1", "query": "IHSG"}, {"qid": "q2", "query": "saham"},
        ])
        report = audit_qrels(self.qrels, self.queries, self.root / "missing.jsonl", min_queries=2)
        self.assertFalse(report["passed"])
        self.assertEqual(len(report["duplicate_pairs"]), 1)
        self.assertEqual(len(report["invalid_rows"]), 1)
        self.assertEqual(report["missing_qrels_qids"], ["q2"])
        self.assertEqual(report["unknown_qrels_qids"], ["q9"])

    def test_unknown_document_id(self):
        self.write_csv(self.qrels, ["qid", "docid", "rel"], [
            {"qid": "q1", "docid": "not-in-corpus", "rel": "1"},
        ])
        self.write_csv(self.queries, ["qid", "query"], [{"qid": "q1", "query": "IHSG"}])
        self.corpus.write_text(json.dumps({"id": "known-doc"}) + "\n", encoding="utf-8")
        report = audit_qrels(self.qrels, self.queries, self.corpus, min_queries=1)
        self.assertFalse(report["passed"])
        self.assertEqual(report["unknown_docids"], ["not-in-corpus"])


if __name__ == "__main__":
    unittest.main()
