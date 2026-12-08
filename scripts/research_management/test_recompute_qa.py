import unittest
from unittest.mock import patch

from acquisition_qa import digest
from recompute_qa import evaluate


class RecomputeTest(unittest.TestCase):
    def test_only_complete_valid_evidence_can_pass(self):
        row = {"変数ID": "T1", "README変数": "Example", "GitHub保存確認": "指定7条件QA合格"}
        self.assertEqual(evaluate([row], {})["pass_count"], 0)
        gate = {"status": "PASS", "reason": "Verified", "evidence": {"source.csv": digest(b"source")}}
        approved = {"T1": {"conditions": {str(n): gate for n in range(1, 8)}}}
        with patch("recompute_qa.evidence_bytes", return_value=b"source"):
            self.assertEqual(evaluate([row], approved)["pass_count"], 1)
            self.assertEqual(evaluate([{**row, "統合対象ID": ""}], approved)["pass_count"], 0)
        with patch("recompute_qa.evidence_bytes", return_value=b"modified"):
            self.assertEqual(evaluate([row], approved)["pass_count"], 0)
