import csv,json,pathlib,zipfile,re,unicodedata
from decimal import Decimal
from datetime import datetime,timezone,timedelta
b=pathlib.Path('data/metadata/a05')
def read(p):
    return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
cache={}
def cell(path,row,col):
    if path not in cache:
        with open(path,encoding='cp932',newline='') as f: cache[path]=list(csv.reader(f))
    return Decimal(unicodedata.normalize('NFKC',cache[path][int(row)-1][int(col)-1]).replace(',','').strip())
checks=[]
def check(k,fn):
    try: checks.append({'key':k,'ok':bool(fn())})
    except Exception as e: checks.append({'key':k,'ok':False,'error':type(e).__name__})
for r in read(b/'physician_workplace_integrated_candidate.csv'):
    for v,c in [('physician_total','total_col'),('medical_facility','facility_col'),('hospital','hospital_col'),('clinic','clinic_col')]:
        check([r['year'],r['prefecture_code'],v],lambda:Decimal(r[v])==cell(r['source_path'],r['source_row'],r[c]))
audit=json.loads((b/'nursing2020_independent_audit.json').read_text())
keys={tuple(c['key']) for c in audit['checks'] if c['ok'] and c['matches']==1}
for r in read(b/'nursing_integrated_candidate.csv'):
    def test():
        if r['year']!='2020': return Decimal(r['value'])==cell(r['source_path'],r['source_row_or_cell'],r['source_column'])
        x=json.loads(r['source_row_or_cell'])
        return tuple(x[k] for k in ('@tab','@area','@time')) in keys and Decimal(r['value'])==Decimal(x['$']) and r['region_code']==x['@area'][:2]
    check([r['year'],r['region_code'],r['profession'],r['measure']],test)
p=pathlib.Path('data/raw/a05/workforce/a05-workforce-raw-46372798146.zip')
flags=[]
with zipfile.ZipFile(p) as z:
    for n in z.namelist():
        if re.search(rb'(?i)(appid|api[_-]?key|authorization|access[_-]?token)\s*["\x27]?\s*[:=]\s*["\x27]?[A-Za-z0-9_-]{12,}',z.read(n)): flags.append(n)
result={'recorded_jst':datetime.now(timezone(timedelta(hours=9))).isoformat(),'rows':len(checks),'matched':sum(c['ok'] for c in checks),'unique_keys':len({tuple(c['key']) for c in checks}),'checks':checks,'credential_pattern_flagged_members':flags,'credential_scan_limit':'pattern scan only; not proof of absence','acceptance':'hold'}
(b/'workforce_reproducibility_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print({k:v for k,v in result.items() if k!='checks'})
