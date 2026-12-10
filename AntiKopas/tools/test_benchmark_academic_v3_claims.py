import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import benchmark_academic_v3_claims as benchmark


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.groups = benchmark.read_claims(benchmark.FIXTURE)

    def test_fixture_and_rank_scope(self):
        self.assertEqual(len(self.rows), 32)
        result = benchmark.ranking_report(self.rows, self.groups)
        self.assertEqual(result["top_k"][1]["included_by_category"]["exact_copy"], 4)
        self.assertEqual(len(result["pairs"]), 32)
        for k, report in result["top_k"].items():
            self.assertEqual(sum(report["included_by_category"].values()), 4 * k)

    def test_threshold_and_category_metrics(self):
        scores = [2.3541 if row["category"] in {"paraphrase_high_overlap", "different_number"}
                  else np.float32(2.3541) for row in self.rows]
        report = benchmark.classification_report(self.rows, scores)
        self.assertEqual([report[k] for k in ("tp", "tn", "fp", "fn")], [4, 16, 4, 8])
        self.assertEqual(report["paraphrase_recall"], 0.5)
        self.assertEqual(report["by_category"]["different_number"]["fpr"], 1)
        self.assertIsNone(report["by_category"]["exact_copy"]["fpr"])

    def test_rejects_duplicate_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pairs.csv"
            with path.open("w", encoding="utf-8", newline="") as output:
                writer = csv.DictWriter(output, fieldnames=list(self.rows[0]))
                writer.writeheader()
                writer.writerows([*self.rows, {**self.rows[0], "pair_id": "duplicate"}])
            with self.assertRaisesRegex(ValueError, "duplicate"):
                benchmark.read_claims(path)

    def test_inference_uses_all_pairs_local_only(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "config.json").write_text("{}", encoding="utf-8")
            model = Mock(num_labels=1)
            model.tokenizer.return_value = {"input_ids": [[1, 2]] * 32}
            with patch.object(benchmark, "CrossEncoder", return_value=model) as load:
                with patch.object(benchmark, "score_split", return_value=(None, np.zeros(32))) as predict:
                    report = benchmark.evaluate_checkpoint(self.rows, path)
            load.assert_called_once_with(str(path.resolve()), max_length=512, device="cpu",
                                         local_files_only=True, trust_remote_code=False)
            self.assertEqual(len(predict.call_args.args[1]), 32)
            self.assertEqual(report["pairs_over_token_limit"], 0)
            self.assertGreaterEqual(report["inference_seconds"], 0)
