import csv,json,zipfile,pathlib,hashlib
from decimal import Decimal
from datetime import datetime,timezone,timedelta
p=pathlib.Path('data/raw/a05/workforce/a05-workforce-raw-46372798146.zip')
base=pathlib.Path('data/metadata/a05')
def walk(x):
    if isinstance(x,dict):
        if all(k in x for k in ('@tab','@area','@time','$')): yield x
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
def key(x): return tuple(x[k] for k in ('@tab','@area','@time'))
index={}; members=[]; errors=[]
with zipfile.ZipFile(p) as z:
    for n in z.namelist():
        if not n.endswith('.json'): continue
        b=z.read(n)
        try: d=json.loads(b)
        except Exception: continue
        if '0004026841' not in n and str(d.get('GET_STATS_DATA',{}).get('STATISTICAL_DATA',{}).get('TABLE_INF',{}).get('@id',''))!='0004026841': continue
        members.append({'name':n,'sha256':hashlib.sha256(b).hexdigest()})
        for x in walk(d): index.setdefault(key(x),[]).append((n,x))
checks=[]
with (base/'nursing_2020_candidate.csv').open() as f:
    for r in csv.DictReader(f):
        x=json.loads(r['raw_cell']); matches=index.get(key(x),[])
        ok=False
        if len(matches)==1:
            n,y=matches[0]
            try: ok=Decimal(r['value'])==Decimal(x['$'])==Decimal(y['$']) and x.get('@unit','')==y.get('@unit','')==r['raw_unit'] and r['source_id']=='0004026841' and x['@time']=='2020000000'
            except Exception: pass
        checks.append({'key':key(x),'matches':len(matches),'ok':ok,'member':matches[0][0] if len(matches)==1 else None})
result={'recorded_jst':datetime.now(timezone(timedelta(hours=9))).isoformat(),'archive':str(p),'archive_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'members':members,'rows':len(checks),'matched':sum(c['ok'] for c in checks),'unique_keys':len({tuple(c['key']) for c in checks}),'checks':checks,'acceptance':'hold'}
(base/'nursing2020_independent_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print({k:v for k,v in result.items() if k!='checks'})
