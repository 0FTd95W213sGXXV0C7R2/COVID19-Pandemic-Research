import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts/research_management'))
from closeout import csv_rows, support_gate


class CloseoutTests(unittest.TestCase):
    def test_support_partition(self):
        self.assertEqual(support_gate()['analysis'], {'分析採用不可': 738})

    def test_provisional_row_cannot_enter_analysis(self):
        def tampered(path):
            rows = csv_rows(path)
            if path.name == 'support_closeout.csv':
                rows[-1]['analysis'] = '採用'
            return rows

        with patch('closeout.csv_rows', side_effect=tampered), self.assertRaisesRegex(
            ValueError, 'Unverified support row admitted'
        ):
            support_gate()
