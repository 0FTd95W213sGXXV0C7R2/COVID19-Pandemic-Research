import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts/research_management'))
from build_hospital_report_integration import BASE, ROOT, build, observation_key, read


DATA = BASE / 'integrated_v1'


class HospitalReportTests(unittest.TestCase):
    def test_reproducibility(self):
        with TemporaryDirectory() as work:
            build(Path(work))
            generated = list(Path(work).iterdir())
            self.assertEqual(len(generated), 9)
            for path in generated:
                self.assertEqual(path.read_bytes(), (ROOT / DATA / path.name).read_bytes(), path.name)

    def test_source_coordinates(self):
        observations = read(DATA / 'all_observations.csv')
        self.assertEqual(len(observations), 13520)
        originals = {}
        seen = set()
        for row in observations:
            path = row['source_path']
            if path not in originals:
                with (ROOT / path).open(encoding='cp932', newline='') as file:
                    originals[path] = list(csv.reader(file))
            i, j = int(row['source_row'])-1, int(row['month'])+1
            self.assertNotIn((path,i,j), seen)
            seen.add((path,i,j))
            self.assertEqual(originals[path][i][j], row['raw_value'])
        self.assertEqual(len(originals), 80)

    def test_duplicates_and_missing(self):
        analysis = read(DATA / 'analysis_observations.csv')
        self.assertEqual(len(analysis), 12064)
        self.assertEqual(len({observation_key(row) for row in analysis}), len(analysis))
        self.assertTrue(all(row['missing_reason'] and row['value']=='' for row in analysis
                            if row['raw_value'] in ('･','・')))
        report = json.loads((ROOT / DATA / 'quality.json').read_text())
        self.assertEqual(report['missing'], {'annual_snapshot_not_applicable':32,
                                             'structural_not_applicable':207})
        self.assertEqual(report['overlap'], {'same_numeric_value':1358,
                                             'not_comparable_annual_snapshot':32,
                                             'both_non_numeric':66})

    def test_formula_boundaries(self):
        audit = read(DATA / 'formula_audit.csv')
        self.assertEqual(sum(row['status']=='pass' for row in audit), 2145)
        self.assertEqual(sum(row['status']=='not_calculable' for row in audit), 39)
        self.assertFalse(any(row['status']=='mismatch' for row in audit))
        care = [r for r in audit if r['table']=='50' and r['year']=='2024'
                and r['indicator']=='month_end_bed_occupancy']
        annual = next(r for r in care if r['month']=='0')
        self.assertEqual(int(annual['denominator']), 3748*31 + 3077*29)
        self.assertEqual(annual['denominator_rule'], 'zero_capacity_per_abolition_note')
        self.assertEqual(next(r for r in care if r['month']=='3')['calculated'], '')
