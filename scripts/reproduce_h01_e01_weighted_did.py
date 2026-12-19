"""Python 3.11+, standard library only. No random draws or graphics."""
import csv, math, statistics as st, hashlib, json, pathlib
P=pathlib.Path("data/analysis_ready/H01_POLICY_MOBILITY_CASES_TESTING_PREF_WEEK_PRE20220926_CANDIDATE_20261219.csv")
raw=P.read_bytes()
assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="4f34a76126d33fa64cb9dce28f7b64b469dde5b1"
T=["10","17","43"]
C=["02","03","05","06","07","08","09","15","16","18","19","20","22","25","29","30","31","32","35","36","37","39","41","42","44","45","46"]
weeks=["2021-03-15","2021-03-22","2021-03-29","2021-04-05","2021-04-12","2021-04-19","2021-04-26","2021-05-03","2021-05-10","2021-05-17","2021-05-24","2021-05-31"]
rows={}
for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
    k=(r["prefecture_code"].zfill(2),r["week_start"])
    assert k not in rows
    rows[k]=r
def val(c,i,k):
    v=float(rows[c,weeks[i]][k])
    assert math.isfinite(v)
    return v
def y(c,i): return val(c,i,"residential_week_mean")
def features(c):
    a=[y(c,i) for i in range(8)]
    z=[math.log1p(val(c,i,"weekly_positive_reports_per_100k")) for i in range(4,8)]
    return [st.mean(a),z[-1],st.mean(z),math.log(val(c,7,"population")),sum((i-3.5)*v for i,v in enumerate(a))/42]
def fit(t,c):
    a=list(map(features,t)); b=list(map(features,c))
    target=list(map(st.mean,zip(*a)))
    scale=[math.sqrt((st.variance(x)+st.variance(z))/2) for x,z in zip(zip(*map(features,T)),zip(*map(features,C)))]
    x=[[(v-m)/s for v,m,s in zip(row,target,scale)] for row in b]
    n=len(c); w=[1/n]*n
    q=[[sum(v*z for v,z in zip(x[i],x[j]))+(.1 if i==j else 0) for j in range(n)] for i in range(n)]
    g=[sum(v*z for v,z in zip(row,w)) for row in q]
    for it in range(1000000):
        i=max((i for i in range(n) if w[i]>0),key=lambda i:g[i]); j=min(range(n),key=lambda j:g[j])
        gap=g[i]-g[j]
        if gap<1e-10: break
        d=min(w[i],gap/(q[i][i]+q[j][j]-2*q[i][j]))
        w[i]-=d; w[j]+=d
        g=[sum(v*z for v,z in zip(row,w)) for row in q]
    else: raise RuntimeError("nonconvergence")
    gaps=[st.mean(y(k,i) for k in t)-sum(v*y(k,i) for k,v in zip(c,w)) for i in range(12)]
    pre=st.mean(gaps[:8]); did=st.mean(gaps[8:])-pre
    return dict(did=did,weights=dict(zip(c,w)),gap=gap,ess=1/sum(v*v for v in w),maxSMD=max(abs(sum(wi*xi for wi,xi in zip(w,col))) for col in zip(*x)),profile=[v-pre for v in gaps],placebo=st.mean(gaps[4:8])-st.mean(gaps[:4]),slope=sum((i-3.5)*v for i,v in enumerate(gaps[:8]))/42)
expected=[{"excluded":None,"did":0.45956122055838133},{"excluded":"02","did":0.459561220569519},{"excluded":"03","did":0.4595612205702635},{"excluded":"05","did":0.45956122078905426},{"excluded":"06","did":0.45956122088408624},{"excluded":"07","did":0.2566537166088876},{"excluded":"08","did":0.47354953452718906},{"excluded":"09","did":0.45956122083165085},{"excluded":"15","did":0.4595612207094195},{"excluded":"16","did":0.45956122061932425},{"excluded":"18","did":0.4595612205081756},{"excluded":"19","did":0.45956122050990533},{"excluded":"20","did":0.4595612208546642},{"excluded":"22","did":0.5191695782936963},{"excluded":"25","did":0.45467964223559587},{"excluded":"29","did":0.75771575509307},{"excluded":"30","did":0.4595612205507462},{"excluded":"31","did":0.45956122080102735},{"excluded":"32","did":0.45956122059062665},{"excluded":"35","did":0.4595612207076428},{"excluded":"36","did":0.45956122052291337},{"excluded":"37","did":0.4595612205264473},{"excluded":"39","did":0.4595612208006512},{"excluded":"41","did":0.457417709628669},{"excluded":"42","did":0.48692724717492686},{"excluded":"44","did":0.5276096306829439},{"excluded":"45","did":0.45956122062814986},{"excluded":"46","did":0.7906644928321991},{"excluded":"10","did":0.7862027123259395},{"excluded":"17","did":0.45844416258743326},{"excluded":"43","did":0.2846513889428719}]
out=[]
for item in expected:
    ex=item["excluded"]
    r=fit([k for k in T if k!=ex],[k for k in C if k!=ex])
    assert abs(r["did"]-item["did"])<1e-6,(ex,r["did"],item)
    out.append(dict(excluded=ex,**r))
base=out[0]
assert max(abs(a-b) for a,b in zip(base["profile"],[0.3730775527797581,0.019001034225476332,-0.24958375767080704,-0.1252556906601538,-0.2533595569728468,-0.09945564754578101,0.021890102095469655,0.3136859637488845,0.24569825481088242,0.40056314767512086,0.7120963830185942,0.47988709672893287]))<1e-6
assert abs(base["placebo"]-(-0.008619569337136812))<1e-6
assert abs(base["slope"]-(-0.000940658569092423))<1e-6
base["trend_sensitivity"]=[dict(trend=b,lower=base["did"]-6*b,upper=base["did"]+6*b) for b in (0,.025,.05,.075,.1,.15)]
pathlib.Path("e01_reproduction.json").write_text(json.dumps(out,indent=2))
with open("e01_event_profile.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["week_start","event_week","relative_pre_mean_percentage_points"])
    w.writerows((week,i-8,v) for i,(week,v) in enumerate(zip(weeks,base["profile"])))
holdweeks=["2021-01-18","2021-01-25","2021-02-01","2021-02-08","2021-02-15","2021-02-22","2021-03-01","2021-03-08"]
hold=[]
for week in holdweeks:
    def yy(c): return float(rows[c,week]["residential_week_mean"])
    hold.append(st.mean(map(yy,T))-sum(w*yy(c) for c,w in base["weights"].items()))
assert abs((st.mean(hold[4:])-st.mean(hold[:4]))-(-0.2424183770902758))<1e-6
assert abs(sum((i-3.5)*v for i,v in enumerate(hold))/42-(-0.06576056925412213))<1e-6
print("PASS",len(out),"DID",base["did"],"holdout",hold)

# Exploratory multi-event screen; transition week excluded from outcome contrast.
allweeks=sorted({week for c,week in rows})
codes=sorted({c for c,week in rows})
def clean(c,i):
    r=rows[c,allweeks[i]]
    return float(r["emergency_days_upper"])==float(r["priority_days_upper"])==0 and math.isfinite(float(r["residential_week_mean"]))
def active(c,i,minimum):
    r=rows[c,allweeks[i]]
    return float(r["emergency_days_upper"])==0 and float(r["priority_days_lower"])==float(r["priority_days_upper"])>=minimum and math.isfinite(float(r["residential_week_mean"]))
events=[]
for i in range(8,len(allweeks)-4):
    pre=[c for c in codes if all(clean(c,k) for k in range(i-8,i))]
    t=[c for c in pre if active(c,i,1) and all(active(c,k,7) for k in range(i+1,i+5))]
    d=[c for c in pre if all(clean(c,k) for k in range(i,i+5))]
    if not t: continue
    def g(k):
        return st.mean(float(rows[c,allweeks[k]]["residential_week_mean"]) for c in t)-st.mean(float(rows[c,allweeks[k]]["residential_week_mean"]) for c in d)
    a=[g(k) for k in range(i-8,i)]
    events.append(dict(week=allweeks[i],treated=t,controls=d,did=st.mean(g(k) for k in range(i+1,i+5))-st.mean(a),placebo=st.mean(a[4:])-st.mean(a[:4])))
assert len(events)==11
assert max(abs(e["did"]-v) for e,v in zip(events,[.7081473214285721,.3068783068783074,.67989417989418,1.1071428571428568,.7270408163265305,.9999999999999993,1.1288265306122442,1.790178571428572,.8075674325674325,.4533549783549778,.5340909090909094]))<1e-6
pathlib.Path("e01_multi_event.json").write_text(json.dumps(events,indent=2))
print("PASS multi-event",len(events))

# Multi-event covariate adjustment, exploratory. Same ridge penalty as single event.
adjusted=[]
for e in events:
    i=allweeks.index(e["week"]); t=e["treated"]; d=e["controls"]
    def yy(c,k): return float(rows[c,allweeks[k]]["residential_week_mean"])
    def ff(c):
        a=[yy(c,k) for k in range(i-8,i)]
        z=[math.log1p(float(rows[c,allweeks[k]]["weekly_positive_reports_per_100k"])) for k in range(i-4,i)]
        return [st.mean(a),z[-1],st.mean(z),math.log(float(rows[c,allweeks[i-1]]["population"])),sum((k-3.5)*v for k,v in enumerate(a))/42]
    a=list(map(ff,t)); b=list(map(ff,d)); target=list(map(st.mean,zip(*a)))
    scale=[st.stdev(v) for v in zip(*(a+b))]
    x=[[(v-m)/s if s else 0 for v,m,s in zip(row,target,scale)] for row in b]
    n=len(d); w=[1/n]*n
    q=[[sum(v*z for v,z in zip(x[j],x[k]))+(.1 if j==k else 0) for k in range(n)] for j in range(n)]
    for it in range(1000000):
        g=[sum(v*z for v,z in zip(row,w)) for row in q]
        j=max((j for j in range(n) if w[j]>0),key=lambda j:g[j]); k=min(range(n),key=lambda k:g[k])
        gap=g[j]-g[k]
        if gap<1e-10: break
        delta=min(w[j],gap/(q[j][j]+q[k][k]-2*q[j][k]))
        w[j]-=delta; w[k]+=delta
    else: raise RuntimeError("nonconvergence")
    def gg(k): return st.mean(yy(c,k) for c in t)-sum(v*yy(c,k) for c,v in zip(d,w))
    pre=[gg(k) for k in range(i-8,i)]
    adjusted.append(dict(week=e["week"],did=st.mean(gg(k) for k in range(i+1,i+5))-st.mean(pre),placebo=st.mean(pre[4:])-st.mean(pre[:4]),ess=1/sum(v*v for v in w),maxSMD=max(abs(sum(v*z for v,z in zip(w,col))) for col in zip(*x)),kkt=gap,weights=dict(zip(d,w))))
pathlib.Path("e01_multi_event_adjusted.json").write_text(json.dumps(adjusted,indent=2))
print("ADJUSTED",json.dumps(adjusted))

# Out-of-fit diagnostics and exploratory SCM, fit first 8 of 16 clean weeks.
diagnostics=[]; scm=[]
for e,z in zip(events,adjusted):
    if e["week"] not in ("2021-05-03","2021-05-10"): continue
    i=allweeks.index(e["week"]); t=e["treated"]; d=e["controls"]
    def yy(c,k): return float(rows[c,allweeks[k]]["residential_week_mean"])
    def gap(k,w): return st.mean(yy(c,k) for c in t)-sum(v*yy(c,k) for c,v in w.items())
    a=[gap(k,z["weights"]) for k in range(i-16,i-8)]
    diagnostics.append(dict(week=e["week"],slope=sum((k-3.5)*v for k,v in enumerate(a))/42,placebo=st.mean(a[4:])-st.mean(a[:4])))
    if not all(clean(c,k) for c in t for k in range(i-16,i)): continue
    d=[c for c in d if all(clean(c,k) for k in range(i-16,i))]
    if not d: continue
    x=[[yy(c,k)-st.mean(yy(j,k) for j in t) for k in range(i-16,i-8)] for c in d]
    n=len(d); w=[1/n]*n
    q=[[sum(v*z for v,z in zip(x[j],x[k]))/8+(.1 if j==k else 0) for k in range(n)] for j in range(n)]
    for it in range(1000000):
        g=[sum(v*z for v,z in zip(row,w)) for row in q]
        j=max((j for j in range(n) if w[j]>0),key=lambda j:g[j]); k=min(range(n),key=lambda k:g[k])
        residual=g[j]-g[k]
        if residual<1e-10: break
        delta=min(w[j],residual/(q[j][j]+q[k][k]-2*q[j][k]))
        w[j]-=delta; w[k]+=delta
    else: raise RuntimeError("SCM nonconvergence")
    ww=dict(zip(d,w)); train=[gap(k,ww) for k in range(i-16,i-8)]; test=[gap(k,ww) for k in range(i-8,i)]; post=[gap(k,ww) for k in range(i+1,i+5)]
    scm.append(dict(week=e["week"],donors=d,weights=ww,train_rmse=math.sqrt(st.mean(v*v for v in train)),holdout_rmse=math.sqrt(st.mean(v*v for v in test)),holdout_mean=st.mean(test),post_mean=st.mean(post),baseline_adjusted=st.mean(post)-st.mean(test),ess=1/sum(v*v for v in w),kkt=residual))
assert abs(diagnostics[0]["placebo"]-.030328133874299557)<1e-6
assert abs(diagnostics[1]["placebo"]-(-.21990764882822023))<1e-6
pathlib.Path("e01_scm_diagnostics.json").write_text(json.dumps(dict(holdout=diagnostics,scm=scm),indent=2))
print("SCM_DIAGNOSTICS",json.dumps(dict(holdout=diagnostics,scm=scm)))
