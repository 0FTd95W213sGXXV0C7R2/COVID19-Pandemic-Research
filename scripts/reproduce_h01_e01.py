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

# Independent sensitivity reconstruction using the same pinned input.
expected_sensitivity=json.loads("[{\"name\":\"lag1\",\"n\":5726,\"weeks\":122,\"regions\":47,\"beta\":[1.8019756371833577,0.6450342903932176,0.0006776050307283237],\"se\":[0.15883937862793182,0.0878017593570956,0.0002850150169665117],\"ci\":[[1.4822484873007082,2.121702787066007],[0.46829848019035725,0.8217701005960779],[0.00010389944313650022,0.001251310618320147]],\"withinR2\":0.16172200733654385,\"residual_lag1_uncentered\":0.546423104582672,\"pairs\":5674,\"vif\":[1.065346741473339,1.0691544565024054,1.003706670473035],\"convergence\":6},{\"name\":\"prior4\",\"n\":5640,\"weeks\":120,\"regions\":47,\"beta\":[1.9209736892380933,0.749234457099232,0.0006708547759644515],\"se\":[0.15190598643177466,0.0746392700852457,0.00034734054385405475],\"ci\":[[1.6152027367735198,2.2267446417026666],[0.5989933689017213,0.8994755452967427],[-0.00002830561539719995,0.0013700151673261029]],\"withinR2\":0.1883774923935192,\"residual_lag1_uncentered\":0.5443164413647043,\"pairs\":5593,\"vif\":[1.0660216388219603,1.070169512847607,1.0040266816723973],\"convergence\":2},{\"name\":\"unadjusted\",\"n\":5781,\"weeks\":124,\"regions\":47,\"beta\":[1.9507109284709643,0.7490375981092376],\"se\":[0.15893409157480942,0.07524615853615911],\"ci\":[[1.6307931312763966,2.270628725665532],[0.5975749065764371,0.9005002896420382]],\"withinR2\":0.17528246867357145,\"residual_lag1_uncentered\":0.5675775796903298,\"pairs\":5726,\"vif\":[1.0647789354595283,1.064778935459528],\"convergence\":7},{\"name\":\"lower_all\",\"n\":5781,\"weeks\":123,\"regions\":47,\"beta\":[1.9349722249339807,0.7156730315276109,0.00085628263384328],\"se\":[0.15653280449680065,0.07375014677885462,0.00027833974039912705],\"ci\":[[1.6198879688935888,2.2500564809743726],[0.5672216560770416,0.8641244069781802],[0.00029601368375283877,0.0014165515839337213]],\"withinR2\":0.1791965731079599,\"residual_lag1_uncentered\":0.5811472097967292,\"pairs\":5734,\"vif\":[1.0647615149259029,1.0685763130936006,1.0037258509530704],\"convergence\":2},{\"name\":\"upper_all\",\"n\":5781,\"weeks\":123,\"regions\":47,\"beta\":[1.9517166839552418,0.7199838513526607,0.0008570187385185124],\"se\":[0.1585221280178959,0.07419007259811271,0.0002776631347637446],\"ci\":[[1.6326281265565312,2.270805241353952],[0.5706469509802101,0.8693207517251114],[0.00029811172520510993,0.0014159257518319148]],\"withinR2\":0.18213790163953547,\"residual_lag1_uncentered\":0.5801968833307095,\"pairs\":5734,\"vif\":[1.0649300895450824,1.068742933218016,1.0037192859564101],\"convergence\":2}]")
def finite(r,k):
    try: return math.isfinite(float(r[k]))
    except (ValueError,TypeError): return False
for spec in expected_sensitivity:
    name=spec["name"]
    bound="upper" if name=="upper_all" else "lower"
    cols=["emergency_days_"+bound,"priority_days_"+bound]
    if name!="unadjusted": cols.append("prior_4week_mean_reports_per_100k" if name=="prior4" else "prior_1week_reports_per_100k")
    sample=[]; values=[]
    for r in rows:
        if name not in ("lower_all","upper_all") and any(r[k+"_lower"]!=r[k+"_upper"] for k in ("emergency_days","priority_days")): continue
        if not all(finite(r,k) for k in cols): continue
        target=r
        if name=="lag1":
            target=lookup.get((r["prefecture_code"],(date.fromisoformat(r["week_start"])+timedelta(days=7)).isoformat()))
            if target is None: continue
        if not finite(target,"residential_week_mean"): continue
        sample.append(r)
        values.append([float(r[k])/(7 if i<2 else 1) for i,k in enumerate(cols)]+[float(target["residential_week_mean"])])
    assert len(sample)==spec["n"], (name,len(sample))
    gg=np.array([r["prefecture_code"] for r in sample]); ww=np.array([r["week_start"] for r in sample]); zz=np.array(values)
    for iteration in range(1000):
        old=zz.copy()
        for group in (gg,ww):
            for label in np.unique(group):
                mask=group==label; zz[mask]-=zz[mask].mean(axis=0)
        if np.max(np.abs(zz-old))<1e-10: break
    else: raise RuntimeError("FE did not converge")
    bb,ss=fit(zz[:,:-1],zz[:,-1],gg,len(cols)+len(np.unique(gg))+len(np.unique(ww))-1)
    np.testing.assert_allclose(bb,spec["beta"],rtol=1e-7,atol=1e-10)
    np.testing.assert_allclose(ss,spec["se"],rtol=1e-7,atol=1e-10)
    print(json.dumps(dict(sensitivity=name,n=len(sample),beta=bb.tolist(),se=ss.tolist(),status="PASS")))
