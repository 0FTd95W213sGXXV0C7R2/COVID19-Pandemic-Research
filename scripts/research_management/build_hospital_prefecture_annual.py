"""Normalize the annual prefectural hospital report directly from Git blobs."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
RAW = 'data/raw/mhlw/hospital_report_prefecture/annual'
META = ROOT / 'data/metadata/non_covid_access'
NATIONAL = ROOT / 'data/processed/mhlw/hospital_report/integrated_v1'
YEARS = range(2017, 2025)
PREFECTURES = '北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄'.split()
METRICS = ('inpatient_days','new_admissions','discharges','outpatient','hospital_count',
           'bed_occupancy','bed_count','average_length_of_stay','inpatient_days','new_admissions',
           'discharges','bed_occupancy','bed_count','average_length_of_stay')
UNITS = dict(inpatient_days='person_days',outpatient='person_visits',hospital_count='facilities',
             bed_count='beds',bed_occupancy='percent',average_length_of_stay='days')
GROUPS = {'指定都市・特別区(再掲)':'designated_city_or_ward','中核市(再掲)':'core_city'}
HOSPITALS = {'精神科病院':'psychiatric','一般病院':'general',
             '療養病床及び一般病床のみの病院':'general_and_long_term_only','その他の一般病院':'other_general'}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def clean(value):
    return ''.join(unicodedata.normalize('NFKC', value).split())


def csv_rows(text):
    return list(csv.reader(io.StringIO(text, newline='')))


def load(name):
    return json.loads((META / name).read_text(encoding='utf-8'))


def blob_inventory(ref):
    first = load('hospital_report_prefecture_audit_20261129_114928.json')
    second = load('hospital_report_prefecture_audit_20261129_115753.json')
    t01 = load('hospital_report_T01_audit_20261129_120104.json')
    registrations = defaultdict(list)
    for record in first['registration'] + second['registration']:
        if not record['byte_match']:
            raise ValueError(record['path'])
        registrations[record['path']].append(record)
    sources = {r['path']: (r['file_id'],r['url']) for r in first['accepted']}
    expected = {f'{RAW}/{y}/T{t:02}_{y}.csv' for y in YEARS for t in range(1,15)}
    for record in t01['results']:
        y = record['year']
        path = f'{RAW}/{y}/T01_{y}.csv'
        if not record['validation']['passed']:
            raise ValueError(path)
        registrations[path].append(record)
        sources[path] = record['source_file_id'], record['source_url']
    tree = {}
    for line in git('ls-tree','-r','-z',ref,'--',RAW).decode().split('\0'):
        if line:
            meta,path = line.split('\t')
            tree[path] = meta.split()[2]
    if not (expected == tree.keys() == registrations.keys() == sources.keys()):
        raise ValueError(f'Inventory mismatch: missing {expected-tree.keys()}, extra {tree.keys()-expected}')
    for path,oid in sorted(tree.items()):
        blob = git('cat-file','blob',oid)
        digest = sha256(blob).hexdigest()
        for record in registrations[path]:
            if (digest,len(blob),oid) != (record['sha256'],record['bytes'],record.get('blob_sha',oid)):
                raise ValueError(f'Acquisition audit mismatch: {path}')
        yield path,oid,digest,blob,sources[path]


def normalize(path, blob):
    y, t = map(int, re.search(r'/([0-9]{4})/T([0-9]{2})_',path).groups())
    rows = csv_rows(blob.decode('cp932'))
    i, = (i for i,r in enumerate(rows) if r and clean(r[0])=='全国')
    width = len(rows[i])
    heads = [r[1:] for r in rows[:i] if len(r)==width and not r[0]]
    if len(heads) != (3 if t in (1,2,3,5,6,7,8) else 1):
        raise ValueError(f'Unexpected header depth: {path}')
    notes = [(j+1,r[0]) for j,r in enumerate(rows[:i]) if r and r[0]]
    title = clean(rows[1][0])
    if not re.search(fr'第0?{t}表',title):
        raise ValueError(path)
    if [clean(r[0]) for r in rows[i+1:i+48]] != PREFECTURES:
        raise ValueError(f'Unexpected prefectures: {path}')
    metric = METRICS[t-1]
    fields = []
    parents = [''] * len(heads)
    for column, values in enumerate(zip(*heads), 2):
        for level, raw in enumerate(values):
            if raw:
                parents[level:] = [clean(raw)] + ['']*(len(heads)-level-1)
        label = '|'.join(v for v in parents if v)
        fields.append(dict(source_column=column,column_path=label,
                           original_headers=json.dumps(values,ensure_ascii=False),
                           classification_relisted=int('再掲' in label)))
    geography = 'national'
    observations = []
    specific_note = any('豪雨' in note for _,note in notes)
    for j,row in enumerate(rows[i:],i+1):
        if not row or not any(row):
            continue
        name = clean(row[0])
        if name in GROUPS and not any(row[1:]):
            geography = GROUPS[name]
            continue
        if len(row)!=width or not name:
            raise ValueError(f'Unprocessed source row: {path}:{j}')
        code = ''
        if j == i+1:
            code = '00'
        elif j <= i+48:
            geography,code = 'prefecture',f'{j-i-1:02}'
        elif geography not in GROUPS.values():
            raise ValueError(f'Unclassified geography: {path}:{j}')
        for field, raw in zip(fields,row[1:]):
            mark = clean(raw)
            if re.fullmatch(r'-?\d+(?:\.\d+)?',mark):
                value, missing = mark,''
            else:
                value = ''
                missing = {'-':'no_count_symbol','…':'unknown_or_unsuitable',
                           '...':'unknown_or_unsuitable','・':'not_applicable','':'blank'}.get(mark)
                if missing is None:
                    raise ValueError(f'Unknown source symbol: {path}:{j}:{raw}')
            flags = []
            if specific_note and (geography=='national' or (y==2018 and code=='34') or (y==2020 and code=='43')):
                flags.append('disaster_source_note')
            if y==2024 and '介護療養病床' in field['column_path']:
                flags.append('care_bed_abolition_context')
            observations.append(dict(year=y,table=t,indicator=metric,unit=UNITS.get(metric,'persons'),
                                     period_kind='june_end_snapshot' if t in (5,7,13) else 'calendar_year',
                                     geography_level=geography,prefecture_code=code,geography_label=name,
                                     raw_geography=row[0],geography_relisted=int(geography in GROUPS.values()),
                                     **{k:v for k,v in field.items() if k!='original_headers'},
                                     value=value,raw_value=raw,missing_reason=missing,quality_flag='|'.join(flags),
                                     source_path=path,source_row=j))
    return observations, fields, notes, rows[1][0], rows[0][3]


def write(path, rows):
    with path.open('wb') as raw:
        handle = gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) if path.suffix=='.gz' else raw
        with io.TextIOWrapper(handle,encoding='utf-8',newline='') as file:
            writer = csv.DictWriter(file, list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


def match_key(row):
    parts = row['column_path'].replace('(再掲)','').split('|')
    if '地域医療支援病院' in parts or row['table']==5:
        return None
    if row['table']>=9:
        bed = parts[0]
        if bed=='介護療養病床を除く全病床':
            return None
        return ('all','all' if bed=='全病床' and row['table']!=14 else bed,
                'national_total' if bed=='全病床' and row['table']!=14 else 'national_bed')
    if parts==['総数']:
        return ('all','全病床','national_bed') if row['table']==8 else ('all','all','national_total')
    if row['table']==8:
        return None
    if parts[-1].endswith('病床') and 'その他の一般病院' in parts:
        return 'other_general',parts[-1],'hospital_bed'
    return HOSPITALS.get(next((p for p in reversed(parts) if p in HOSPITALS),''),'unmapped'),'all','hospital_type'


def compare(groups):
    with (NATIONAL/'analysis_observations.csv').open(encoding='utf-8',newline='') as file:
        national = {(int(r['year']),int(r['month']),r['indicator'],r['hospital_type'],r['bed_type'],r['classification_scope']):r
                    for r in csv.DictReader(file)}
    for group in groups.values():
        row, = [r for r in group if r['geography_level']=='national']
        prefectures = [r for r in group if r['geography_level']=='prefecture']
        if len(prefectures)!=47:
            raise ValueError(row['source_path'])
        rate = row['indicator'] in ('bed_occupancy','average_length_of_stay')
        key = match_key(row)
        metric = {'bed_count':'month_end_beds','bed_occupancy':'month_end_bed_occupancy'}.get(row['indicator'],row['indicator'])
        month = 6 if row['period_kind']=='june_end_snapshot' else 0
        ref = national.get((row['year'],month,metric,*key)) if key else None
        total = None
        if rate:
            aggregation = 'non_additive'
        elif not row['value'] or any(not r['value'] for r in prefectures):
            aggregation = 'non_numeric_component'
        else:
            total = sum(Decimal(r['value']) for r in prefectures)
            aggregation = 'match' if total==Decimal(row['value']) else 'mismatch'
        month_refs = [national.get((row['year'],m,metric,*key)) for m in range(1,13)] if key else []
        monthly_total = None
        if month:
            month_status = 'june_snapshot_checked_in_reference' if ref else 'no_matching_scope'
        elif rate:
            month_status = 'non_additive'
        elif not ref:
            month_status = 'no_matching_scope'
        elif not row['value'] or not all(r and r['value'] for r in month_refs):
            month_status = 'non_numeric_component'
        else:
            monthly_total = sum(Decimal(r['value']) for r in month_refs)
            month_status = 'match' if monthly_total==Decimal(row['value']) else 'mismatch'
        status = ('no_matching_scope' if not ref else 'non_numeric_component' if not row['value'] or not ref['value']
                  else 'match' if Decimal(row['value'])==Decimal(ref['value']) else 'mismatch')
        yield dict(year=row['year'],table=row['table'],column=row['source_column'],column_path=row['column_path'],
                   local_national=row['raw_value'],prefecture_sum=total,prefecture_sum_status=aggregation,
                   national_reference=ref['raw_value'] if ref else '',national_reference_status=status,
                   national_reference_period='june_end_snapshot' if month else 'annual',
                   national_monthly_sum=monthly_total,national_monthly_status=month_status,
                   national_source_path=ref['source_path'] if ref else '',
                   national_source_row=ref['source_row'] if ref else '')


def build(ref,out):
    out.mkdir(parents=True,exist_ok=True)
    data, registry, dictionary = [],[],[]
    groups = defaultdict(list)
    for path,oid,digest,blob,source in blob_inventory(ref):
        observations,fields,notes,title,unit = normalize(path,blob)
        data.extend(observations)
        first = observations[0]
        for row in observations:
            groups[path,row['source_column']].append(row)
        dictionary.extend(dict(year=first['year'],table=first['table'],indicator=first['indicator'],
                               unit=first['unit'],period_kind=first['period_kind'],**field) for field in fields)
        registry.append(dict(path=path,year=first['year'],table=first['table'],source_file_id=source[0],
                             source_url=source[1],blob_sha=oid,sha256=digest,bytes=len(blob),
                             encoding='cp932',schema_id=sha256(json.dumps(
                                 [f['original_headers'] for f in fields],ensure_ascii=False
                             ).encode()).hexdigest()[:12],title=title,raw_unit=unit,records=len(observations),
                             geography_counts=json.dumps(Counter(r['geography_level'] for r in observations)),
                             notes=json.dumps(notes,ensure_ascii=False)))
    coords = {(r['source_path'],r['source_row'],r['source_column']) for r in data}
    if len(coords)!=len(data):
        raise ValueError('Duplicate source coordinates')
    audit = list(compare(groups))
    write(out/'observations.csv.gz',data)
    write(out/'source_registry.csv',registry)
    write(out/'data_dictionary.csv',dictionary)
    write(out/'national_comparison.csv',audit)
    report = dict(raw_tables=len(registry),records=len(data),unprocessed_cells=0,
                  schemas=len({r['schema_id'] for r in registry}),
                  national_annual=Counter(r['national_reference_status'] for r in audit
                                          if r['national_reference_period']=='annual'),
                  national_june=Counter(r['national_reference_status'] for r in audit
                                        if r['national_reference_period']=='june_end_snapshot'),
                  geography=Counter(r['geography_level'] for r in data),
                  missing=Counter(r['raw_value'] for r in data if not r['value']),
                  quality_flags=Counter(r['quality_flag'] for r in data if r['quality_flag']),
                  comparisons={k:Counter(r[k] for r in audit) for k in (
                      'prefecture_sum_status','national_reference_status','national_monthly_status')})
    (out/'quality.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref',default='HEAD')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    build(args.ref,args.out)
