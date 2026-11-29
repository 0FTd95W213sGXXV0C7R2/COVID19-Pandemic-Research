import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/policy/verified'


def records(name):
    with (DATA / name).open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


class PolicyPanelTests(unittest.TestCase):
    def test_all_days_against_source_intervals(self):
        by_region = defaultdict(list)
        for row in records('government_chronology.csv'):
            by_region[row['prefecture']].append(row)
        self.assertEqual(len(by_region), 47)
        panel = records('policy_daily_2020_2024.csv')
        self.assertEqual(len(panel), 85869)
        keys = {(row['prefecture'], row['date']) for row in panel}
        first, last = date(2020, 1, 1), date(2024, 12, 31)
        expected_days = [(first + timedelta(days=i)).isoformat()
                         for i in range((last - first).days + 1)]
        self.assertEqual(keys, {(region, day) for region in by_region for day in expected_days})
        intervals = {row['interval_id']: row for row in records('policy_intervals.csv')}
        self.assertEqual(len(intervals), 177)
        for row in panel:
            day = row['date']
            overlap = [item for item in by_region[row['prefecture']]
                       if item['start_date'] <= day <= item['end_date']]
            self.assertLessEqual(len(overlap), 1)
            if not overlap:
                self.assertEqual((row['designation'], row['interval_id'], row['boundary']),
                                 ('none', '', 'no'))
                continue
            source = overlap[0]
            self.assertTrue(all(intervals[row['interval_id']][field] == source[field]
                                for field in source))
            designation = source['series'].split('_')[0]
            is_2020 = source['series'] == 'emergency_2020'
            release = is_2020 and day == source['end_date']
            start = is_2020 and day == source['start_date']
            self.assertEqual(row['designation'], 'emergency_boundary_uncertain' if release else designation)
            self.assertEqual(row['designation_include_boundaries'], designation)
            self.assertEqual(row['designation_exclude_boundaries'], 'none' if start or release else designation)
        self.assertEqual(Counter(row['boundary'] for row in panel),
                         {'no': 85775, 'start_time_unverified': 47, 'release_time_unverified': 47})

    def test_2022_against_independent_notice_groups(self):
        rows = [row for row in records('government_chronology.csv') if row['series'] == 'priority_2022']
        groups = records('priority_2022_notice_groups.csv')
        for boundary in ('start', 'end'):
            expected = Counter((prefecture, group['date']) for group in groups
                               if group['boundary'] == boundary for prefecture in group['prefectures'].split())
            self.assertEqual(Counter((row['prefecture'], row[f'{boundary}_date']) for row in rows), expected)

    def test_gifu_omission_and_reproducibility(self):
        records_with_difference = [row for row in records('interval_comparison.csv')
                                   if row['comparison'] != 'matched']
        self.assertEqual(len(records_with_difference), 1)
        gifu = records_with_difference[0]
        self.assertEqual((gifu['prefecture'], gifu['start_date'], gifu['end_date'], gifu['source_id']),
                         ('岐阜県', '2021-05-09', '2021-06-20', 'MHLW2021'))
        with TemporaryDirectory() as directory:
            subprocess.run([sys.executable, str(ROOT / 'scripts/research_management/build_verified_policy_panel.py'),
                            '--out', directory], check=True)
            for path in Path(directory).iterdir():
                self.assertEqual(path.read_bytes(), (DATA / path.name).read_bytes(), path.name)
