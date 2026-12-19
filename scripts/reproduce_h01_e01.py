"""Reconstruct H01 E01 descriptive and primary regression estimates; not source QA."""
import csv, hashlib, json, math, statistics as st
from pathlib import Path
from datetime import datetime, timezone, timedelta
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv"
raw=SOURCE.read_bytes()
sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
assert sha=="4f34a76126d33fa64cb9dce28f7b64b469dde5b1", sha
rows=list(csv.DictReader(raw.decode("utf-8").splitlines()))
keys=["emergency_days_lower","priority_days_lower","residential_week_mean","prior_1week_reports_per_100k"]
def valid(r):
    try:
        return all(math.isfinite(float(r[k])) for k in keys) and all(r[k+"_lower"]==r[k+"_upper"] for k in ("emergency_days","priority_days"))
    except (ValueError,TypeError):
        return False
a=[r for r in rows if valid(r)]
assert len(rows)==5828 and len(a)==5773
x=[[float(r[k])/(7 if i<2 else 1) for r in a] for i,k in enumerate(keys)]
def rank(v):
    out=[0.0]*len(v)
    idx=sorted(range(len(v)),key=v.__getitem__)
    i=0
    while i<len(idx):
        j=i+1
        while j<len(idx) and v[idx[j]]==v[idx[i]]: j+=1
        for k in idx[i:j]: out[k]=(i+1+j)/2
        i=j
    return out
def partial(u,v,z):
    a,b,c=st.correlation(u,v),st.correlation(u,z),st.correlation(v,z)
    return (a-b*c)/math.sqrt((1-b*b)*(1-c*c))
expected=[[.28122693139366156,.2734084426196113,.29877084082529665],[.19495259172663726,.2618200785909636,.18554712868596596]]
results=[]
for i in range(2):
    vals=[st.correlation(x[i],x[2]),st.correlation(rank(x[i]),rank(x[2])),partial(x[i],x[2],x[3])]
    assert all(math.isclose(v,e,rel_tol=1e-9,abs_tol=1e-10) for v,e in zip(vals,expected[i])),vals
    results.append(dict(zip(("pearson","spearman","partial"),vals)))
desc=[dict(term=k,n=len(v),mean=st.mean(v),sd=st.stdev(v),min=min(v),max=max(v)) for k,v in zip(keys,x)]
print(json.dumps(dict(recorded_jst=datetime.now(timezone(timedelta(hours=9))).isoformat(),source_blob=sha,n=len(a),descriptive=desc,associations=results,status="conditional_reproduction_not_source_approval"),indent=2))

# Exact-key lag reproduction and independent NumPy regression.
import numpy as np
from datetime import date
lookup={(r["prefecture_code"],r["week_start"]):r for r in rows}
assert len(lookup)==len(rows)
lag=[]
for r in a:
    k=(r["prefecture_code"],(date.fromisoformat(r["week_start"])+timedelta(days=7)).isoformat())
    if k in lookup:
        v=float(lookup[k]["residential_week_mean"])
        assert math.isclose(v,float(r["next_1week_residential_week_mean"]),abs_tol=1e-9)
        lag.append((float(r[keys[0]])/7,float(r[keys[1]])/7,v))
assert len(lag)==5726
lag_r=[st.correlation([r[i] for r in lag],[r[2] for r in lag]) for i in range(2)]
np.testing.assert_allclose(lag_r,[.24565833530182854,.17540789563736514],rtol=1e-9)
def fit(X,y,groups,k):
    beta=np.linalg.lstsq(X,y,rcond=None)[0]
    e=y-X@beta
    bread=np.linalg.inv(X.T@X)
    scores=np.array([X[groups==g].T@e[groups==g] for g in np.unique(groups)])
    G=len(scores); N=len(y)
    cov=bread@(scores.T@scores)@bread*(G/(G-1))*((N-1)/(N-k))
    return beta,np.sqrt(np.diag(cov))
g=np.array([r["prefecture_code"] for r in a])
w=np.array([r["week_start"] for r in a])
X=np.column_stack([np.ones(len(a)),x[0],x[1],np.array(x[3])/100])
y=np.array(x[2])
beta,se=fit(X,y,g,4)
np.testing.assert_allclose(beta,[4.827194568043176,4.023098780087311,2.135834430092274,.212725831990474],rtol=1e-8)
np.testing.assert_allclose(se,[.12954260122277875,.5240134434977562,.15169114069252576,.00992726996283625],rtol=1e-8)
Z=np.column_stack([x[0],x[1],x[3],y])
for iteration in range(1000):
    old=Z.copy()
    for group in (g,w):
        for label in np.unique(group):
            mask=group==label
            Z[mask]-=Z[mask].mean(axis=0)
    if np.max(np.abs(Z-old))<1e-10: break
else: raise RuntimeError("FE did not converge")
fb,fs=fit(Z[:,:3],Z[:,3],g,3+len(np.unique(g))+len(np.unique(w))-1)
np.testing.assert_allclose(fb,[1.9484492613875326,.7262027940063298,.0008679669620325796],rtol=1e-8)
np.testing.assert_allclose(fs,[.16136463801942558,.075047871618281,.0002741145762035713],rtol=1e-7)
print(json.dumps(dict(lag_n=len(lag),lag_r=lag_r,M07_beta=beta.tolist(),M07_se=se.tolist(),M09_beta=fb.tolist(),M09_se=fs.tolist()),indent=2))
