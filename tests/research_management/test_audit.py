import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts/research_management'))
from audit import groups, inspect, sha, transfer, support_check


class AuditTests(unittest.TestCase):
    def test_csv_and_transfer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root/'原表.csv'
            dst = root/'移管.csv'
            src.write_text('date,value\n2020-01-01,0\n2020-01-02,\n')
            self.assertEqual(inspect(src)['blank_cells'],1)
            self.assertFalse(transfer(src,dst,sha(src))['copied'])
            self.assertFalse(dst.exists())
            self.assertTrue(transfer(src,dst,sha(src),True)['copied'])
            self.assertEqual(sha(src),sha(dst))
            with self.assertRaises(FileExistsError):
                transfer(src,dst,sha(src),True)

    def test_hash_groups(self):
        self.assertEqual(groups([{'path':'a','sha256':'x'},{'path':'b','sha256':'x'}],'sha256'),
                         {'x':['a','b']})

    def test_policy_partition(self):
        result = support_check()
        self.assertTrue(result['partition_matches'])
        self.assertEqual(result['eligible_unverified'],0)
