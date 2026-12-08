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
        self.assertEqual((report["rows"], report["pass_count"], report["hold_count"]), (109, 15, 94))
        self.assertEqual(report["pass_ids_added_since_r141"], ["A05-1", "E00-1", "H01-8"])
        self.assertFalse(report["pass_ids_removed_since_r141"])
        self.assertFalse(report["registered_pass_metadata_conflicts"])
        for row in report["records"]:
            if row["registered_qa"] == "PASS":
                self.assertEqual(row["acquisition_date_form"], "VALID")
                self.assertEqual(row["acquisition_evidence"], "PRIOR_PASS_RECORDED")


class SourceArchiveTest(unittest.TestCase):
    def test_approved_paths_and_redirects(self):
        from urllib.request import Request
        from acquisition_qa import OfficialRedirect, allowed_url

        start = "https://www.e-stat.go.jp/stat-search/file-download"
        self.assertTrue(allowed_url(start))
        self.assertTrue(allowed_url("https://www.fdma.go.jp/publication/hakusho/report.pdf"))
        for url in ("http://www.e-stat.go.jp/dbview", "https://www.e-stat.go.jp:443/dbview",
                    "https://www.e-stat.go.jp@localhost/dbview",
                    "https://www.e-stat.go.jp/stat-search/%2e%2e/dbview",
                    "https://www.e-stat.go.jp/unapproved/path"):
            with self.subTest(url=url):
                self.assertFalse(allowed_url(url))
                with self.assertRaises(ValueError):
                    OfficialRedirect().redirect_request(Request(start), None, 302, "", {}, url)

    def test_payload_signatures_and_archive_member_safety(self):
        import io
        import zipfile
        from acquisition_qa import detect_format

        for data, kind in [(b"<html></html>", "html"), (b'{"result": 2}', "json"),
                           (b"date,count\n2026-12-08,2\n", "csv"), (b"%PDF-1.4", "pdf"),
                           (bytes.fromhex("d0cf11e0a1b11ae1"), "xls")]:
            self.assertEqual(detect_format(data, "application/octet-stream"), kind)
        for filename, kind in [("xl/workbook.xml", "xlsx"), ("content.csv", "zip"), ("../escape", None)]:
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, "w") as archive:
                archive.writestr(filename, "contents")
            if kind:
                self.assertEqual(detect_format(stream.getvalue(), "application/octet-stream"), kind)
            else:
                with self.assertRaises(ValueError):
                    detect_format(stream.getvalue(), "application/octet-stream")
