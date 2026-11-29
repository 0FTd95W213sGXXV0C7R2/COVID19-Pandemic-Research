import csv
import gzip
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts/research_management'))
from build_hospital_prefecture_annual import ROOT, build, git, csv_rows

DATA = ROOT / 'data/processed/mhlw/hospital_report_prefecture/annual_v1'


class PrefectureAnnualTests(unittest.TestCase):
    def test_rebuild_byte_for_byte(self):
        with TemporaryDirectory() as directory:
            build('HEAD', Path(directory))
            for candidate in Path(directory).iterdir():
                self.assertEqual(candidate.read_bytes(), (DATA / candidate.name).read_bytes())

    def test_original_cells_and_geography(self):
        counts = {}
        originals = {}
        with gzip.open(DATA/'observations.csv.gz','rt',encoding='utf-8',newline='') as handle:
            for row in csv.DictReader(handle):
                path = row['source_path']
                if path not in originals:
                    originals[path] = csv_rows(git('show',f'HEAD:{path}').decode('cp932'))
                    counts[path] = set()
                i,j = int(row['source_row'])-1,int(row['source_column'])-1
                self.assertNotIn((i,j),counts[path])
                counts[path].add((i,j))
                self.assertEqual(originals[path][i][j],row['raw_value'])
                if row['missing_reason']:
                    self.assertEqual(row['value'],'')
                if row['geography_relisted']=='1':
                    self.assertEqual(row['prefecture_code'],'')
                if row['year']=='2018' and row['table']=='1' and row['prefecture_code']=='34':
                    self.assertEqual(row['quality_flag'],'disaster_source_note')
        self.assertEqual(len(originals),112)
        for path, rows in originals.items():
            first = next(i for i,r in enumerate(rows) if r and ''.join(r[0].split())=='全国')
            width = len(rows[first])
            expected = {(i,j) for i in range(first,len(rows)) if len(rows[i])==width
                        for j in range(1,width)}
            self.assertEqual(counts[path],expected,path)

    def test_comparison_scope(self):
        with (DATA/'national_comparison.csv').open(encoding='utf-8',newline='') as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows),1029)
        self.assertFalse(any(r[field]=='mismatch' for r in rows for field in (
            'national_reference_status','national_monthly_status','prefecture_sum_status')))
        self.assertTrue(all(r['prefecture_sum_status']=='non_additive'
                            for r in rows if r['table'] in {'6','8','12','14'}))
