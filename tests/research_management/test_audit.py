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
            self.assertFalse(transfer(src,dst,sha(src),True)['copied'])
            dst.write_text('conflict')
            with self.assertRaises(FileExistsError):
                transfer(src,dst,sha(src),True)

    def test_hash_groups(self):
        self.assertEqual(groups([{'path':'a','sha256':'x'},{'path':'b','sha256':'x'}],'sha256'),
                         {'x':['a','b']})

    def test_policy_partition(self):
        result = support_check()
        self.assertTrue(result['partition_matches'])
        self.assertEqual(result['eligible_unverified'],0)

    def test_representative_identity(self):
        from followup import representatives
        rows = list(representatives())
        self.assertEqual(len(rows),171)
        self.assertEqual(len({r['sha256'] for r in rows}),171)
        self.assertEqual(sum(r['same_byte_copies'] for r in rows),513)

    def test_gmis_raw_and_normalized_counts(self):
        from followup import gmis_variants
        rows = list(gmis_variants())
        self.assertEqual(len(rows),43)
        self.assertEqual(len({r['raw_header'] for r in rows}),3)
        self.assertEqual(len({r['normalized_header'] for r in rows}),1)

    def test_invalid_xlsx_is_detected(self):
        from zipfile import BadZipFile
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'fixture.xlsx'
            p.write_bytes(b'not a workbook')
            with self.assertRaises(BadZipFile):
                inspect(p)

    def test_drive_scope_excludes_removed_parent(self):
        from drive import reachable
        self.assertEqual(reachable({'root':'root','files':{
            'kept':{'parents':['root']},'child':{'parents':['kept']},
            'old':{'parents':[]},'outside':{'parents':['old']}}}),{'kept','child'})

    def test_drive_pagination_continues_on_empty_page(self):
        from unittest.mock import patch
        from drive import children
        with patch('drive.request',side_effect=[
            {'files':[],'nextPageToken':'opaque'},
            {'files':[{'id':'file'}]}]) as request:
            self.assertEqual(children('folder','dummy'),[{'id':'file'}])
            self.assertIn('pageToken=opaque',request.call_args.args[0])
