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
