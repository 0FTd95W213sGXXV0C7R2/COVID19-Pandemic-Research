"""Stream priority candidates and independently check targeted workbook cells."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
import gzip
from hashlib import file_digest
import io
import json
from pathlib import Path
import re
from urllib.parse import urlparse
from zipfile import ZipFile

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / 'data/provisional/non_covid_access'
START_CODES = {'150375210':'ami', '150324910':'colorectal',
               '150050410':'joint', '150050510':'joint'}
DISEASES = {'050030':'ami','060035':'colorectal','060040':'colorectal'}
LABELS = {
    'ami': re.compile('ステント.*急性心筋梗塞|急性心筋梗塞.*ステント'),
    'colorectal': re.compile('(結腸|直腸).*悪性腫瘍.*切除'),
    'joint': re.compile('人工関節(置換|再置換).*([股膝]|股関節|膝関節)'),
    'chemotherapy': re.compile('外来(腫瘍)?化学療法|抗悪性腫瘍剤.*(注射|投与)'),
}
FIELDS = 'input dataset year target code source member sheet row column axis unit candidate_value candidate_status reasons analysis_ready'.split()


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream,'sha256').hexdigest()


def write(path, fields, rows):
    with path.open('wb') as binary:
        stream = gzip.GzipFile(filename='',fileobj=binary,mode='wb',mtime=0) if path.suffix=='.gz' else binary
        with io.TextIOWrapper(stream,encoding='utf-8',newline='') as handle:
            writer = csv.DictWriter(handle,fields,lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


def source_path(cache,url):
    parsed = urlparse(url)
    if parsed.scheme != 'https' or parsed.hostname != 'www.mhlw.go.jp':
        raise ValueError('Unsupported source URL')
    return cache / Path(parsed.path).name


def sheets(path, member):
    if path.suffix == '.xls':
        import xlrd
        workbook = xlrd.open_workbook(path)
        for sheet in workbook.sheets():
            yield sheet.name, (tuple(row) for row in sheet.get_rows()), True
        return
    if member:
        with ZipFile(path) as archive:
            content = io.BytesIO(archive.read(member))
    else:
        content = path
    workbook = load_workbook(content,read_only=True,data_only=True)
    try:
        for sheet in workbook:
            yield sheet.title, sheet.values, False
    finally:
        workbook.close()


def source_value(value, xls):
    return (None if value.ctype == 0 else value.value) if xls else value


def unpack_raw(raw):
    if raw.startswith('"') and raw.endswith('"'):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
    return raw


def agrees(raw, actual):
    if actual is None:
        return raw == ''
    if isinstance(actual,(int,float)) and not isinstance(actual,bool):
        try:
            return Decimal(raw) == Decimal(str(actual))
        except InvalidOperation:
            return False
    return raw == str(actual)


def discovery(cache):
    codes = dict(START_CODES)
    for name in ('000711860.xlsx','000821486.xlsx','001742574.zip','001744598.zip'):
        path = cache / name
        if not path.exists():
            continue
        members = ['']
        if path.suffix == '.zip':
            with ZipFile(path) as archive:
                members = [m for m in archive.namelist() if
                           m.startswith('01_医科診療行為/') and '診療月別算定回数' in m and
                           any(part in m for part in ('/K_手術/','/G_注射/','/B_医学管理等/'))]
        for member in members:
            for _, rows, _ in sheets(path,member):
                for row in rows:
                    for i, cell in enumerate(row[:-1]):
                        code = str(cell)
                        if re.fullmatch(r'1[0-9]{8}',code):
                            for target, rule in LABELS.items():
                                if rule.search(str(row[i+1])):
                                    codes.setdefault(code,target)
    return codes


def run(cache,out):
    out.mkdir(parents=True,exist_ok=True)
    manifest = json.loads((INPUT/'manifest.json').read_text())
    codes = discovery(cache)
    candidates = []
    inputs = []
    for entry in manifest['files']:
        name = entry['name']
        path = INPUT/name
        if sha(path)!=entry['sha256'] or path.stat().st_size!=entry['bytes']:
            raise ValueError(f'Input integrity failed: {name}')
        count = 0
        with gzip.open(path,'rt',encoding='utf-8',newline='') as handle:
            for row in csv.DictReader(handle):
                count += 1
                if None in row or None in row.values():
                    raise ValueError(f'Ragged input record: {name}:{count}')
                dataset = row.get('dataset','DPC' if 'disease_code' in row else 'NDB')
                code = row.get('code',row.get('identifier',row.get('disease_code','')))
                if dataset=='DPC':
                    target = DISEASES.get(code[:6])
                    raw = json.loads(row['raw_json']) if 'raw_json' in row else row['raw']
                    if '化学療法実施の再入院' in (row.get('metric') or row.get('measure','')):
                        target = 'chemotherapy'
                else:
                    target = codes.get(code)
                    raw = unpack_raw(row['raw'])
                if not target:
                    continue
                measure = row.get('metric') or row.get('measure') or ''
                candidates.append(dict(input=name,dataset=dataset,year=row.get('year') or row['edition_year'],
                                       target=target,code=code,source=row['source'],member=row['member'],
                                       sheet=row['sheet'],row=int(row['row']),column=int(row['column']),
                                       axis=row.get('axis') or measure,unit=row.get('unit') or row.get('unit_candidate',''),
                                       candidate_value='' if raw is None else str(raw),candidate_status=row['status'],
                                       reasons='',analysis_ready='false'))
        if count!=entry['rows']:
            raise ValueError(f'Unexpected input row count: {name}')
        inputs.append({key:entry[key] for key in ('name','sha256','bytes','rows')})
    by_workbook = defaultdict(list)
    for row in candidates:
        by_workbook[row['source'],row['member']].append(row)
    verified, mapping, source_hashes = [], set(), {}
    locations = Counter((r['source'],r['member'],r['sheet'],r['row'],r['column']) for r in candidates)
    for (url,member), rows in sorted(by_workbook.items()):
        path = source_path(cache,url)
        requested = defaultdict(lambda:defaultdict(list))
        for row in rows:
            requested[row['sheet']][row['row']].append(row)
        found = {}
        if path.exists():
            if url not in source_hashes:
                source_hashes[url] = sha(path)
            try:
                for title, records, xls in sheets(path,member):
                    if title not in requested:
                        continue
                    last_row = max(requested[title])
                    for number, cells in enumerate(records,1):
                        if number in requested[title]:
                            values = tuple(source_value(cell,xls) for cell in cells)
                            for row in requested[title][number]:
                                if 0 < row['column'] <= len(values):
                                    found[title,number,row['column']] = (values[row['column']-1], values)
                        if number >= last_row:
                            break
            except (OSError, ValueError, KeyError) as exc:
                print(f'{path.name}: {type(exc).__name__}')
        for row in rows:
            cell = (row['sheet'],row['row'],row['column'])
            status, original = 'source_unavailable' if not path.exists() else 'coordinate_unverified', ''
            if cell in found:
                original, values = found[cell]
                status = 'match' if agrees(row['candidate_value'],original) else 'mismatch'
                if row['dataset']=='NDB':
                    for i,value in enumerate(values[:-1]):
                        if str(value)==row['code'] and LABELS[row['target']].search(str(values[i+1])):
                            mapping.add((row['dataset'],row['year'],row['target'],row['code'],
                                         str(values[i+1]),url,member,row['sheet'],row['row'],i+1))
            row['reasons'] = '|'.join([status,'definition_scope_revision_or_rights_pending'] +
                                     (['shared_source_coordinate'] if locations[url,member,*cell]>1 else []) +
                                     (['non_numeric_or_suppressed'] if row['candidate_status']!='numeric' else []))
            verified.append(dict(**row,source_value='' if original is None else original,
                                 verification_status=status,source_sha256=source_hashes.get(url,'')))
    write(out/'held_observations.csv.gz',FIELDS,candidates)
    write(out/'validated_observations.csv.gz',FIELDS,[])
    write(out/'source_cell_verification.csv.gz',FIELDS+['source_value','verification_status','source_sha256'],verified)
    map_fields = 'dataset year target code published_label source member sheet row code_column'.split()
    write(out/'procedure_code_mapping.csv',map_fields,
          [dict(zip(map_fields,r)) for r in sorted(mapping)])
    counts = Counter((r['target'],r['year'],r['dataset'],r['verification_status']) for r in verified)
    write(out/'coverage_report.csv',['target','year','dataset','candidates','match','mismatch','unverified'],
          [dict(target=t,year=y,dataset=d,candidates=sum(counts[t,y,d,s] for s in statuses),
                match=counts[t,y,d,'match'],mismatch=counts[t,y,d,'mismatch'],
                unverified=sum(counts[t,y,d,s] for s in ('source_unavailable','coordinate_unverified')))
           for t,y,d in sorted({k[:3] for k in counts}) for statuses in
           [('match','mismatch','source_unavailable','coordinate_unverified')]])
    files = {p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.iterdir())
             if p.name in ('held_observations.csv.gz','validated_observations.csv.gz',
                           'source_cell_verification.csv.gz','procedure_code_mapping.csv','coverage_report.csv')}
    result = dict(candidate_status=Counter(r['candidate_status'] for r in candidates),
                  inputs=inputs,files=files,sources=source_hashes,
                  requested_sources=sorted({url for url,_ in by_workbook}),held=len(candidates),validated=0,
                  verification=Counter(r['verification_status'] for r in verified),
                  shared_coordinate_groups=sum(n>1 for n in locations.values()),
                  journal='See the dated audit report for the execution record.')
    (out/'manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    run(args.cache,args.out)
