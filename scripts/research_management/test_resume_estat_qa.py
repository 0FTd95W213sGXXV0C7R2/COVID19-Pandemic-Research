import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from resume_estat import resume

SCOPE = {"statsDataId": "0000000001", "cdArea": "00000"}


def sample(start, end, total, overlap=False, wrong_filter=False):
    params = dict(SCOPE, startPosition=str(start), limit="2")
    if wrong_filter:
        params["cdArea"] = "01000"
    info = {"TOTAL_NUMBER": total, "FROM_NUMBER": start, "TO_NUMBER": end}
    if end < total:
        info["NEXT_KEY"] = end + 1
    return {"provenance": {"parameters": params}, "data": {"GET_STATS_DATA": {
        "RESULT": {"STATUS": 0}, "STATISTICAL_DATA": {"RESULT_INF": info,
        "TABLE_INF": {"@id": SCOPE["statsDataId"], "UPDATED_DATE": "2026-01-01"},
        "DATA_INF": {"VALUE": [{"@area": "00000", "@time": str(n - int(overlap)), "@unit": "人",
                                "$": "12"} for n in range(start, end + 1)]}}}}}


class ResumeEstatTest(unittest.TestCase):
    def run_pages(self, location, seeds=(), app_id="", max_pages=0):
        return resume(location, SCOPE, list(seeds), app_id, max_pages, time.monotonic() + 60)

    def seed(self, root, payload):
        seed = root / "seed.json"
        seed.write_text(json.dumps(payload))
        return seed

    def test_interrupt_resume_and_no_duplicate_requests(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            seed = self.seed(root, sample(1, 2, 4))
            location = root / "task"
            partial = self.run_pages(location, [seed])
            self.assertEqual((partial["status"], partial["next_position"]), ("PARTIAL", 3))
            with patch("resume_estat.request_page", return_value=sample(3, 4, 4)) as request:
                full = self.run_pages(location, [seed], "fake_id", 1)
                self.assertEqual((full["status"], full["values"]), ("COMPLETE", 4))
                self.assertEqual(request.call_args.args[1], 3)
                self.run_pages(location, [seed], "fake_id", 1)
                self.assertEqual(request.call_count, 1)
            self.assertEqual(len(list((location / "pages").glob("*.json"))), 2)

    def test_duplicate_different_filter_and_gap_are_rejected(self):
        for invalid in (sample(3, 4, 4, overlap=True), sample(3, 4, 4, wrong_filter=True), sample(4, 4, 4)):
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                seed = self.seed(root, sample(1, 2, 4))
                with patch("resume_estat.request_page", return_value=invalid):
                    bad = self.run_pages(root / "task", [seed], "fake_id", 1)
                self.assertEqual(bad["status"], "ERROR")
                self.assertEqual(len(bad["pages"]), 1)

    def test_tamper_preserves_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            place = root / "task"
            self.run_pages(place, [self.seed(root, sample(1, 2, 4))])
            state = (place / "checkpoint.json").read_bytes()
            (place / "pages" / "00000001.json").write_text("{}")
            self.assertEqual(self.run_pages(place)["status"], "ERROR")
            self.assertEqual((place / "checkpoint.json").read_bytes(), state)
