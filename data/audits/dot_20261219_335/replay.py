# Run with pinned input files in cwd named as listed in the audit JSON.
import csv, datetime as dt, collections as co, hashlib, json
from decimal import Decimal as D
def read(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
a,b,c,d=[read(f'f{i}.csv') for i in range(4)]
def key(x):return (x['week_start'],x['prefecture_code'])
def idx(t,k):
 m={k(x):x for x in t};assert len(m)==len(t);return m
A,B,C,F=idx(a,key),idx(b,key),idx(c,lambda x:x['week_start']),idx(d,key)
assert A.keys()==B.keys()
p=idx(read('priority_population_denominator_20261216.csv'),lambda x:(x['year'],x['region_code'][:2]))
raw=read('newly_confirmed_cases_daily.csv')
R=idx(raw,lambda x:dt.date(*map(int,x['Date'].split('/'))))
names='Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa'.split()
days=lambda n:dt.timedelta(days=n)
errors=co.defaultdict(list); ok=co.Counter(); valid=co.Counter(); epochs=co.Counter(); lag_sources=co.Counter(); sums=co.Counter()
def check(s,cond,k):
 if cond:ok[s]+=1
 else:errors[s].append(k)
def eq(x,y,tol=D('0.0000000051')):
 return (not x) if y is None else (bool(x) and abs(D(x)-y)<=tol)
for (w,reg),x in A.items():
 k=(w,reg); t=dt.date.fromisoformat(w); y=B[k]
 assert t.weekday()==0
 check('stage227_columns_preserved',all(y[z]==v for z,v in x.items()),k)
 q=p[(w[:4],reg)]; check('population_proxy',all(x[z]==q[f] for z,f in [('population','population'),('population_as_of','as_of'),('population_stats_id','stats_id')]),k)
 col=names[int(reg)-1]; case=sum(int(R[t+days(i)][col].strip()) for i in range(7))
 check('archived_mhlw_cases',int(x['new_positive_reports_week_sum'])==case,k)
 check('rate_per_100k',eq(x['weekly_positive_reports_per_100k'],D(case)*100000/D(q['population'])),k)
 ep='pre_20220926' if w<'2022-09-26' else 'transition_week_20220926' if w=='2022-09-26' else 'post_20220926';epochs[ep]+=1;sums[ep]+=case
 check('reporting_epoch',x['positive_reporting_epoch']==ep,k)
 check('mobility_pass_through',all(x[z]==F[k][z] for z in x if z.endswith('_week_mean') or z=='mobility_completeness'),k)
 check('calendar_pass_through',all(y[z]==C[w][z] for z in ('season_sin','season_cos')),k)
 check('not_authorized',y['analysis_permission']=='NOT_AUTHORIZED',k)
 prior=[]
 for i in range(1,5):
  src=A.get(((t-days(7*i)).isoformat(),reg)); v=D(src['weekly_positive_reports_per_100k']) if src and src['positive_reporting_epoch']==ep and ep!='transition_week_20220926' else None
  prior.append(v); check('lag'+str(i),eq(y[f'prior_{i}week_reports_per_100k'],v),k)
  valid[str(i)]+=bool(y[f'prior_{i}week_reports_per_100k'])
  if v is not None and src['population_as_of']!=x['population_as_of']:lag_sources[str(i)]+=1
 v=sum(prior)/4 if None not in prior else None
 check('lag4_mean',eq(y['prior_4week_mean_reports_per_100k'],v),k); valid['mean']+=bool(y['prior_4week_mean_reports_per_100k'])
print(json.dumps(dict(n=len(A),weeks=len({k[0] for k in A}),range=[min(A)[0],max(A)[0]],matches=ok,miscounts={k:len(v) for k,v in errors.items()},examples={k:v[:10] for k,v in errors.items()},epochs=epochs,case_sums=sums,valid=valid,lag_year_change=lag_sources),indent=2))
