import unittest

from acquisition_qa import acquisition_dates, screen_register


class AcquisitionDateTest(unittest.TestCase):
    def test_formats(self):
        for field in ("2026/12/08", "2026-12-08", "2026年12月8日", "2026-12-08T11:29:49.327+09:00",
                      "2026-12-08T02:29:49Z", "2026-12-08 20:11:09–20:12:02 JST",
                      "2026-12-08（基準再取得・確認日）"):
            with self.subTest(field=field):
                self.assertEqual(acquisition_dates(field), ["2026-12-08"])

    def test_invalid_and_incomplete(self):
        for field in ("", "不明", "2026", "2026年", "2026-12", "2026-12/08", "2026/02/29",
                      "2026年4月31日", "2026-00-08", "2026-12-08T25:00:00+09:00",
                      "2026-12-08T12:00:00+09:62", "参照期間2026-12-08", "2026-12-08abc",
                      "2026-12-08；2026年"):
            with self.subTest(field=field):
                self.assertEqual(acquisition_dates(field), [])

    def test_multiple_dates_and_leap_day(self):
        self.assertEqual(acquisition_dates("2024/02/29（初回）；2026-12-08（再取得）"),
                         ["2024-02-29", "2026-12-08"])

    def test_register_regression(self):
        report = screen_register()
        self.assertEqual((report["rows"], report["pass_count"], report["hold_count"]), (109, 12, 97))
        self.assertTrue(report["matches_r141_pass_ids"])
        self.assertFalse(report["registered_pass_metadata_conflicts"])
        for row in report["records"]:
            if row["registered_qa"] == "PASS":
                self.assertEqual(row["acquisition_date_form"], "VALID")
                self.assertEqual(row["acquisition_evidence"], "PRIOR_PASS_RECORDED")
