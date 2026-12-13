from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts/research_management'))
from apply_priority_semantics import FILENAME, run, sha

DATA = Path(__file__).resolve().parents[2]/'data/processed/non_covid_access/priority_v1'


class PrioritySemanticsTests(unittest.TestCase):
    def test_candidate_partition(self):
        manifest = json.loads((DATA/'semantic_manifest.json').read_text())
        seen = bytearray(manifest['total']+1)
        for status,name in FILENAME.items():
            count = 0
            annual = Counter()
            with gzip.open(DATA/name,'rt',encoding='utf-8',newline='') as f:
                for row in csv.DictReader(f):
                    index = int(row['candidate_id'])
                    self.assertTrue(0 < index <= manifest['total'])
                    self.assertFalse(seen[index])
                    seen[index] = 1
                    self.assertEqual(row['status'],status)
                    if status=='conditional':
                        annual[row['code']] += 1
                        self.assertTrue('2024-06' <= row['month'] <= '2025-03')
                        self.assertEqual(row['sheet'],'入院')
                    count += 1
            self.assertEqual(count,manifest['counts'][status])
            if status=='conditional':
                self.assertEqual(list(annual.values()),[10]*7)
        self.assertEqual(sum(seen),784011)

    def test_rebuild(self):
        with TemporaryDirectory() as dirname:
            out = Path(dirname)
            run(DATA,out)
            for path in out.iterdir():
                self.assertEqual(sha(path),sha(DATA/path.name),path.name)
