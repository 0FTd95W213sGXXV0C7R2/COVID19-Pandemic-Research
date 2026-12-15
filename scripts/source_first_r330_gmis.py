import csv,json,hashlib,io,os
from pathlib import Path
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo
from audit_r327_gmis_direct import reader,header,col,METRICS,digest,git_blob_sha,MANIFEST,ROOT
out=ROOT/'data/metadata/mhlw/gmis_bed_candidate_cells_r330.csv'
audit=ROOT/'data/audits/R330_SOURCE_FIRST_GMIS.json'
fixture=json.loads((ROOT/'data/audits/DOT_GMIS_MISSING_FACILITY_CODE_ACCEPTANCE_20261212.json').read_text())
items=[x for x in json.loads(MANIFEST.read_text())['results'] if x['status']=='downloaded']
assert len(items)==len({x['snapshot_date'] for x in items})==43
fields=['snapshot','prefecture','facility_code','report_status','observation_date','indicator','raw_value','source_path','source_row','status','facility_name','source_sha256','source_column','value','unit']
expected={}; counts=Counter(); blank=[]; sources=[]
for item in items:
 p=ROOT/item['local_path']; sha=digest(p); assert sha==item['sha256']
 rows,enc=reader(p); hi,h=header(rows)
 pi,ci,si,di=[col(h,x) for x in ('都道府県','医療機関コード','報告状況','実績日')]
 ni=next(i for i,x in enumerate(h) if '医療機関名' in x or '施設名' in x)
 metrics=[(m,col(h,s)) for m,s in METRICS]
 n=0
 for idx,r in enumerate(rows[hi+1:],hi+2):
  if not r or not r[0].strip().isdigit(): continue
  assert len(r)>max(pi,ci,si,di,ni,*[i for m,i in metrics])
  n+=1; counts[r[si].strip()]+=1
  for m,i in metrics:
   key=(item['local_path'],idx,m); assert key not in expected
   v=r[i]; expected[key]=dict(zip(fields,[item['snapshot_date'],r[pi],r[ci],r[si],r[di],m,v,item['local_path'],idx,'candidate_not_adopted',r[ni],sha,h[i],int(v.strip()) if v.strip().isdigit() and r[si].strip()=='報告済み' else '', '人' if m=='inpatient' else '床']))
   if not r[ci].strip(): blank.append(key)
 assert n==item['data_record_count'],(item['snapshot_date'],n,item['data_record_count'])
 sources.append({'path':item['local_path'],'sha256':sha,'rows':n})
assert len(expected)==348642 and len(blank)==150
for r in fixture['rows']:
 for m,_ in METRICS:
  e=expected[(r['source_path'],r['source_row'],m)]
  assert e['raw_value'].strip()==r[m] and e['facility_name'].strip()==r['facility_name'] and e['report_status'].strip()==r['report_status']
# Independent original traversal: DictReader with header located by manifest, no facility-code filter.
independent={}
for item in items:
 p=ROOT/item['local_path']; rows,enc=reader(p); hi,h=header(rows)
 with p.open(encoding=enc,newline='') as f:
  rr=csv.reader(f)
  for _ in range(hi): next(rr)
  dr=csv.DictReader(f)
  for idx,r in enumerate(dr,hi+2):
   first=next(iter(r.values()))
   if not first or not first.strip().isdigit(): continue
   for m,opts in METRICS:
    opts=(opts,) if isinstance(opts,str) else opts
    name=next(k for k in r if k and k.strip() in opts)
    independent[(item['local_path'],idx,m)]=r[name]
assert independent=={k:v['raw_value'] for k,v in expected.items()}
tmp=out.with_suffix('.tmp')
with tmp.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(expected.values())
with tmp.open(encoding='utf-8',newline='') as f:
 actual={}
 for r in csv.DictReader(f):
  k=(r['source_path'],int(r['source_row']),r['indicator']);assert k not in actual
  actual[k]=r['raw_value']
assert actual==independent
os.replace(tmp,out)
audit.write_text(json.dumps({'recorded_at_jst':datetime.now(ZoneInfo('Asia/Tokyo')).isoformat(),'status':'PASS_TECHNICAL_ONLY','rows':sum(counts.values()),'report_status':dict(counts),'cells':len(actual),'blank_code_cells':len(blank),'fixture_matches':150,'missing':0,'extra':0,'candidate_sha256':digest(out),'candidate_path':str(out.relative_to(ROOT)),'sources':sources,'item_qa':'HOLD','analysis':'STOPPED'},ensure_ascii=False,indent=2))
print(audit.read_text()[:1000])
