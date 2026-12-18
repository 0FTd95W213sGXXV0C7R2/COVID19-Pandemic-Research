import csv, pathlib, collections, datetime as dt, hashlib,json,math
def read(f):
 with open(f,newline='',encoding='utf-8-sig') as x:return list(csv.DictReader(x))
def sha(f):return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
raw={}; years={}; cols=['retail_and_recreation','grocery_and_pharmacy','parks','transit_stations','workplaces','residential']
fields=[c+'_percent_change_from_baseline' for c in cols]; outcols=['retail','grocery','parks','transit','workplaces','residential']
for yr in (2020,2021,2022):
 p=f'official_{yr}.csv'; m=f'mirror_{yr}.csv'; assert pathlib.Path(p).read_bytes()==pathlib.Path(m).read_bytes()
 a=read(p); years[yr]={'rows':len(a),'bytes':pathlib.Path(p).stat().st_size,'sha256':sha(p),'blank':{f:sum(x[f]=='' for x in a) for f in fields}}
 for x in a:
  assert x['country_region_code']=='JP' and not x['sub_region_2']
  reg=x['iso_3166_2_code']; assert reg.startswith('JP-') if x['sub_region_1'] else not reg
  key=reg,x['date'];assert key not in raw;raw[key]=x
match=collections.Counter();counts=collections.Counter();issues=[];seen=set()
for w in read('week.csv'):
 t=dt.date.fromisoformat(w['week_start']); key=(t,w['prefecture_code']); assert key not in seen;seen.add(key);assert t.weekday()==0
 days=[raw[('JP-'+w['prefecture_code'],(t+dt.timedelta(days=i)).isoformat())] for i in range(7)]
 assert w['week_end']==(t+dt.timedelta(days=6)).isoformat()
 for f,g in zip(fields,outcols):
  vals=[int(r[f]) for r in days if r[f]!=''];n=len(vals)
  exp=sum(vals)/7 if n==7 else None;got=w[g+'_week_mean']; ng=int(w[g+'_valid_days'])
  counts[(g,n)]+=1
  match['valid_days']+=ng==n
  ok=(exp is None and got=='') or (exp is not None and got!='' and math.isclose(float(got),exp,abs_tol=1e-12,rel_tol=0))
  match['week_means']+=ok
  if not ok or ng!=n:issues.append([str(t),key[1],g,got,exp,ng,n])
print(json.dumps(dict(years=years,rows=len(seen),match=match,incomplete_coordinates=sum(v for (g,n),v in counts.items() if n<7),issues_count=len(issues),examples=issues[:12],valid_days_hist={f'{k[0]}:{k[1]}':v for k,v in sorted(counts.items())},week_sha256=sha('week.csv')),indent=2))
