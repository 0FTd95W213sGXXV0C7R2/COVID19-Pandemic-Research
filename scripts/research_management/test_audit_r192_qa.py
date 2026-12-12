import unittest

from audit_r192 import api_audit, canonical, file_id, numeric, rebind


def sample(start, stop, total, value="5", vintage="2026-12-01", table="0000000001"):
    info = {"FROM_NUMBER": start, "TO_NUMBER": stop, "TOTAL_NUMBER": total}
    if stop < total:
        info["NEXT_KEY"] = stop + 1
    return {"provenance": {"parameters": {"statsDataId":table, "startPosition":str(start)}},
            "data":{"GET_STATS_DATA":{"RESULT":{"STATUS":0},"STATISTICAL_DATA":{
                "RESULT_INF":info,"TABLE_INF":{"@id":table,"UPDATED_DATE":vintage},
                "DATA_INF":{"VALUE":[{"@time":str(i),"@unit":"人","$":value} for i in range(start,stop+1)]}}}}}


class AuditR192Test(unittest.TestCase):
    def test_pagination_gaps_duplicates_and_versions(self):
        path = "R182_ESTAT_DATA_BATCH1.json"
        pages = [sample(1,1,3),sample(3,3,3),sample(3,3,3),
                 sample(1,1,1,"7","2026-12-02"),sample(1,1,1,"…",table="0000000002")]
        report = api_audit({path:pages})
        self.assertEqual(report["rows"], 5)
        self.assertEqual(report["markers"], {"…":1})
        self.assertEqual(report["slices"][0]["gaps"], [[2,2]])
        self.assertFalse(report["slices"][0]["pagination_complete"])
        self.assertEqual(report["same_table_vintage_repeat_rows"], 1)
        self.assertEqual(len(report["same_table_value_or_unit_conflicts"]),1)
        self.assertEqual(report["cross_table_structural_coordinate_candidates"],1)

    def test_original_identity_and_gate_fail_closed(self):
        base = "https://www.e-stat.go.jp/stat-search/file-download"
        self.assertEqual(canonical(base+"?fileKind=2&statInfId=00001234"),
                         canonical(base+"?&statInfId=00001234&fileKind=2#page=3"))
        self.assertEqual(file_id(base+"?fileKind=2&statInfId=00001234"),"00001234")
        self.assertFalse(numeric("…"))
        entry = {"evidence_git_blob_sha":{"evidence":"old"}}
        self.assertTrue(rebind(entry,lambda _:("sha256","old")))
        self.assertFalse(rebind(entry,lambda _:("sha256","new")))
