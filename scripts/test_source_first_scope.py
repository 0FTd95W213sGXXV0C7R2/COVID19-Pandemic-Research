"""Regression cases for the bounded catalog-to-original contract."""
import base64
import csv
import io
import unittest

from source_first_scope import file_identity, read, scope_check, select


class ScopeContractTest(unittest.TestCase):
    def setUp(self):
        self.profile = read("data/requests/r377_source_profiles.json")["profiles"][0]
        self.catalog = read("data/requests/r377_estat_catalog.json")["response"]["matches"]
        data = base64.b64decode(read(self.profile["receipt"])["chunks"][0]["base64"], validate=True)
        self.rows = list(csv.reader(io.StringIO(data.decode("cp932"), newline=""), strict=True))

    def test_exact_title_and_catalog_select_new_original(self):
        row = select(self.catalog, self.profile)
        self.assertEqual(file_identity(row["sourceURL"]), ("000040473362", "1"))
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            select([*self.catalog, row], self.profile)

    def test_missing_reference_year_and_wrong_unit_fail(self):
        self.assertEqual(scope_check(self.rows, self.profile)["reference_year_cells"][2019]["raw"], "…")
        self.rows[15][-1] = self.rows[15][-2]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            scope_check(self.rows, self.profile)
        self.setUp()
        self.rows[16][0] = "円"
        with self.assertRaisesRegex(ValueError, "definition"):
            scope_check(self.rows, self.profile)

    def test_different_origin_is_unrecognized(self):
        self.assertIsNone(file_identity(
            "https://www.e-stat.go.jp.example/stat-search/file-download?statInfId=000040473362&fileKind=1"
        ))


if __name__ == "__main__":
    unittest.main()
