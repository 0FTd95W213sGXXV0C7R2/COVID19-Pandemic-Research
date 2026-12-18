import csv,re,json
from decimal import Decimal as D,ROUND_HALF_UP
def read(i):
    with open(f'd{i}.csv') as f: return list(csv.DictReader(f))
def tx(i):
    with open(f't{i}') as f: return f.read()
def nums(l):return [int(x.replace(',','')) for x in re.findall(r'[0-9][0-9,]*',l)]
a0={2014+i:nums(l)[-6:] for i,l in enumerate(l for l in tx(0).splitlines() if re.search('年度） +[0-9,]+ ',l))}
aa={int(l.split('（')[0]):nums(l)[-8:] for l in tx(1).splitlines() if re.match(r'\s+20[12][0-9]（',l)}
cols=list(read(0)[0])[2:8]
rows=read(0)
assert len(a0)==10 and len(aa)==6 and len(rows)==16
for r in rows:
 assert r['analysis_permission']=='NOT_AUTHORIZED'
 y=int(r['fiscal_year']); vals=[int(r[k]) if r[k] else None for k in cols]
 if r['region']=='Japan': assert vals==a0[y],(y,vals,a0[y])
 else: assert vals==aa[y][:4]+[None,None] and aa[y][4:]==a0[y][:4]
l=tx(0).split('⑵ 信用保証協会利用度')[1].split('※')[0].splitlines()
n=nums(next(x for x in l if '中小企業者数' in x))
users=nums(next(x for x in l if '保証利用企業者数' in x))
rate=list(map(D,re.findall(r'[0-9]+\.[0-9]+',next(x for x in l if '利用度' in x))))
for r,N,U,P in zip(read(5),n,users,rate,strict=True):
 assert (int(r['sme_count']),int(r['guarantee_user_enterprises']),D(r['utilization_pct']))==(N,U,P)
 assert (D(100)*U/N).quantize(D('.1'),rounding=ROUND_HALF_UP)==P
assert re.search(r'約\s*137\s*万件・約\s*23\s*兆円',tx(2))
assert [int(r['value']) for r in read(4)]==[1370000,23000000000000]
# Official SME Agency displayed Table 1 (FY2018–FY2025), textual page verification.
A=[156880,160639,612802,160818,155101,195842,197022,216034]
B=[633614,671583,1946609,547134,559546,619776,574573,584576]
C=[25,24,31,29,28,32,34,37]
for y,(r,a,b,c) in enumerate(zip(read(6),A,B,C,strict=True),2018):
 assert [int(r[k]) for k in list(r)[:4]]==[y,a,b,c]
 assert abs(D(r['recalculated_pct'])-D(100)*a/b)<D('1e-12')
 assert (D(100)*a/b).quantize(D(1),rounding=ROUND_HALF_UP)==c
 if y in a0:
  assert int(r['previous_source_approvals_count'])==a0[y][0]
  assert int(r['difference_from_previous'])==b-a0[y][0]
 else: assert not r['previous_source_approvals_count'] and not r['difference_from_previous']
print(json.dumps(dict(main=84,utilization=15,private=2,management_guarantee=24,other_source_republication=24,tokyo_null=12,annual=a0,tokyo=aa,without_guarantor=[A,B,C],utilization_series=list(zip(n,users,map(float,rate)))),ensure_ascii=False))
