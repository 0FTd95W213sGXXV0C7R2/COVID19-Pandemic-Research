import csv,json,datetime as dt,collections as co
def read(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
def day(x):return dt.date.fromisoformat(x)
tick=dt.timedelta(days=1)
C,E,P,D,V=[read(p) for p in ('f0.csv','f1.csv','f2.csv','f3.csv','v7.csv')]
v={x['interval_id']:x for x in V};assert len(v)==177
names={};sets=co.defaultdict(set); match=0
for x in E+P:
 n=json.loads(x['notes']);o=v[n['interval_id']]
 reg=x['region_code'][:2];names[reg]=o['prefecture']
 assert x['region_code']==reg+'000'
 assert (x['period_start'],x['period_end'],n['prefecture'],n['end_semantics'],n['date_of_first_non_designation'])==tuple(o[k] for k in ('start_date','end_date','prefecture','end_semantics','date_of_first_non_designation'))
 match+=1
 kind='emergency' if o['series'].startswith('emergency') else 'priority'
 st,en=day(o['start_date']),day(o['end_date'])
 assert st<=en
 if o['date_of_first_non_designation']:
  stop=day(o['date_of_first_non_designation']);assert stop==en+tick
  ends=(stop-tick,stop-tick)
 else:
  assert o['end_semantics']=='release_decision_boundary';ends=(en-tick,en)
 for role,hi in zip(('lower','upper'),ends):
  for i in range((hi-st).days+1):
   k=(reg,kind,role);z=st+i*tick
   assert z not in sets[k]
   sets[k].add(z)
seen=set();dif=[];alt=[];dc={(x['prefecture'],x['date']):x for x in D}; count=co.Counter(); pu=co.Counter()
windows=[(day(a),day(b)) for a,b in [('2020-05-26','2021-01-07'),('2021-03-22','2021-04-04'),('2021-10-01','2022-01-08'),('2022-03-22','2022-10-09')]]
nd=0;nd_inner=0;nd_cross=0;nd_dates=set()
for x in C:
 w=day(x['week_start']);reg=x['prefecture_code'];assert (w,reg) not in seen and w.weekday()==0;seen.add((w,reg))
 days=[w+i*tick for i in range(7)]
 base={d:dc[(names[reg],d.isoformat())] for d in days}
 for kind in ('emergency','priority'):
  l,u=[sum(d in sets[(reg,kind,role)] for d in days) for role in ('lower','upper')]
  for role,n in [('lower',l),('upper',u)]:
   val=int(x[f'{kind}_days_{role}'])
   if val!=n:dif.append((w.isoformat(),reg,kind,role,val,n))
   old=sum(z['designation_'+('exclude_boundaries' if role=='lower' else 'include_boundaries')]==kind for z in base.values())
   if old!=val:alt.append((w.isoformat(),reg,kind,role,val,old))
  assert 0<=l<=u<=7
  count[kind+'_uncertain']+=l!=u;count[kind+'_positive_upper']+=u>0
 n0=sum(any(a<=d<=b for a,b in windows) for d in days)
 for d in days:
  if any(a<=d<=b for a,b in windows):assert all(d not in sets[(reg,kind,'upper')] for kind in ('emergency','priority'));nd_dates.add(d)
 nd+=n0;nd_inner+=n0==7;nd_cross+=0<n0<7
print(json.dumps(dict(intervals=match,weeks=len(seen),counts=count,nd_days=len(nd_dates),nd_pref_days=nd,nd_full_pref_weeks=nd_inner,nd_cross_pref_weeks=nd_cross,diff=dif,alt_n=len(alt),alt_examples=alt[:20],alt_types=dict(co.Counter(str((x[2],x[3],x[4]-x[5])) for x in alt))),indent=2))
