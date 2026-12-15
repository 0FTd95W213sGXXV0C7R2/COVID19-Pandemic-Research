import csv,json,hashlib,zipfile
from collections import defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import audit_a05_13_weekly_bed_source_qa as qa
root=qa.ROOT
base=root/'data/analysis_ready'
stamp=datetime.now(ZoneInfo('Asia/Tokyo')).isoformat()
manifest=json.loads(qa.MANIFEST.read_text())['results']
meta={s['snapshot_date']:s for s in json.loads(qa.CROSSWALK.read_text())['snapshots']}
policy=list(csv.DictReader((base/'P_GROUP_PREFECTURE_MONTH_LEDGER_CANDIDATE_20261215.csv').open()))
assert len(policy)==1692
print(list(policy[0]))
keys={(r['region_code'],r['month']):r for r in policy}
assert len(keys)==1692
cells=[]; groups=defaultdict(list); dates=set()
for s in manifest:
 d=s['snapshot_date']
 if not '2020-01-01'<=d<='2022-12-31': continue
 dates.add(d)
 m=meta[d]; schema=m['schema_id']; p=root/s['local_path']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==s['sha256']==m['actual_sha256']
 first=int(m['first_prefecture_row']); pc=3 if d<'2021-12-22' else 1
 with zipfile.ZipFile(p) as z:
  strings=qa.shared_strings(z); xml=z.read('xl/worksheets/sheet1.xml')
  vals=qa.from_et(xml,strings)
  needed={qa.letter(c)+str(r) for c in [pc,*qa.SPECS[schema]] for r in range(first,first+47)}
  other=qa.from_dom(xml,strings,needed)
 for i,name in enumerate(qa.PREFECTURES):
  row=first+i; code=f'{i+1:02d}000'
  assert qa.normalize_pref(vals[qa.letter(pc)+str(row)])==name
  assert (code,d[:7]) in keys
  for col,metric in qa.SPECS[schema].items():
   cell=qa.letter(col)+str(row); v=vals[cell]; assert v==other[cell]
   cat=qa.classify(v); num=qa.numeric(v) if cat=='numeric' else None
   cells.append([code,d,schema,metric,cell,str(v),cat,'' if num is None else str(num),s['local_path'],s['sha256'],stamp])
   groups[code,d[:7],schema,metric].append(num)
assert len(dates)==106
def save(name,header,rows):
 p=base/name
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
 with p.open(encoding='utf-8',newline='') as f: assert len(list(csv.reader(f)))==len(rows)+1
 return hashlib.sha256(p.read_bytes()).hexdigest()
h=save('P_A05_13_BED_SOURCE_CELLS_20261215.csv',['region_code','date','schema','metric','cell','literal','category','value','source','sha256','recorded_jst'],cells)
out=[]
for (code,month,schema,metric),vs in sorted(groups.items()):
 nums=[v for v in vs if v is not None]
 r=keys[code,month]
 out.append([*r.values(),schema,metric,len(vs),len(nums),len(vs)-len(nums),str(sum(nums)/len(nums)) if nums else '',str(max(nums)) if nums else '',stamp])
h2=save('P_A05_13_BED_MONTH_VALUES_CANDIDATE_20261215.csv',list(policy[0])+['bed_schema','bed_metric','snapshots','numeric_count','nonnumeric_count','snapshot_mean','snapshot_max','bed_recorded_jst'],out)
report=dict(recorded_jst=stamp,dates=len(dates),cells=len(cells),numeric=sum(c[6]=='numeric' for c in cells),monthly_rows=len(out),region_months=len({(k[0],k[1]) for k in groups}),sha256=[h,h2],status='HOLD',limitations='Snapshot means not daily means; schema strata kept separate; no nonnumeric imputation; no analysis authorization.')
(base/'P_A05_13_BED_VALUE_JOIN_AUDIT_20261215.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
