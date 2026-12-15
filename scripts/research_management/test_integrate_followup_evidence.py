import unittest
from pathlib import Path

from integrate_followup_evidence import ids, kind, semantic_scopes


class FollowupEvidenceTest(unittest.TestCase):
    def test_normalizes_ids_without_matching_longer_tokens(self):
        self.assertEqual(ids("Ｃ０４＿０９ C05−4 A02-1 XA02-1 A02-100"), {"C04-9", "C05-4", "A02-1"})

    def test_plan_stays_plan_for_independent_actor(self):
        self.assertEqual(kind(Path("DOT-AUD-20261211-35_C04_9_2017_RELEASE_PLAN.json")), "plan")
        self.assertEqual(kind(Path("DOT-AUD-20261211-35_C04_9_2017_RELEASE_RESULT.json")), "independent_audit")
        self.assertEqual(kind(Path("R293_INDEX_INCIDENT_20261211.json")), "incident")

    def test_scope_evidence_preserves_declared_fields(self):
        value = {"scope": "全国", "nested": {"definition": "外来延数", "unit": "人", "value": "2"}}
        self.assertEqual(dict(semantic_scopes(value)), {"scope": "全国", "definition": "外来延数", "unit": "人"})


if __name__ == "__main__":
    unittest.main()
