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

# SCM donor exclusion and same-size pseudo-treated groups.
import itertools
i=allweeks.index("2021-05-10")
T0=["10","17","43"]; D0=scm[0]["donors"]
def scm_fit(t,d):
    def y0(c,k): return float(rows[c,allweeks[i+k]]["residential_week_mean"])
    x=[[y0(c,k)-st.mean(y0(j,k) for j in t) for k in range(-16,-8)] for c in d]
    n=len(d); w=[1/n]*n
    q=[[st.mean(v*z for v,z in zip(x[j],x[k]))+(.1 if j==k else 0) for k in range(n)] for j in range(n)]
    g=[sum(v*z for v,z in zip(row,w)) for row in q]
    for it in range(1000000):
        j=max((j for j in range(n) if w[j]>0),key=lambda j:g[j]); k=min(range(n),key=lambda k:g[k])
        residual=g[j]-g[k]
        if residual<1e-10: break
        delta=min(w[j],residual/(q[j][j]+q[k][k]-2*q[j][k]))
        w[j]-=delta; w[k]+=delta
        g=[sum(v*z for v,z in zip(row,w)) for row in q]
    else: raise RuntimeError("SCM nonconvergence")
    def gg(k): return st.mean(y0(c,k) for c in t)-sum(v*y0(c,k) for c,v in zip(d,w))
    a=[gg(k) for k in range(-16,-8)]; v=[gg(k) for k in range(-8,0)]; p=[gg(k) for k in range(1,5)]
    return dict(train=math.sqrt(st.mean(z*z for z in a)),holdout=math.sqrt(st.mean(z*z for z in v)),post=st.mean(p),adjusted=st.mean(p)-st.mean(v),ess=1/sum(z*z for z in w),gap=residual)
loo=[dict(excluded=c,**scm_fit(T0,[d for d in D0 if d!=c])) for c in D0]
expected=[{"excluded":"02","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"03","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"05","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"06","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"07","train":0.06245271418805961,"holdout":0.2134512204184665,"post":0.7335100393483458,"adjusted":0.8893416165218468,"ess":8.290988555509323,"gap":8.061494527478175e-11},{"excluded":"08","train":0.1379732468485303,"holdout":0.37439211640209025,"post":0.6015882168972437,"adjusted":0.8927670862588653,"ess":4.874863851246965,"gap":8.074872714924908e-11},{"excluded":"15","train":0.06350140917149355,"holdout":0.21550180684763248,"post":0.7306567257241563,"adjusted":0.8903298153409505,"ess":8.428760084391374,"gap":8.991144981318477e-11},{"excluded":"16","train":0.06136082936803432,"holdout":0.2304952238391146,"post":0.7138578932005484,"adjusted":0.8871626433485268,"ess":7.941541150218384,"gap":8.88014731192932e-11},{"excluded":"18","train":0.06328118831513971,"holdout":0.20190521852592844,"post":0.7236288988050397,"adjusted":0.8667684808894973,"ess":8.3456878461014,"gap":9.934343278561464e-11},{"excluded":"19","train":0.06244066112319137,"holdout":0.22211482367598373,"post":0.7194296540752465,"adjusted":0.8863790442862272,"ess":8.326852984714701,"gap":9.176505041952332e-11},{"excluded":"20","train":0.06410015589674845,"holdout":0.21443462156533666,"post":0.6656950175111047,"adjusted":0.8235753176315773,"ess":8.166170856058997,"gap":9.655486132853497e-11},{"excluded":"22","train":0.06350140911160344,"holdout":0.215501806588804,"post":0.7306567260082033,"adjusted":0.8903298153129403,"ess":8.428760078987615,"gap":9.21781748153272e-11},{"excluded":"25","train":0.06550632465243475,"holdout":0.19595284412079414,"post":0.7166961133427157,"adjusted":0.848894917757843,"ess":7.59106079836608,"gap":9.741963138965026e-11},{"excluded":"29","train":0.0726383252856947,"holdout":0.1288684249316185,"post":0.8427555434084417,"adjusted":0.8943956042785697,"ess":7.460214067076497,"gap":9.497406680547549e-11},{"excluded":"30","train":0.06350140911147707,"holdout":0.21550180639782918,"post":0.730656726640637,"adjusted":0.8903298156662172,"ess":8.42876007897616,"gap":9.024085298459106e-11},{"excluded":"31","train":0.06402058911700301,"holdout":0.21703187808083463,"post":0.7213056341442958,"adjusted":0.8850377995440624,"ess":8.432507219359035,"gap":6.609445282745874e-11},{"excluded":"32","train":0.0646838283880544,"holdout":0.21972616518682586,"post":0.720241493336317,"adjusted":0.8861597525451725,"ess":8.497178553496916,"gap":9.632748765309174e-11},{"excluded":"35","train":0.06335894100711154,"holdout":0.2205826587861915,"post":0.7453723232145448,"adjusted":0.9082640613129057,"ess":8.34428169756879,"gap":9.645314061335064e-11},{"excluded":"36","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"37","train":0.0637722675898395,"holdout":0.20454019188548336,"post":0.7740427390429228,"adjusted":0.9189664119944866,"ess":8.249371859156502,"gap":8.010259122670504e-11},{"excluded":"39","train":0.06350140910180914,"holdout":0.21550180672204283,"post":0.7306567261192194,"adjusted":0.8903298154415409,"ess":8.428760078103883,"gap":9.206291284868939e-11},{"excluded":"41","train":0.0744205353894034,"holdout":0.24640030702259827,"post":0.7456353796308606,"adjusted":0.9188478010353878,"ess":8.001175921122929,"gap":9.65487863269221e-11},{"excluded":"42","train":0.06798928488482232,"holdout":0.2337539933898887,"post":0.7700975622098198,"adjusted":0.9564412526769145,"ess":7.653860124549485,"gap":9.362740097107469e-11},{"excluded":"44","train":0.06350140906761965,"holdout":0.21550180675396813,"post":0.7306567257962178,"adjusted":0.8903298151263881,"ess":8.428760075018998,"gap":9.113159879503563e-11},{"excluded":"45","train":0.06095354654101113,"holdout":0.2117118155590565,"post":0.7485171558370334,"adjusted":0.9048307440232636,"ess":8.105209990475071,"gap":9.549968454924951e-11},{"excluded":"46","train":0.06350140911592486,"holdout":0.2155018066632929,"post":0.7306567265225437,"adjusted":0.8903298157914186,"ess":8.42876007937755,"gap":8.971180742722851e-11}]
for a,b in zip(loo,expected):
    assert a["excluded"]==b["excluded"]
    assert max(abs(a[k]-b[k]) for k in ("train","holdout","post","adjusted","ess"))<1e-6
# Deterministic exhaustive donor-only placebo groups, not a randomization test.
placebos=[]
for t in itertools.combinations(D0,3):
    placebos.append(dict(treated=t,**scm_fit(t,[d for d in D0 if d not in t])))
base=scm_fit(T0,D0)
summary=dict(n=len(placebos),abs_exceed=sum(abs(p["adjusted"])>=abs(base["adjusted"]) for p in placebos),positive_exceed=sum(p["adjusted"]>=base["adjusted"] for p in placebos))
pathlib.Path("e01_scm_sensitivity.json").write_text(json.dumps(dict(base=base,loo=loo,placebos=placebos,summary=summary),indent=2))
print("SCM_SENSITIVITY",json.dumps(summary))

# Fit-quality sensitivity, descriptive only; no exchangeability assumption.
quality=[]
for multiplier in (1,2,3,5):
    subset=[p for p in placebos if p["train"]<=multiplier*base["train"] and p["holdout"]<=multiplier*base["holdout"]]
    quality.append(dict(multiplier=multiplier,n=len(subset),abs_exceed=sum(abs(p["adjusted"])>=abs(base["adjusted"]) for p in subset),positive_exceed=sum(p["adjusted"]>=base["adjusted"] for p in subset)))
# Land-border neighbors of Gunma, Ishikawa, Kumamoto, excluding treated.
# Geographic sensitivity only; not a measurement of actual spillovers.
neighbors=set(["07","09","11","15","20","16","18","21","40","44","45","46"])
remaining=[c for c in D0 if c not in neighbors]
border=scm_fit(T0,remaining)
pathlib.Path("e01_scm_quality_border.json").write_text(json.dumps(dict(quality=quality,excluded=sorted(set(D0)&neighbors),remaining=remaining,border=border),indent=2))
print("SCM_QUALITY_BORDER",json.dumps(dict(quality=quality,excluded=sorted(set(D0)&neighbors),remaining=remaining,border=border)))

# Covariate-augmented SCM: training-only covariates, equal block weights.
def cov_scm(lam):
    t=T0; d=D0; n=len(d)
    def yy(c,k): return float(rows[c,allweeks[i+k]]["residential_week_mean"])
    def cov(c):
        return [math.log(float(rows[c,allweeks[i-9]]["population"])),st.mean(math.log1p(float(rows[c,allweeks[i+k]]["weekly_positive_reports_per_100k"])) for k in range(-16,-8))]
    cv={c:cov(c) for c in t+d}
    scales=[st.stdev(cv[c][j] for c in t+d) for j in range(2)]
    x=[[yy(c,k)-st.mean(yy(j,k) for j in t) for k in range(-16,-8)] for c in d]
    z=[[(cv[c][j]-st.mean(cv[a][j] for a in t))/scales[j] for j in range(2)] for c in d]
    q=[[st.mean(a*b for a,b in zip(x[j],x[k]))+lam*st.mean(a*b for a,b in zip(z[j],z[k]))+(.1 if j==k else 0) for k in range(n)] for j in range(n)]
    w=[1/n]*n
    for it in range(1000000):
        g=[sum(a*b for a,b in zip(row,w)) for row in q]
        j=max((j for j in range(n) if w[j]>0),key=lambda j:g[j]); k=min(range(n),key=lambda k:g[k])
        residual=g[j]-g[k]
        if residual<1e-10: break
        delta=min(w[j],residual/(q[j][j]+q[k][k]-2*q[j][k]))
        w[j]-=delta; w[k]+=delta
    else: raise RuntimeError("cov SCM nonconvergence")
    def gg(k): return st.mean(yy(c,k) for c in t)-sum(v*yy(c,k) for c,v in zip(d,w))
    a=[gg(k) for k in range(-16,-8)]; v=[gg(k) for k in range(-8,0)]; p=[gg(k) for k in range(1,5)]
    return dict(lam=lam,train=math.sqrt(st.mean(a0*a0 for a0 in a)),holdout=math.sqrt(st.mean(v0*v0 for v0 in v)),adjusted=st.mean(p)-st.mean(v),post=st.mean(p),balance=[sum(w[k]*z[k][j] for k in range(n)) for j in range(2)],ess=1/sum(a0*a0 for a0 in w),kkt=residual,weights=dict(zip(d,w)))
cov_results=[cov_scm(lam) for lam in (0,.1,1,10)]
assert abs(cov_results[0]["adjusted"]-base["adjusted"])<1e-6
pathlib.Path("e01_scm_covariates.json").write_text(json.dumps(cov_results,indent=2))
print("SCM_COVARIATES",json.dumps(cov_results))

# M10 exploratory controlled interrupted time series, fixed training-only SCM weights.
def solve4(a,b):
    m=[list(row)+[v] for row,v in zip(a,b)]
    for j in range(4):
        k=max(range(j,4),key=lambda k:abs(m[k][j]))
        m[j],m[k]=m[k],m[j]
        v=m[j][j]
        if abs(v)<1e-12: raise ValueError("singular")
        m[j]=[x/v for x in m[j]]
        for k in range(4):
            if k!=j:
                v=m[k][j]; m[k]=[x-v*y for x,y in zip(m[k],m[j])]
    return [row[-1] for row in m]
its=[]
for fit in cov_results:
    for pre in (8,16):
        ks=list(range(-pre,0))+list(range(1,5))
        X=[[1,k,int(k>0),max(k,0)] for k in ks]
        Y=[st.mean(float(rows[c,allweeks[i+k]]["residential_week_mean"]) for c in T0)-sum(w*float(rows[c,allweeks[i+k]]["residential_week_mean"]) for c,w in fit["weights"].items()) for k in ks]
        beta=solve4([[sum(x[j]*x[l] for x in X) for l in range(4)] for j in range(4)],[sum(x[j]*y for x,y in zip(X,Y)) for j in range(4)])
        resid=[y-sum(a*b for a,b in zip(x,beta)) for x,y in zip(X,Y)]
        # Exclude the missing transition-week pair from lag-one diagnostic.
        pairs=[(resid[j-1],resid[j]) for j in range(1,len(ks)) if ks[j]-ks[j-1]==1]
        its.append(dict(lam=fit["lam"],pre=pre,post=4,level=beta[2],slope_change=beta[3],mean_post_contrast=beta[2]+2.5*beta[3],pre_slope=beta[1],rmse=math.sqrt(st.mean(v*v for v in resid)),lag1_crossproduct=sum(a*b for a,b in pairs),n=len(Y)))
pathlib.Path("e01_controlled_its.json").write_text(json.dumps(its,indent=2))
print("CONTROLLED_ITS",json.dumps(its))

# M11 design-only ridge logistic propensity score, three treated regions.
# No causal inference from this tiny sample; all calipers reported.
def ps_features(c):
    return [math.log(float(rows[c,allweeks[i-1]]["population"])),st.mean(math.log1p(float(rows[c,allweeks[i+k]]["weekly_positive_reports_per_100k"])) for k in range(-4,0)),st.mean(float(rows[c,allweeks[i+k]]["residential_week_mean"]) for k in range(-8,0))]
cs=T0+D0
raw=[ps_features(c) for c in cs]
mu=[st.mean(v[j] for v in raw) for j in range(3)]
sd=[st.stdev(v[j] for v in raw) for j in range(3)]
X=[[1]+[(v[j]-mu[j])/sd[j] for j in range(3)] for v in raw]
Y=[int(c in T0) for c in cs]
beta=[0.0]*4
for it in range(10000):
    prob=[1/(1+math.exp(-sum(a*b for a,b in zip(x,beta)))) for x in X]
    g=[sum(x[j]*(y-p) for x,y,p in zip(X,Y,prob))-(beta[j] if j else 0) for j in range(4)]
    if max(map(abs,g))<1e-9: break
    H=[[sum(x[j]*x[k]*p*(1-p) for x,p in zip(X,prob))+(1 if j==k and j else 0) for k in range(4)] for j in range(4)]
    step=solve4(H,g)
    beta=[a+b for a,b in zip(beta,step)]
else: raise RuntimeError("PS nonconvergence")
scores=dict(zip(cs,[sum(a*b for a,b in zip(x,beta)) for x in X]))
scale=st.stdev(scores.values())
support=[min(scores[c] for c in D0),max(scores[c] for c in D0)]
psm=[]
for cal in (.1,.2,.5):
    pairs=[]
    for t in T0:
        d=min(D0,key=lambda d:(abs(scores[t]-scores[d]),d))
        if support[0]<=scores[t]<=support[1] and abs(scores[t]-scores[d])<=cal*scale: pairs.append((t,d))
    balance=[st.mean((raw[cs.index(t)][j]-raw[cs.index(d)][j])/sd[j] for t,d in pairs) for j in range(3)] if pairs else None
    def change(c): return st.mean(float(rows[c,allweeks[i+k]]["residential_week_mean"]) for k in range(1,5))-st.mean(float(rows[c,allweeks[i+k]]["residential_week_mean"]) for k in range(-8,0))
    psm.append(dict(caliper=cal,pairs=pairs,balance=balance,matched=len(pairs),unique_controls=len(set(d for t,d in pairs)),did=st.mean(change(t)-change(d) for t,d in pairs) if pairs else None,design_pass=len(pairs)==3 and len(set(d for t,d in pairs))==3 and max(map(abs,balance))<=.1))
pathlib.Path("e01_psm_design.json").write_text(json.dumps(dict(scores=scores,support=support,results=psm),indent=2))
print("PSM_DESIGN",json.dumps(dict(scores=scores,support=support,results=psm)))
