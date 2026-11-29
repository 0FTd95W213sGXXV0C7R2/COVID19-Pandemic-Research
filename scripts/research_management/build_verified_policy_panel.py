"""Build and compare the prefecture-level national designation panel."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'data/policy'
KEY = ('series', 'prefecture', 'start_date', 'end_date')
FIRST, LAST = date(2020, 1, 1), date(2024, 12, 31)


def read(path):
    with path.open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def write(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def days(start, end):
    for offset in range((end - start).days + 1):
        yield (start + timedelta(days=offset)).isoformat()


def index(rows, fields):
    result = {tuple(row[k] for k in fields): row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f'Duplicate key: {fields}')
    return result


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    evidence = ROOT / 'verified'
    old = index(read(ROOT / 'staging/policy_intervals_unified_provisional.csv'), KEY)
    new = index(read(evidence / 'government_chronology.csv'), KEY)
    sources = index(read(evidence / 'sources.csv'), ('source_id',))
    decisions = index(read(evidence / 'decision_dates.csv'), ('series', 'reference_date', 'field'))
    diffs = []
    for key in sorted(old.keys() | new.keys()):
        row = new.get(key, {})
        source = row.get('source_id', '')
        old_end = old.get(key, {}).get('end_semantics', '')
        end_rule = ('release_boundary_unresolved' if key[0] == 'emergency_2020'
                    else 'inclusive_calendar_date') if row else ''
        diffs.append(dict(zip(KEY, key), old_end_semantics=old_end, end_rule=end_rule,
                          comparison=('old_only' if not row else 'new_only' if key not in old else
                                      'matched_cao_chart_omission' if source == 'MHLW2021' else 'matched'),
                          source_id=source, locator=row.get('locator', '')))
    write(out / 'interval_comparison.csv', list(diffs[0]), diffs)
    intervals = []
    active = {}
    for i, (key, row) in enumerate(sorted(new.items()), 1):
        series, prefecture, start, end = key
        if (row['source_id'],) not in sources or not FIRST <= date.fromisoformat(start) <= date.fromisoformat(end) <= LAST:
            raise ValueError(key)
        start_note = decisions.get((series, start, 'start_decision_date'), {})
        release_note = decisions.get((series, end, 'release_decision_date'), {})
        interval = dict(row, interval_id=f'P{i:03}', start_decision_date=start_note.get('decision_date', ''),
                        start_decision_source=start_note.get('source_id', ''),
                        announcement_date=start_note.get('decision_date', '')
                        if start_note.get('source_id') == 'MEXT2023' else '',
                        release_decision_date=release_note.get('decision_date', ''),
                        release_decision_source=release_note.get('source_id', ''),
                        date_of_first_non_designation=(date.fromisoformat(end)+timedelta(days=1)).isoformat()
                        if series != 'emergency_2020' else '',
                        end_semantics='release_decision_boundary' if series == 'emergency_2020' else 'inclusive',
                        geographic_scope='prefecture_designation')
        intervals.append(interval)
        for day in days(date.fromisoformat(start), date.fromisoformat(end)):
            if (prefecture, day) in active:
                raise ValueError(f'Overlapping intervals: {prefecture} {day}')
            active[prefecture, day] = interval
    write(out / 'policy_intervals.csv', list(intervals[0]), intervals)
    prefectures = sorted({r['prefecture'] for r in intervals if r['series'] == 'emergency_2020'})
    if len(prefectures) != 47:
        raise ValueError('Unexpected prefecture coverage')
    annual = []
    for year in range(2020, 2025):
        version = 'panel_v3' if year <= 2022 else 'panel_v2'
        annual.extend(read(ROOT / f'staging/{version}/policy_daily_{year}.csv'))
    legacy = index(annual, ('prefecture', 'date'))
    panel = []
    daily_diffs = []
    for prefecture in prefectures:
        for day in days(FIRST, LAST):
            row = active.get((prefecture, day))
            state, boundary = 'none', 'no'
            if row:
                state = row['series'].split('_')[0]
                if row['series'] == 'emergency_2020' and day == row['end_date']:
                    state, boundary = 'emergency_boundary_uncertain', 'release_time_unverified'
                elif row['series'] == 'emergency_2020' and day == row['start_date']:
                    boundary = 'start_time_unverified'
            record = dict(prefecture=prefecture, date=day, designation=state,
                          interval_id=row['interval_id'] if row else '', boundary=boundary,
                          designation_include_boundaries='emergency' if state.endswith('_uncertain') else state,
                          designation_exclude_boundaries='none' if boundary != 'no' else state)
            panel.append(record)
            previous = legacy[prefecture, day]['provisional_designation']
            if state != previous:
                daily_diffs.append(dict(prefecture=prefecture, date=day, previous=previous, reconstructed=state))
    if len(panel) != len(legacy) or len(panel) != 85869:
        raise ValueError('Expected 85,869 unique prefecture-days in each dataset')
    write(out / 'policy_daily_2020_2024.csv', list(panel[0]), panel)
    write(out / 'daily_comparison_differences.csv', ['prefecture', 'date', 'previous', 'reconstructed'], daily_diffs)
    metrics = dict(intervals_by_series=Counter(r['series'] for r in intervals),
                   interval_comparison=Counter(r['comparison'] for r in diffs), rows=len(panel),
                   daily_differences=len(daily_diffs), boundaries=Counter(r['boundary'] for r in panel),
                   designations=Counter(r['designation'] for r in panel),
                   announcement_dates_known=sum(bool(r['announcement_date']) for r in intervals),
                   start_decision_dates_known=sum(bool(r['start_decision_date']) for r in intervals),
                   release_decision_dates_known=sum(bool(r['release_decision_date']) for r in intervals),
                   panel_sha256=hashlib.sha256((out/'policy_daily_2020_2024.csv').read_bytes()).hexdigest())
    (out / 'quality.json').write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    build(parser.parse_args().out)
