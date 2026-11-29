"""Rebuild hospital report observations and audit the published values."""
import argparse
import calendar
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha1, sha256
import io
import json
from pathlib import Path
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('data/processed/mhlw/hospital_report')
META = Path('data/metadata/non_covid_access')
RAW = 'data/raw/mhlw/hospital_report'
DETAIL = ('inpatient_days', 'month_end_inpatients', 'new_admissions', 'transfers_in',
          'discharges', 'transfers_out', 'month_end_bed_occupancy',
          'average_length_of_stay', 'month_end_beds')
TYPES = dict(zip(('精神科病院', '一般病院', '療養病床及び一般病床のみの病院', 'その他の一般病院'),
                 ('psychiatric', 'general', 'general_and_long_term_only', 'other_general')))
UNITS = dict(inpatient_days='person_days', outpatient='person_visits',
             average_length_of_stay='days', month_end_bed_occupancy='percent', month_end_beds='beds')
TOL = Decimal('0.050001')
CARE = '介護療養病床'


def read(path):
    with (ROOT / path).open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def write(path, rows):
    with path.open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def sources():
    manifest = read(BASE / 'hospital_report_source_manifest.csv')
    supplement = json.loads((ROOT / META / 'hospital_report_supplement_audit_20261129_112918.json').read_text())
    registrations = {r['path']: r for r in supplement['registration']}
    for source in supplement['results']:
        record = registrations[source['path']]
        if not record['byte_match'] or any(record[k] != source[k] for k in ('sha256', 'blob_sha', 'bytes')):
            raise ValueError(source['path'])
        manifest.append(dict(year=str(source['year']), indicator=source['key'],
                             table_number=str(source['table']), source_file_id=source['source_file_id'],
                             source_url=source['source_url'], source_path=source['path'],
                             source_blob_sha=source['blob_sha'], sha256=source['sha256'],
                             bytes=str(source['bytes']), encoding=source['validation']['encoding'],
                             classification_rows=str(source['validation']['data_rows'])))
    for path in sorted((ROOT / META).glob('hospital_report_*audit_20261129_11*.json')):
        for source in json.loads(path.read_text()).get('source_audits', []):
            matches = [r for r in manifest if r['year'] == str(source['year']) and r['indicator'] == source['indicator']]
            if len(matches) != 1 or any(matches[0][k] != source[v] for k,v in
                                        [('sha256','sha256'),('source_blob_sha','git_blob_sha')]):
                raise ValueError(f'Acquisition audit mismatch: {path} {source["indicator"]}')
    return sorted(manifest, key=lambda row: (row['year'], int(row['table_number'])))


def classify(label, indicator):
    clean = ''.join(label.split()).replace('（再掲）', '')
    if indicator == 'average_length_of_stay':
        return 'all', clean, 'national_bed', False
    if clean == '総数':
        return 'all', 'all', 'national_total', False
    if clean in TYPES:
        return TYPES[clean], 'all', 'hospital_type', False
    geographic_bed_total = not label.startswith('　')
    return ('all' if geographic_bed_total else 'other_general', clean,
            'national_bed' if geographic_bed_total else 'hospital_bed', '再掲' in label)


def extract(source):
    path = source['source_path']
    blob = (ROOT / path).read_bytes()
    git_hash = sha1(f'blob {len(blob)}\0'.encode() + blob).hexdigest()
    if (str(len(blob)), sha256(blob).hexdigest(), git_hash) != (
            source['bytes'], source['sha256'], source['source_blob_sha']):
        raise ValueError(f'Source bytes differ from manifest: {path}')
    lines = list(csv.reader(io.StringIO(blob.decode(source['encoding']), newline='')))
    headings = ['総数', *(f'{n}月' for n in range(1, 13))]
    headers = [i for i,r in enumerate(lines) if
               [unicodedata.normalize('NFKC', v).strip() for v in r[1:]] == headings]
    if len(headers) != 1:
        raise ValueError(f'Unrecognized header: {path}')
    header = headers[0]
    table, year = int(source['table_number']), int(source['year'])
    count = int(source['classification_rows'])
    data = lines[header+1:header+1+count]
    if len(data) != count or any(len(r) != 14 for r in data):
        raise ValueError(f'Unexpected data dimensions: {path}')
    notes = [' '.join(c for c in r if c) for r in lines[:header] + lines[header+1+count:]]
    rain_explicit = any('豪雨' in note for note in notes)
    rain_months = {2018: (7, 8), 2020: (6, 7)}.get(year, ())
    for ordinal, row in enumerate(data, header+2):
        label, *cells = row
        if table in (47, 50):
            indicator = DETAIL[ordinal-header-2]
            bed = '療養病床' if table == 47 else CARE
            hospital, scope, relisted = 'all', 'national_bed', False
        else:
            indicator = source['indicator']
            hospital, bed, scope, relisted = classify(label, indicator)
        for month, raw in enumerate(cells):
            try:
                value = str(Decimal(raw).normalize())
                value = format(Decimal(value), 'f')
            except ArithmeticError:
                value = ''
            missing = ''
            if not value:
                if table in (47, 50) and month == 0 and indicator in ('month_end_beds', 'month_end_inpatients'):
                    missing = 'annual_snapshot_not_applicable'
                elif year == 2024 and bed == CARE and month >= 3:
                    missing = 'structural_not_applicable'
                else:
                    missing = 'unclassified_source_symbol'
            aggregation = 'monthly'
            if not month:
                aggregation = ('not_applicable' if missing == 'annual_snapshot_not_applicable' else
                               'published_sum_of_snapshots' if indicator in ('month_end_beds','month_end_inpatients') else
                               'published_annual_statistic' if indicator in ('month_end_bed_occupancy',
                                                                           'average_length_of_stay') else 'annual_sum')
            flags = []
            if indicator == 'month_end_bed_occupancy' and value and Decimal(value) > 100:
                flags.append('occupancy_above_100')
            if rain_months and (month in rain_months or month == 0):
                flags.append('heavy_rain_source_note' if rain_explicit else 'heavy_rain_related_table_only')
            if missing == 'structural_not_applicable':
                flags.append('bed_category_abolished_2024')
            yield dict(year=str(year), geography='Japan', indicator=indicator, hospital_type=hospital,
                       bed_type=bed, classification_scope=scope, is_relisted=str(relisted),
                       original_label=label, value=value, raw_value=raw, unit=UNITS.get(indicator,'persons'),
                       missing_reason=missing, quality_flag=';'.join(flags), source_file_id=source['source_file_id'],
                       source_path=path, source_blob_sha=git_hash, source_row=str(ordinal),
                       month=str(month), date=f'{year}-{month:02}-01' if month else '',
                       aggregation=aggregation, table=str(table)), notes


def observation_key(row):
    return tuple(row[k] for k in ('year','month','indicator','hospital_type','bed_type','classification_scope'))


def formula_checks(rows):
    lookup = {(observation_key(r), r['table']): r for r in rows}
    def value(r, indicator, table, month=None):
        key = list(observation_key(r))
        key[2] = indicator
        if month is not None:
            key[1] = str(month)
        item = lookup.get((tuple(key), str(table)))
        return Decimal(item['value']) if item and item['value'] else None

    for row in rows:
        table, month, year = map(int, (row['table'], row['month'], row['year']))
        metric = row['indicator']
        abolition_denominator = False
        if metric == 'month_end_bed_occupancy':
            bed_table = table if table in (47,50) else 17
            if month:
                num = value(row, 'month_end_inpatients', table if table in (47,50) else 10)
                den = value(row, 'month_end_beds', bed_table)
            else:
                num = value(row, 'inpatient_days', table if table in (47,50) else 9)
                beds = [value(row, 'month_end_beds', bed_table, i) for i in range(1,13)]
                # The official abolition note establishes zero capacity after March
                # for this denominator only. Source cells remain unchanged.
                if year == 2024 and row['bed_type'] == CARE:
                    abolition_denominator = any(b is None for b in beds[2:])
                    beds = [Decimal(0) if i >= 3 and b is None else b for i,b in enumerate(beds,1)]
                den = (sum(b * calendar.monthrange(year,i)[1] for i,b in enumerate(beds,1))
                       if None not in beds else None)
            scale = 100
        elif metric == 'average_length_of_stay' and table in (47,50):
            num = value(row, 'inpatient_days', table)
            flows = [value(row, k, table) for k in ('new_admissions','discharges','transfers_in','transfers_out')]
            den = sum(flows) if None not in flows else None
            scale = 2
        else:
            continue
        calculated = num * scale / den if num is not None and den else None
        published = Decimal(row['value']) if row['value'] else None
        delta = abs(calculated-published) if calculated is not None and published is not None else None
        status = 'not_calculable' if delta is None else 'pass' if delta <= TOL else 'mismatch'
        yield dict(year=year, month=month, table=table, indicator=metric, hospital_type=row['hospital_type'],
                   bed_type=row['bed_type'], source_row=row['source_row'], published=row['raw_value'],
                   numerator=num, denominator=den, calculated=calculated, absolute_difference=delta, status=status,
                   denominator_rule='zero_capacity_per_abolition_note' if abolition_denominator else '',
                   reason=('published_non_numeric' if published is None else
                           'missing_component_or_zero_denominator' if calculated is None else ''))


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    manifest = sources()
    tree = subprocess.check_output(['git','ls-tree','-r','HEAD','--',RAW], cwd=ROOT, text=True)
    tracked = {line.split('\t')[1]: line.split()[2] for line in tree.splitlines()}
    if len(manifest) != 80 or tracked != {r['source_path']:r['source_blob_sha'] for r in manifest}:
        raise ValueError('Raw Git tree and manifest do not match')
    observations, disaster, ledger = [], [], []
    for source in manifest:
        extracted = list(extract(source))
        observations.extend(r for r,_ in extracted)
        notes = extracted[0][1]
        hits = [note for note in notes if any(word in note for word in ('豪雨','地震','災害','震災','津波','台風','能登'))]
        ledger.append({k:v for k,v in source.items() if k != 'notes'} | {'notes':json.dumps(notes,ensure_ascii=False)})
        disaster.append(dict(source_path=source['source_path'], explicit_notes=' | '.join(hits),
                             assessment='explicit_source_note' if hits else
                             'related_tables_same_year_only' if source['year'] in ('2018','2020') else 'no_explicit_note'))
    previous_diffs = []
    for mode in ('monthly','annual'):
        old = read(BASE / f'hospital_report_{mode}_2017_2024.csv')
        key = lambda r: (r['source_path'],r['source_row'],r.get('month','0'))
        fresh = {key(r): r for r in observations if r['table'] not in ('17','47','50') and
                 (r['month']=='0') == (mode=='annual')}
        if len(fresh) != len(old) or set(fresh) != {key(r) for r in old}:
            raise ValueError(f'Previous {mode} keys differ')
        for row in old:
            other = fresh[key(row)]
            for field, prior in row.items():
                if prior == other[field] or (field=='value' and prior and other[field] and
                                             Decimal(prior)==Decimal(other[field])):
                    continue
                previous_diffs.append(dict(source_path=row['source_path'], source_row=row['source_row'],
                                           month=row.get('month','0'), field=field, prior=prior, rebuilt=other[field]))
    groups = defaultdict(list)
    for row in observations:
        groups[observation_key(row)].append(row)
    comparison, analysis = [], []
    for group in groups.values():
        selected = group[0]
        if len(group) > 1:
            if len(group) != 2:
                raise ValueError('Unexpected multiplicity')
            selected, detail = sorted(group, key=lambda r:int(r['table']))
            if detail['aggregation'] == 'not_applicable':
                status = 'not_comparable_annual_snapshot'
            elif selected['value'] == detail['value']:
                status = 'same_numeric_value' if selected['value'] else 'both_non_numeric'
            else:
                status = 'conflict'
            comparison.append(dict(zip(('year','month','indicator','hospital_type','bed_type','scope'),
                                       observation_key(selected)), primary_table=selected['table'],
                                   detail_table=detail['table'], primary_raw=selected['raw_value'],
                                   detail_raw=detail['raw_value'], status=status))
            if status == 'conflict':
                continue
        analysis.append(selected)
    checks = list(formula_checks(observations))
    preview = read(BASE / 'hospital_report_detail_formula_preview_audit.csv')
    prior = {(int(r['year']),int(r['table']),int(r['month']), metric):r[field]
             for r in preview for metric,field in [('average_length_of_stay','los_status'),
                                                   ('month_end_bed_occupancy','occupancy_status')]}
    transitions = [dict(year=r['year'],table=r['table'],month=r['month'],indicator=r['indicator'],
                        prior=prior[key],rebuilt=r['status'])
                   for r in checks if (key:=(r['year'],r['table'],r['month'],r['indicator'])) in prior
                   and {'not_evaluable':'not_calculable'}.get(prior[key], prior[key]) != r['status']]
    for name, records in [('all_observations',observations),('analysis_observations',analysis),
                          ('overlap_audit',comparison),('formula_audit',checks),('source_registry',ledger),
                          ('disaster_note_audit',disaster)]:
        write(out/f'{name}.csv', records)
    if previous_diffs:
        write(out/'legacy_differences.csv',previous_diffs)
    if transitions:
        write(out/'formula_preview_status_differences.csv',transitions)
    report = dict(raw_files=len(manifest), rows=Counter('annual' if r['month']=='0' else 'monthly' for r in observations),
                  supplement=Counter('annual' if r['month']=='0' else 'monthly' for r in observations
                                     if r['table'] in ('17','47','50')),
                  missing=Counter(r['missing_reason'] for r in observations if r['missing_reason']),
                  legacy_field_differences=Counter(r['field'] for r in previous_diffs),
                  overlap=Counter(r['status'] for r in comparison), analysis_rows=len(analysis),
                  preview_status_differences=len(transitions),
                  analysis_missing=Counter(r['missing_reason'] for r in analysis if r['missing_reason']),
                  formula=Counter(r['status'] for r in checks),
                  formula_by_table={str(t):Counter(r['status'] for r in checks if r['table']==t)
                                    for t in (16,47,50)},
                  disaster_notes=Counter(r['assessment'] for r in disaster))
    (out/'quality.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    build(parser.parse_args().out)
