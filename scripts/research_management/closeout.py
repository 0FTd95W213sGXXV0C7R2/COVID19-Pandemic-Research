"""Verify closeout controls and profile facility coverage without linking identities."""
import argparse
import json
from collections import Counter

from audit import REG, ROOT, csv_rows
from followup import gmis, gmis_variants, representatives


def support_gate():
    base = ROOT / 'data/economy/support_policy'
    rows = csv_rows(REG / 'support_closeout.csv')
    key = lambda row: (row['source_member'], row['sheet'], row['cell'])
    worksheet = csv_rows(base / 'd381j_analysis_eligible.csv')
    provisional = csv_rows(base / 'd381j_provisional.csv')
    if list(map(key, rows)) != list(map(key, worksheet + provisional)):
        raise ValueError('Support audit does not cover the original partition exactly')
    for subset, status in [(rows[:len(worksheet)], '数値照合済み・意味的検証未完了'), (rows[len(worksheet):], '暫定データ')]:
        if any(row['quality'] != status or
               row['analysis'] != '分析採用不可' for row in subset):
            raise ValueError('Unverified support row admitted')
    return dict(quality=Counter(row['quality'] for row in rows),
                analysis=Counter(row['analysis'] for row in rows))


def facility_profile(headers):
    previous = None
    changes = missing = 0
    counts = []
    for item in sorted(headers, key=lambda row: row['date']):
        _, rows = gmis.decode_csv((ROOT / item['path']).read_bytes())
        codes = set()
        for row in rows[item['header_line']:]:
            if not row or row[0].strip() not in {str(i) for i in range(1, 48)}:
                continue
            code = row[4].strip()
            if code:
                codes.add(code)
            else:
                missing += 1
        counts.append(len(codes))
        changes += previous is not None and codes != previous
        previous = codes
    return dict(raw_headers=sorted(Counter(row['raw_header'] for row in headers).values()),
                normalized_headers=len({row['normalized_header'] for row in headers}),
                adjacent_set_changes=changes, distinct_codes_range=[min(counts), max(counts)],
                missing_code_rows=missing)


def run():
    expected = list(representatives())
    actual = csv_rows(REG / 'weekly_representatives.csv')
    if [{k: str(v) for k, v in row.items()} for row in expected] != actual:
        raise ValueError('Weekly representative ledger differs from verified originals')
    return dict(representatives=len(actual),
                gmis=facility_profile(list(gmis_variants())), support=support_gate())


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(run(), ensure_ascii=False, indent=2))
