"""Read-only tracked research audit and explicit, verified transfer."""
import argparse
import csv
import hashlib
import json
import re
from urllib.parse import urlsplit, unquote
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, date
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from zoneinfo import ZoneInfo

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
REG = ROOT / 'data/metadata/consolidation'
sys.path.insert(0, str(ROOT/'scripts'))
import audit_mhlw_weekly_inpatient_survey as weekly


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def tracked(ref):
    entries = {}
    tree = subprocess.check_output(['git','ls-tree','-r','-z',ref],cwd=ROOT)
    for entry in tree.decode().split('\0')[:-1]:
        metadata,path = entry.split('\t',1)
        mode,kind,blob = metadata.split()
        if kind=='blob' and mode!='120000':
            entries[path] = blob
    return entries


def csv_stream(path):
    for encoding in ('utf-8-sig','cp932'):
        try:
            with path.open(encoding=encoding,newline='') as f:
                for _ in f:
                    pass
            return path.open(encoding=encoding,newline='')
        except UnicodeDecodeError:
            continue
    raise ValueError('CSV: encoding undetermined')


def csv_rows(path):
    with csv_stream(path) as f:
        return list(csv.DictReader(f,strict=True))


def inspect(path):
    result = {}
    if path.suffix.lower()=='.csv':
        with csv_stream(path) as f:
            reader = csv.reader(f,strict=True)
            header = next(reader,[])
            dates = [i for i,v in enumerate(header) if v.strip().lower() in
                     {'date','snapshot_date','period_start_date','period_end_date','年月日'}]
            result.update(rows=0,columns=len(header),ragged_rows=0,blank_cells=0,header=header)
            bounds = []
            for row in reader:
                if not row:
                    continue
                result['rows'] += 1
                result['ragged_rows'] += len(row)!=len(header)
                result['blank_cells'] += sum(not x.strip() for x in row)
                for i in dates:
                    if i<len(row) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',row[i]):
                        bounds = [min(bounds[0],row[i]),max(bounds[1],row[i])] if bounds else [row[i]]*2
            result['period'] = bounds
    elif path.suffix.lower()=='.xlsx':
        with ZipFile(path) as archive:
            bad = archive.testzip()
            if bad:
                raise ValueError(f'ZIP CRC: {bad}')
        workbook = load_workbook(path,read_only=True,data_only=True)
        try:
            result['sheets'] = workbook.sheetnames
            result['sheet_count'] = len(workbook.sheetnames)
        finally:
            workbook.close()
    return result


def write_csv(path, records):
    if records:
        with path.open('w',encoding='utf-8',newline='') as f:
            out = csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(records)


def groups(records, field):
    matches = defaultdict(list)
    for r in records:
        if r.get(field):
            matches[r[field]].append(r['path'])
    return {k:v for k,v in matches.items() if len(v)>1}


def weekly_check(entries):
    path = 'data/metadata/mhlw/weekly_inpatient_survey_manifest.json'
    manifest = json.loads((ROOT/path).read_text())
    by_hash = defaultdict(list)
    for row in entries:
        by_hash[row['sha256']].append(row['path'])
    result = []
    for item in manifest['results']:
        if item['status']!='downloaded':
            continue
        audit = weekly.inspect(item)
        signature = audit.get('schema_signature')
        digest = sha(ROOT/item['local_path'])
        result.append(dict(date=item['snapshot_date'],sha256=digest,canonical_path=item['local_path'],
                           paths=by_hash[digest],schema=hashlib.sha256(signature.encode()).hexdigest()[:10] if signature else '',
                           sheets=audit.get('sheet_names'),missing_prefectures=audit.get('missing_prefecture_names'),
                           status=audit['status']))
    dates = sorted(date.fromisoformat(s['date']) for s in result)
    return dict(files=len(entries),unique_sha256=len(by_hash),manifest_rows=len(result),
                matched=sum(len(s['paths']) for s in result),schemas=len({s['schema'] for s in result if s['schema']}),
                interval_days=Counter((b-a).days for a,b in zip(dates,dates[1:])),snapshots=result)


def support_check():
    base = ROOT/'data/economy/support_policy'
    data = {p.stem:csv_rows(p) for p in sorted(base.glob('d381*.csv'))}
    fields = tuple(data['d381h_integrated'][0])
    key = lambda row: tuple(row.get(k,'') for k in fields)
    full,eligible,provisional = (data['d381'+k] for k in ('h_integrated','j_analysis_eligible','j_provisional'))
    return dict(counts={k:len(v) for k,v in data.items()},
                flags={k:Counter(r['verification'] for r in v) for k,v in data.items()},
                eligible_unverified=sum(r['verification']!='Excel原セル照合済み' for r in eligible),
                partition_matches=Counter(map(key,full))==Counter(map(key,eligible+provisional)))


def transfer(src, destination, expected, apply=False):
    if sha(src)!=expected:
        raise ValueError('Source SHA-256 mismatch')
    inspect(src)
    if destination.exists() or destination.is_symlink():
        if destination.is_symlink() or not destination.is_file() or sha(destination)!=expected:
            raise FileExistsError(destination)
        return {'sha256':expected,'bytes':src.stat().st_size,'copied':False}
    if apply:
        destination.parent.mkdir(parents=True,exist_ok=True)
        with src.open('rb') as source,destination.open('xb') as target:
            shutil.copyfileobj(source,target)
        if sha(destination)!=expected:
            raise ValueError('Destination SHA-256 mismatch')
    return {'sha256':expected,'bytes':src.stat().st_size,'copied':apply}


def master_check():
    expected = json.loads((REG/'master_hashes.json').read_text())
    return {p:(ROOT/p).is_file() and sha(ROOT/p)==v for p,v in expected.items()}


def fdma_check():
    path = ROOT/'data/raw/fdma/emergency_transport/coronavirus_data.xlsx'
    observations = csv_rows(ROOT/'data/processed/fdma/emergency_transport/weekly_long.csv')
    digest = sha(path)
    workbook = load_workbook(path,data_only=True)
    counts = Counter()
    seen = Counter()
    try:
        for row in observations:
            key = row['source_sheet'],row['source_cell']
            seen[key] += 1
            counts['hash_mismatch'] += row['source_file_sha256']!=digest
            if not row['value']:
                counts['published_blank'] += 1
                continue
            value = workbook[key[0]][key[1]].value
            try:
                expected = float(row['value'])
                matched = float(value)==expected
            except (TypeError,ValueError):
                matched = str(value)==row['value']
            counts['value_match' if matched else 'value_pending'] += 1
    finally:
        workbook.close()
    return dict(rows=len(observations),counts=counts,duplicate_source_coordinates=sum(n-1 for n in seen.values()),
                current_period=[min(r['period_start_date'] for r in observations if r['comparison_basis']=='current_period'),
                                max(r['period_end_date'] for r in observations if r['comparison_basis']=='current_period')],
                aggregation=Counter(r['aggregation_level'] for r in observations))


def validate_registries():
    records = csv_rows(REG/'dataset_registry.csv')
    ids = [r['dataset_id'] for r in records]
    errors = []
    if len(ids)!=len(set(ids)):
        errors.append('duplicate dataset ID')
    for row in records:
        if not (ROOT/row['evidence_path']).exists() or not row['source']:
            errors.append(row['dataset_id'])
    for moved in csv_rows(REG/'migration_registry.csv'):
        path = ROOT/moved['path']
        if not path.is_file() or sha(path)!=moved['sha256']:
            errors.append(moved['path'])
    recovery = REG/'github_recovery.csv'
    if recovery.exists():
        for row in csv_rows(recovery):
            path = ROOT/row['path']
            if not path.is_file() or sha(path)!=row['sha256']:
                errors.append(row['path'])
    for name in ('README.md','PROJECT_STATUS.md','docs/RESEARCH_DATA_MANAGEMENT.md','docs/DATA_QUALITY_REPORT.md'):
        path = ROOT/name
        # Check explicit new management links and their linked local files.
        content = path.read_text()
        if name in ('README.md','PROJECT_STATUS.md'):
            content = content.split('## 2026-11-29 研究データ集約監査',1)[-1].split('## ',1)[0]
        for target in re.findall(r'\]\(([^)]+)\)',content):
            link = urlsplit(target)
            if not link.scheme and link.path and not (path.parent/unquote(link.path)).exists():
                errors.append(f'{name}: {target}')
    return errors


def run(ref,out,check):
    start = datetime.now(ZoneInfo('Asia/Tokyo'))
    ticks = time.monotonic()
    files = []
    errors = []
    tree = tracked(ref)
    if tree!=tracked('HEAD'):
        raise ValueError('Audit ref must match the checked-out tree')
    files_changed = subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT).decode().splitlines()
    if files_changed:
        raise ValueError('Working tree differs from HEAD: '+', '.join(files_changed))
    for name,blob in tree.items():
        path = ROOT/name
        row = dict(path=name,filename=path.name,extension=path.suffix,bytes=None,sha256='',git_blob=blob,
                   dataset='/'.join(name.split('/')[:3]),format=path.suffix.lower(),state='format_unchecked',
                   metadata='',source_evidence='未照合')
        try:
            row.update(bytes=path.stat().st_size,sha256=sha(path))
            if path.suffix.lower() in ('.csv','.xlsx'):
                info = inspect(path)
                row.update(state='readable',metadata=json.dumps(info,ensure_ascii=False))
                if any(re.search('source_url|canonical_url|file_sha256',c) for c in info.get('header',[])):
                    row['source_evidence']='出典列あり'
        except (OSError,ValueError,csv.Error,InvalidFileException,ET.ParseError,BadZipFile) as exc:
            row['state']='read_error'
            errors.append(dict(path=name,error=str(exc)))
        files.append(row)
    master = master_check()
    support = support_check()
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'file_inventory.csv',files)
    exact = groups(files,'sha256')
    candidates = {k:v for k,v in groups(files,'filename').items()
                  if len({r['sha256'] for r in files if r['filename']==k})>1}
    measure = lambda prefix:[r for r in files if r['path'].startswith(prefix)]
    gmis = measure('data/raw/mhlw/gmis_all_snapshots/')
    gdates = sorted(date.fromisoformat(r['filename'][:10]) for r in gmis)
    rt = next(r for r in files if r['filename']=='EpiForecasts_Japan_Rt_20200830_20220331.csv')
    rt_dates = [date.fromisoformat(r['date']) for r in csv_rows(ROOT/rt['path'])]
    report = dict(fdma=fdma_check(),registry_errors=validate_registries(),ref=ref,started_jst=start.isoformat(),files=len(files),errors=errors,
                  states=Counter(r['state'] for r in files),master=master,
                  exact_groups=len(exact),extra_exact_files=sum(len(v)-1 for v in exact.values()),
                  similar_name_groups=len(candidates),support=support,
                  weekly=weekly_check(measure('data/raw/mhlw/weekly_inpatient_survey/')),
                  gmis=dict(files=len(gmis),unique_sha256=len({r['sha256'] for r in gmis}),
                            range=[str(gdates[0]),str(gdates[-1])],
                            intervals=Counter((b-a).days for a,b in zip(gdates,gdates[1:])),
                            schemas=len({tuple(json.loads(r['metadata']).get('header',[])) for r in gmis if r['metadata']})),
                  rt=dict(rows=len(rt_dates),duplicate_dates=len(rt_dates)-len(set(rt_dates)),
                          missing_days=(max(rt_dates)-min(rt_dates)).days+1-len(set(rt_dates))),
                  finished_jst=datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(),seconds=round(time.monotonic()-ticks,2))
    (out/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    (out/'duplicates.json').write_text(json.dumps(dict(exact=exact,same_name_candidates=candidates),ensure_ascii=False,indent=2)+'\n')
    (out/'summary.md').write_text(f"# 実ファイル監査\n\n{report['finished_jst']}。{len(files)}ファイル、完全重複の余剰{report['extra_exact_files']}件、読込エラー{len(errors)}件。\n")
    if check and (errors or report['registry_errors'] or not all(master.values()) or support['eligible_unverified'] or not support['partition_matches'] or report['fdma']['counts'].get('hash_mismatch') or report['fdma']['counts'].get('value_pending')):
        raise SystemExit(1)


def main():
    p = argparse.ArgumentParser()
    commands = p.add_subparsers(dest='command',required=True)
    a = commands.add_parser('audit')
    a.add_argument('--ref',default='HEAD')
    a.add_argument('--out',type=Path,required=True)
    a.add_argument('--check',action='store_true')
    t = commands.add_parser('transfer')
    t.add_argument('source',type=Path)
    t.add_argument('destination',type=Path)
    t.add_argument('sha256')
    t.add_argument('--apply',action='store_true')
    args = p.parse_args()
    if args.command=='audit':
        run(args.ref,args.out,args.check)
    else:
        print(json.dumps(transfer(args.source,args.destination,args.sha256,args.apply)))


if __name__=='__main__':
    main()
