import csv,collections as C,datetime as D,json
from decimal import Decimal as X
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
a,b,c,e=[read(f'f{i}.csv') for i in range(4)]
n=list(b[0])[2:]; assert len(n)==47
raw={D.date(*map(int,x['Date'].split('/'))):x for x in b};assert len(raw)==len(b)
p={x['region_code'][:2]:x for x in c if x['year']=='2020'};assert len(p)==47
ints={x['region_code'][:2]:(D.date.fromisoformat(x['period_start']),D.date.fromisoformat(x['period_end'])) for x in e if json.loads(x['notes'])['series']=='emergency_2020'}
assert len(ints)==47
dx=[];seen=set();maxdelta=X(0);zero=0; totals=C.Counter(); u=C.Counter(); match=C.Counter()
for x in a:
 r=x['prefecture_code']; t=D.date.fromisoformat(x['date']);key=(r,t); assert key not in seen;seen.add(key)
 name=n[int(r)-1];c0=int(raw[t][name].strip()); p0=p[r]; den=int(p0['population']); s,z=ints[r];q=(int(s<=t<z),int(s<=t<=z))
 calc=X(c0)*100000/den;delta=abs(X(x['new_positive_reports_per_100k'])-calc);maxdelta=max(maxdelta,delta)
 flag={'name':name==x['prefecture'],'reports':int(x['new_positive_reports'])==c0,'denominator':(int(x['population_2020']),x['population_as_of'],x['population_stats_id'])==(den,p0['as_of'],p0['stats_id']),'rate':delta<=X('0.000000000050001'),'policy':q==(int(x['emergency_lower']),int(x['emergency_upper'])),'permission':x['analysis_permission']=='NOT_AUTHORIZED'}
 for f,k in flag.items():
  match[f]+=k
  if not k:dx.append([r,str(t),f])
 if q[0]!=q[1]:u[str(t)]+=1
 assert D.date.fromisoformat(p0['as_of'])>t
 totals['cases']+=c0;zero+=c0==0
print(json.dumps(dict(rows=len(a),unique=len(seen),dates=len({x[1] for x in seen}),period=[str(min(x[1] for x in seen)),str(max(x[1] for x in seen))],match=match,mismatches=len(dx),examples=dx[:8],explicit_zero=zero,policy_boundaries=u,total_reports=totals['cases'],all_days_precede_population_reference=True,max_rate_abs_delta=str(maxdelta)),indent=2))
