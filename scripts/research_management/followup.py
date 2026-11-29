"""Reconcile the existing audit with original survey objects."""
import argparse
from collections import Counter
from datetime import datetime
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import json
import re
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

from audit import REG, ROOT, csv_rows, sha, write_csv
import audit_mhlw_gmis_all_snapshots as gmis


def representatives():
    audit = json.loads((REG/'audit.json').read_text())
    dates, hashes = set(),set()
    for row in audit['weekly']['snapshots']:
        path = row['canonical_path']
        digest = row['sha256']
        if (path not in row['paths'] or not all(sha(ROOT/p)==digest for p in row['paths'])
                or row['date'] in dates or digest in hashes):
            raise ValueError('Invalid representative: '+path)
        dates.add(row['date'])
        hashes.add(digest)
        yield dict(snapshot_date=row['date'],representative=path,sha256=digest,
                   schema=row['schema'],same_byte_copies=len(row['paths']),status='deduplicated_source')


def gmis_variants():
    path = ROOT/'data/metadata/mhlw/gmis_all_snapshots_manifest.json'
    for item in json.loads(path.read_text())['results']:
        if item['status']!='downloaded':
            continue
        p = ROOT/item['local_path']
        _, rows = gmis.decode_csv(p.read_bytes())
        i, header = gmis.find_header(rows)
        if header is None:
            raise ValueError(f'Unknown G-MIS header: {p.name}')
        canonical = [v.translate(str.maketrans('()','（）')) for v in header]
        aliases = {'即応病床':'即応病床数','入院中':'入院中患者数'}
        canonical = [aliases.get(v,v) for v in canonical]
        yield dict(date=item['snapshot_date'],path=item['local_path'],header_line=i+1,
                   first_record_width=len(rows[0]),raw_header='|'.join(header),
                   normalized_header='|'.join(canonical))


def normalize_date(value):
    value = str(value).strip()
    match = re.fullmatch(r'(\d{2}|\d{4})/(\d{1,2})/(\d{1,2})',value)
    if match:
        y,m,d = map(int,match.groups())
        return datetime(y+2000 if y<100 else y,m,d).date().isoformat()
    return value


def support_rows(bundle):
    path = ROOT/'data/economy/support_policy/d381j_analysis_eligible.csv'
    with ZipFile(bundle) as outer:
        with ZipFile(BytesIO(outer.read('04Hakusyo_part2_chap1.zip'))) as archive:
            books = {}
            try:
                for row in csv_rows(path):
                    member = row['source_member']
                    if member not in books:
                        books[member] = load_workbook(BytesIO(archive.read(member)),data_only=True)
                    sheet = books[member][row['sheet']]
                    cell = sheet[row['cell']]
                    fraction = row['figure'] in ('28','33')
                    title = str(sheet['A1'].value)
                    label = ('売上減少対象月の割合' if fraction and '売上減少対象月の割合' in title
                             else str(sheet.cell(cell.row,1).value).strip())
                    period = normalize_date(sheet.cell(cell.row,1).value if fraction
                                            else sheet.cell(3,cell.column).value)
                    unit = ('fraction' if fraction and '%' in cell.number_format else
                            '万件' if '万件' in label else '未確認')
                    scope = '原表に明記なし'
                    measure = (title.split('図',1)[-1].strip() if title.startswith('第') else title)
                    yield dict(figure=row['figure'],member=member,sheet=sheet.title,cell=cell.coordinate,
                               value_matches=cell.value==float(row['value']),
                               indicator_matches=label==row['indicator'],
                               period_matches=period==row['period'],
                               unit_matches=unit==row['unit'],source_unit=unit,
                               source_period=period,source_indicator=label,
                               population=measure,geography=scope,
                               disposition='保留：地理範囲・集計対象の定義確認')
            finally:
                for book in books.values():
                    book.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--support-zip',type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    snapshots = list(representatives())
    schemas = list(gmis_variants())
    support = list(support_rows(args.support_zip))
    for name,rows in [('weekly_representatives',snapshots),('gmis_headers',schemas),('support_semantic_audit',support)]:
        write_csv(args.out/(name+'.csv'),rows)
    report = dict(jst=datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(),
                  weekly_representatives=len(snapshots),
                  gmis_raw_header_counts=Counter(r['raw_header'] for r in schemas),
                  gmis_normalized_contracts=len({r['normalized_header'] for r in schemas}),
                  support_archive_sha256=sha(args.support_zip),support_rows=len(support),
                  support_matches={key:sum(r[key] for r in support)
                                   for key in ('value_matches','indicator_matches','period_matches','unit_matches')},
                  support_geography_pending=len(support))
    (args.out/'followup_quality.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
