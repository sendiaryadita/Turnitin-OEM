import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import benchmark_academic_v3_hard_negative_v2 as benchmark


class HardNegativeTests(unittest.TestCase):
    def setUp(self):
        self.rows = benchmark.read_rows(benchmark.FIXTURE)

    def test_fixture_balance_and_split_coverage(self):
        report = benchmark.validate(self.rows)
        self.assertEqual((report["pairs"], report["families"]), (96, 12))
        for counts in report["by_split_category"].values():
            self.assertEqual(sum(counts.values()), 32)
            self.assertEqual(sum(counts[key] for key in benchmark.POSITIVE), 16)

    def test_rejects_reversed_pair_and_family_leakage(self):
        row = self.rows[0]
        for invalid, message in (
            ({**row, "pair_id": "reverse", "text_a": row["text_b"], "text_b": row["text_a"]}, "reversed"),
            ({**row, "pair_id": "leak", "family": "another", "text_b": "Distinct candidate"}, "Shared text"),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                benchmark.validate([*self.rows, invalid])
        with self.assertRaisesRegex(ValueError, "crosses splits"):
            benchmark.validate([{**row, "split": "holdout"}, *self.rows[1:]])

    def test_fixed_threshold_and_score_ordering(self):
        scores = [2.3541 if row["label"] == "1" else np.float32(2.3541) for row in self.rows]
        report = benchmark.summarize(self.rows, scores)
        self.assertEqual((report["tp"], report["tn"]), (48, 48))
        self.assertEqual(report["within_family_order_accuracy"], 1)
        self.assertEqual(benchmark.summarize(self.rows, [0] * 96)["within_family_order_accuracy"], .5)

    def test_rejects_long_input_before_inference(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "config.json").write_text("{}", encoding="utf-8")
            model = Mock(num_labels=1)
            model.tokenizer.return_value = {"input_ids": [[0] * 513] + [[0]] * 95}
            with patch.object(benchmark, "CrossEncoder", return_value=model), patch.object(benchmark, "score_split") as predict:
                with self.assertRaisesRegex(ValueError, "exceed 512"):
                    benchmark.evaluate(self.rows, path)
            predict.assert_not_called()

    def test_blind_review_sheets_preserve_existing_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            benchmark.export_review(self.rows, path)
            a, b = path / "review-A.csv", path / "review-B.csv"
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with a.open(encoding="utf-8-sig", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 96)
            self.assertEqual(set(rows[0]), {"review_id", "text_a", "text_b", "decision", "reason"})
            self.assertTrue(all(not row["decision"] and not row["reason"] for row in rows))
            with self.assertRaisesRegex(ValueError, "already exist"):
                benchmark.export_review(self.rows, path)
