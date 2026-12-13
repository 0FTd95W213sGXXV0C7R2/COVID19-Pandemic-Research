from collections import Counter
import csv
import gzip
from hashlib import file_digest
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts/research_management'))
from validate_priority_phase1 import agrees, unpack_raw, ROOT

DATA = ROOT/'data/processed/non_covid_access/priority_v1'


class PriorityPhase1Tests(unittest.TestCase):
    def test_source_values(self):
        self.assertTrue(agrees('120',120.0))
        self.assertEqual(unpack_raw('"-"'),'-')
        self.assertTrue(agrees('-', '-'))
        self.assertTrue(agrees('',None))
        self.assertFalse(agrees('-',0))
        self.assertFalse(agrees('',0))

    def test_manifest_and_gate(self):
        manifest = json.loads((DATA/'manifest.json').read_text())
        for name, artifact in manifest['files'].items():
            path = DATA/name
            self.assertEqual(path.stat().st_size,artifact['bytes'])
            with path.open('rb') as handle:
                self.assertEqual(file_digest(handle,'sha256').hexdigest(),artifact['sha256'])
        with gzip.open(DATA/'source_cell_verification.csv.gz','rt',encoding='utf-8',newline='') as verified:
            counts = Counter(r['verification_status'] for r in csv.DictReader(verified))
        self.assertEqual(dict(counts),manifest['verification'])
        self.assertEqual(sum(counts.values()),manifest['held']+manifest['validated'])
        with gzip.open(DATA/'validated_observations.csv.gz','rt',encoding='utf-8',newline='') as adopted:
            self.assertEqual(sum(1 for _ in csv.DictReader(adopted)),manifest['validated'])
        with gzip.open(DATA/'held_observations.csv.gz','rt',encoding='utf-8',newline='') as held:
            rows = Counter(r['analysis_ready'] for r in csv.DictReader(held))
        self.assertEqual(rows,{'false':manifest['held']})
