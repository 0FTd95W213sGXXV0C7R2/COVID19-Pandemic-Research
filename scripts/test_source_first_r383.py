"""Negative acceptance checks for independent source and scope evidence."""
import json
import unittest

from source_first_c05_4_proof import SPEC, authenticate, compare, required_coordinates
from source_first_full_qa import evaluate, scope_digest
from source_first_pipeline import ROOT


class IndependentEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((ROOT / SPEC).read_bytes())
        self.item = {k: self.spec[k] for k in ("period", "granularity")}
        self.item["id"] = self.spec["item"]

    def test_incomplete_coordinates_and_classification(self):
        required = required_coordinates(self.item, self.spec)
        self.assertEqual(len(required), 72)
        key = sorted(required)[0]
        counts, _ = compare(required, {key: [["a"]]}, {key: [["a"]]})
        self.assertEqual((counts["match"], counts["missing"]), (1, 71))
        with self.assertRaisesRegex(ValueError, "classification"):
            required_coordinates(self.item, {**self.spec, "indicator_headers": {"001": "dummy"}})

    def test_mismatch_excess_and_duplicate_are_counted(self):
        required = {("A",), ("B",), ("C",)}
        counts, _ = compare(required, {("A",): [1], ("B",): [1, 1], ("C",): [3]},
                           {("A",): [2], ("B",): [1], ("D",): [4]})
        self.assertEqual(counts, dict(match=0, mismatch=1, missing=1, extra=1, indeterminate=1))

    def test_review_self_assertion_does_not_count_as_proof(self):
        job = {"id": "test", "source_url": "https://example.com", "technical": "PASS"}
        review = {"item_id": self.item["id"], "job_id": job["id"], "scope_sha256": scope_digest(self.item),
                  "source_sha256": None, "output_sha256": None, "independent_comparison": True,
                  "required_coordinates": ["only-one"], "verified_coordinates": ["only-one"]}
        checks = dict.fromkeys(("raw_path", "output", "raw_sha", "output_sha", "review"), True)
        decision = evaluate({"field": "resolved"}, self.item, job, review, checks)
        self.assertFalse(any(decision[key] for key in (2, 3, 4, 7)))

    def test_official_lookalike_https_is_rejected(self):
        url = "https://www.e-stat.go.jp.example/stat-search/file-download?statInfId=000040473360&fileKind=1"
        self.assertFalse(authenticate(url, b"", {}, self.spec))


if __name__ == "__main__":
    unittest.main(verbosity=2)
