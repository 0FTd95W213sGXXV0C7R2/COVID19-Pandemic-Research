"""Apply evidence-scoped adoption rules without re-reading original observations."""
import argparse
from collections import Counter
from contextlib import ExitStack
import csv
import gzip
import io
import json
from pathlib import Path
import re

from validate_priority_phase1 import sha

FILENAME = {'held':'semantic_held_index.csv.gz', 'excluded':'excluded_observations.csv.gz',
            'conditional':'conditional_observations.csv.gz', 'validated':'semantic_validated_observations.csv.gz'}
INPUT = 'source_cell_verification.csv.gz'
SUMMARY_FIELDS = ['target', 'dataset', 'year', 'validated', 'conditional', 'held', 'excluded', 'total']
ARCHIVE = 'https://www.mhlw.go.jp/content/12400000/001744598.zip'
MEMBER = '01_医科診療行為/K_手術/款別診療月別算定回数.xlsx'


def decide(row, intervals):
    rule = intervals.get(row['code'])
    if (row['dataset'] == 'NDB' and row['unit'] == 'patient_count'):
        return 'excluded', 'patient_count_outside_defined_indicators', ''
    if (rule and row['year'] == rule['fiscal_year'] and row['dataset'] == 'NDB'
            and row['source'] == ARCHIVE and row['member'] == MEMBER and row['sheet'] == '入院'
            and row['axis'] == 'month' and row['unit'] == 'billing_count'
            and row['verification_status'] == 'match' and row['candidate_status'] == 'numeric'
            and re.fullmatch(r'\d+',row['candidate_value'])):
        column = int(row['column'])
        if 10 <= column <= 19:
            month = column - 4
            period = f'2024-{month:02}' if month <= 12 else f'2025-{month-12:02}'
            if rule['from_month'] <= period <= rule['to_month']:
                return 'conditional', rule['interval_id'], period
    if row['candidate_status'] != 'numeric':
        return 'held', 'source_non_numeric', ''
    if row['dataset'] == 'DPC':
        return 'held', 'dpc_period_population_and_definition_pending', ''
    return 'held', 'ndb_scope_or_applicable_fee_rules_pending', ''


def run(baseline, out):
    out.mkdir(parents=True,exist_ok=True)
    manifest = json.loads((baseline/'manifest.json').read_text(encoding='utf-8'))
    if sha(baseline/INPUT) != manifest['files'][INPUT]['sha256']:
        raise ValueError('Phase 1 source-cell file differs from its recorded hash')
    with (baseline/'comparability_intervals.csv').open(encoding='utf-8',newline='') as f:
        rules = {r['code']:r for r in csv.DictReader(f) if r['status']=='conditional'}
    with (baseline/'licensing_review.csv').open(encoding='utf-8',newline='') as f:
        permitted = {r['url'] for r in csv.DictReader(f) if r['status']=='permitted_processed_cells'}
    with (baseline/'semantic_validation.csv').open(encoding='utf-8',newline='') as f:
        reviewed = {(r['code'],r['revision_year'],r['reason']) for r in csv.DictReader(f)
                    if r['status']=='conditional'}
    if rules and (ARCHIVE not in permitted or any((code,r['fiscal_year'],r['interval_id']) not in reviewed
                                                  for code,r in rules.items())):
        raise ValueError('Conditional interval lacks a semantic or licensing decision')
    counts = Counter()
    admitted = set()
    with ExitStack() as stack:
        original = stack.enter_context(gzip.open(baseline/INPUT,'rt',encoding='utf-8',newline=''))
        writers = {}
        for status,name in FILENAME.items():
            binary = stack.enter_context((out/name).open('wb'))
            gzip_stream = stack.enter_context(gzip.GzipFile(filename='',fileobj=binary,mode='wb',mtime=0))
            handle = stack.enter_context(io.TextIOWrapper(gzip_stream,encoding='utf-8',newline=''))
            writer = csv.writer(handle,lineterminator='\n')
            writer.writerow(['candidate_id','status','reason','month','code','value','source','member','sheet','row','column']
                            if status in ('validated','conditional') else ['candidate_id','status','reason'])
            writers[status] = writer
        for index,row in enumerate(csv.DictReader(original),1):
            status,reason,month = decide(row,rules)
            counts[row['target'],row['dataset'],row['year'],status] += 1
            output = [index,status,reason]
            if status=='conditional':
                key = row['code'], month
                if key in admitted:
                    raise ValueError(f'Duplicate analytical observation: {key}')
                admitted.add(key)
                output.extend([month,row['code'],row['candidate_value'],*(row[k] for k in
                              ('source','member','sheet','row','column'))])
            writers[status].writerow(output)
    total = sum(counts.values())
    if total != manifest['held']+manifest['validated'] or len(admitted) != 10*len(rules):
        raise ValueError('Incomplete candidate partition or approved monthly coverage')
    with (out/'indicator_adoption_summary.csv').open('w',encoding='utf-8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(SUMMARY_FIELDS)
        for key in sorted({k[:3] for k in counts}):
            values = [counts[*key,status] for status in ('validated','conditional','held','excluded')]
            writer.writerow([*key,*values,sum(values)])
    result = dict(baseline_sha256=sha(baseline/INPUT),total=total,
                  counts={state:sum(v for k,v in counts.items() if k[-1]==state) for state in FILENAME},
                  files={name:sha(out/name) for name in (*FILENAME.values(),'indicator_adoption_summary.csv')})
    (out/'semantic_manifest.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    run(args.baseline,args.out)
