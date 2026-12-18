# Run beside source.zip, saved.zip, agg.gz, weekly.csv, panel.csv pinned in audit.
import csv, gzip, zipfile, json, datetime, collections, math
from pathlib import Path
assert Path('source.zip').read_bytes()==Path('saved.zip').read_bytes()
n=0; keys={}; rawkeys=set(); groups=collections.Counter()
with zipfile.ZipFile('source.zip') as z, z.open(z.namelist()[0]) as f:
 for l in f:
  x=json.loads(l); n+=1
  k=(x['date'],x['prefecture'],x['age'],x['status'],x['deceased'])
  rk=(k,x['gender'],x['medical_worker']);assert rk not in rawkeys;rawkeys.add(rk)
  groups[str(x['medical_worker']),str(x['deceased'])]+=1
  if x['medical_worker'] is False: keys[k]=keys.get(k,0)+x['count']
w={}; mismatch=[]; nk=0
with gzip.open('agg.gz','rt') as f:
 for x in csv.DictReader(f):
  d,p,a,j,b,c=(x[k] for k in ('date','prefecture','age','dose','deceased','count'))
  k=(d,p,a,int(j),b=='True'); v=int(c); nk+=1
  if keys.pop(k,None)!=v:mismatch.append(k)
  day=datetime.date.fromisoformat(d); mon=(day-datetime.timedelta(days=day.weekday())).isoformat()
  a=w.setdefault((mon,p,j),[0,0,set()]);a[0]+=v;a[1]+=1;a[2].add(d)
weeks=0; wd=[]
with open('weekly.csv') as f:
 for x in csv.DictReader(f):
  k=tuple(x[j] for j in ('week_start','prefecture','dose')); a=w[k]
  y=tuple(int(x[j]) for j in ('observed_record_count','source_rows','observed_days'))
  if y!=(a[0],a[1],len(a[2])):wd.append(k)
  weeks+=1
pn=0;diff=[];cum={}; status=collections.Counter();pk=set(); sum_by_dose=collections.Counter()
with open('panel.csv') as f:
 for x in csv.DictReader(f):
  d,p,j=(x[k] for k in ('week_start','prefecture_code','dose'));k=(d,p,j);assert k not in pk;pk.add(k);pn+=1
  a=w.get(k); prev=cum.get((p,j)); s=x['vrs_status'];status[s]+=1
  if a is not None:
   assert x['weekly_observed_count'] and x['observed_days']
   cum[p,j]=(prev or 0)+a[0];sum_by_dose[j]+=a[0]
  now=cum.get((p,j))
  ex={'weekly_observed_count':a[0] if a else None,'observed_days':len(a[2]) if a else None,'cumulative_observed_count':now,'prior_week_cumulative_observed_count':prev}
  for key,num in ex.items():
   if x[key]!=('' if num is None else str(num)):diff.append((k,key,x[key],num))
  pop=int(x['population'])
  for key,num in [('cumulative_observed_per_100k',now),('prior_cumulative_observed_per_100k',prev)]:
   if num is None: ok=x[key]==''
   else: ok=bool(x[key]) and math.isclose(float(x[key]),num/pop*1e5,abs_tol=0.000051,rel_tol=1e-9)
   if not ok:diff.append((k,key,x[key],num))
print(json.dumps(dict(raw_rows=n,raw_flags={':'.join(k):v for k,v in groups.items()},daily_rows=nk,daily_mismatches=mismatch[:10],daily_mismatch_count=len(mismatch),daily_missing=len(keys),weekly_rows=weeks,weekly_expected=len(w),weekly_mismatches=len(wd),panel_rows=pn,panel_mismatches=len(diff),panel_examples=diff[:12],panel_status=status,all_counts=sum(a[0] for a in w.values()),sum_by_dose=sum_by_dose)))
