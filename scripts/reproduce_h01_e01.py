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

# Independent event enumeration and pre-intervention diagnostics.
expected_events=json.loads("[{\"week\":\"2021-01-04\",\"policy\":\"emergency\",\"treated\":[\"11\",\"12\",\"13\",\"14\"],\"controls\":[\"01\",\"02\",\"03\",\"04\",\"05\",\"06\",\"07\",\"08\",\"10\",\"15\",\"16\",\"17\",\"18\",\"19\",\"20\",\"22\",\"24\",\"25\",\"29\",\"30\",\"31\",\"32\",\"33\",\"34\",\"35\",\"36\",\"37\",\"38\",\"39\",\"41\",\"42\",\"43\",\"44\",\"45\",\"46\",\"47\"],\"preGap\":[3.15079365079365,2.900793650793651,3.15873015873016,3.4246031746031744,3.333333333333335,2.908730158730157,3.4325396825396814,3.26190476190477],\"postGap\":[2.9563492063492074,5.638888888888887,6.111111111111113,5.6388888888888875],\"preSlope\":0.030895691609977828,\"preRms\":0.19510133615150618},{\"week\":\"2021-01-11\",\"policy\":\"emergency\",\"treated\":[\"09\",\"21\",\"23\",\"26\",\"27\",\"28\",\"40\"],\"controls\":[\"01\",\"02\",\"03\",\"04\",\"05\",\"06\",\"07\",\"08\",\"10\",\"15\",\"16\",\"17\",\"18\",\"19\",\"20\",\"22\",\"24\",\"25\",\"29\",\"30\",\"31\",\"32\",\"33\",\"34\",\"35\",\"36\",\"37\",\"38\",\"39\",\"41\",\"42\",\"43\",\"44\",\"45\",\"46\",\"47\"],\"preGap\":[0.44671201814058925,0.3219954648526073,0.5980725623582761,0.7925170068027221,0.6077097505668934,0.8509070294784569,0.9098639455782411,0.6604308390022684],\"postGap\":[1.0980725623582765,2.0702947845804998,1.7562358276643968,1.8605442176870728],\"preSlope\":0.05963178922362663,\"preRms\":0.18764771760160906},{\"week\":\"2021-04-05\",\"policy\":\"priority\",\"treated\":[\"04\"],\"controls\":[\"01\",\"02\",\"03\",\"05\",\"06\",\"07\",\"08\",\"09\",\"10\",\"15\",\"16\",\"17\",\"18\",\"19\",\"20\",\"22\",\"24\",\"25\",\"29\",\"30\",\"31\",\"32\",\"33\",\"34\",\"35\",\"36\",\"37\",\"39\",\"41\",\"42\",\"43\",\"44\",\"45\",\"46\"],\"preGap\":[0.7352941176470571,0.6470588235294104,0.6512605042016801,0.27731092436974825,1.2521008403361336,1.2563025210084033,2.407563025210084,2.4243697478991604],\"postGap\":[2.873949579831933,2.172268907563025,1.9747899159663866,1.9075630252100835],\"preSlope\":0.278761504601841,\"preRms\":0.7613320089008433},{\"week\":\"2021-04-12\",\"policy\":\"priority\",\"treated\":[\"47\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"07\",\"08\",\"09\",\"10\",\"15\",\"16\",\"17\",\"18\",\"19\",\"20\",\"22\",\"25\",\"29\",\"30\",\"31\",\"32\",\"33\",\"34\",\"35\",\"36\",\"37\",\"39\",\"41\",\"42\",\"43\",\"44\",\"45\",\"46\"],\"preGap\":[1.6651785714285703,1.3883928571428559,1.4687500000000009,0.41964285714285676,0.5803571428571423,2.0044642857142856,2.4464285714285716,1.9017857142857149],\"postGap\":[1.7544642857142856,3.977678571428571,0.741071428571427,0.7232142857142883],\"preSlope\":0.10374149659863964,\"preRms\":0.6483942772046457},{\"week\":\"2021-04-19\",\"policy\":\"priority\",\"treated\":[\"38\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"07\",\"08\",\"09\",\"15\",\"16\",\"18\",\"19\",\"20\",\"22\",\"25\",\"29\",\"30\",\"31\",\"32\",\"35\",\"36\",\"37\",\"39\",\"41\",\"42\",\"44\",\"45\",\"46\"],\"preGap\":[-0.5555555555555554,-0.4761904761904754,-0.6719576719576725,-0.20634920634920695,0.047619047619047894,0.15873015873015905,0.7724867724867734,1.6402116402116405],\"postGap\":[2.174603174603174,1.947089947089946,1.1375661375661394,1.3703703703703702],\"preSlope\":0.28999748047367097,\"preRms\":0.7315364943864303},{\"week\":\"2021-05-03\",\"policy\":\"priority\",\"treated\":[\"21\",\"24\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"07\",\"08\",\"09\",\"15\",\"16\",\"18\",\"19\",\"20\",\"22\",\"25\",\"29\",\"30\",\"31\",\"32\",\"35\",\"36\",\"37\",\"39\",\"41\",\"42\",\"44\",\"45\",\"46\"],\"preGap\":[0.6851851851851847,0.6507936507936503,0.6190476190476191,0.30158730158730185,0.41534391534391624,0.6402116402116405,0.3888888888888884,0.8756613756613749],\"postGap\":[1.851851851851853,1.227513227513228,1.219576719576719,1.2777777777777772],\"preSlope\":0.0023935500125976195,\"preRms\":0.17652536416507258},{\"week\":\"2021-05-10\",\"policy\":\"emergency\",\"treated\":[\"33\",\"34\",\"40\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"07\",\"08\",\"09\",\"15\",\"16\",\"18\",\"19\",\"20\",\"22\",\"25\",\"29\",\"30\",\"31\",\"32\",\"35\",\"36\",\"37\",\"39\",\"41\",\"42\",\"44\",\"45\",\"46\"],\"preGap\":[0.6507936507936498,0.4761904761904763,0.39682539682539764,0.24867724867724972,0.44973544973544977,0.6507936507936507,0.6613756613756614,1.0423280423280445],\"postGap\":[2.370370370370371,2.91005291005291,3.301587301587301,2.6878306878306875],\"preSlope\":0.05511463844797199,\"preRms\":0.22387639406537263},{\"week\":\"2021-05-10\",\"policy\":\"priority\",\"treated\":[\"10\",\"17\",\"43\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"07\",\"08\",\"09\",\"15\",\"16\",\"18\",\"19\",\"20\",\"22\",\"25\",\"29\",\"30\",\"31\",\"32\",\"35\",\"36\",\"37\",\"39\",\"41\",\"42\",\"44\",\"45\",\"46\"],\"preGap\":[0.5079365079365075,0.23809523809523858,-0.07936507936507864,0.10582010582010648,0.11640211640211628,0.36507936507936467,0.42328042328042237,0.7566137566137581],\"postGap\":[1.2751322751322762,1.4338624338624326,1.539682539682539,1.4497354497354502],\"preSlope\":0.047745023935500154,\"preRms\":0.24753480681643522},{\"week\":\"2021-08-02\",\"policy\":\"priority\",\"treated\":[\"07\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"15\",\"18\",\"20\",\"29\",\"30\",\"31\",\"32\",\"35\",\"36\",\"44\"],\"preGap\":[-0.1020408163265305,0.07142857142857162,0.204081632653061,0.4285714285714284,0.24489795918367419,0.010204081632652962,0.9285714285714279,1.0510204081632653],\"postGap\":[0.8775510204081631,1.8367346938775526,1.1020408163265305,0.5816326530612237],\"preSlope\":0.13799805636540327,\"preRms\":0.39716528608771445},{\"week\":\"2021-08-16\",\"policy\":\"priority\",\"treated\":[\"16\",\"19\",\"37\",\"38\",\"46\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"15\",\"18\",\"20\",\"29\",\"30\",\"31\",\"32\",\"35\",\"36\",\"44\"],\"preGap\":[0.8040816326530607,0.9142857142857141,0.30204081632653157,0.7244897959183669,0.5,0.39387755102040867,0.8204081632653062,0.8367346938775526],\"postGap\":[1.816326530612244,1.667346938775509,1.8061224489795906,1.6551020408163275],\"preSlope\":-0.002259475218658721,\"preRms\":0.21536883093956471},{\"week\":\"2021-08-23\",\"policy\":\"priority\",\"treated\":[\"45\"],\"controls\":[\"02\",\"03\",\"05\",\"06\",\"15\",\"18\",\"20\",\"29\",\"30\",\"31\",\"32\",\"35\",\"36\",\"44\"],\"preGap\":[1,-0.18367346938775464,1.2959183673469385,0.5,0.051020408163265696,1.4489795918367352,0.5510204081632661,2.1020408163265305],\"postGap\":[2.0102040816326525,1.8061224489795906,2.3979591836734695,2.3979591836734695],\"preSlope\":0.13568999028182707,\"preRms\":0.7129440296406512},{\"week\":\"2022-01-03\",\"policy\":\"priority\",\"treated\":[\"34\",\"35\",\"47\"],\"controls\":[\"03\",\"04\",\"05\",\"16\",\"18\",\"19\",\"25\",\"29\",\"30\",\"31\",\"36\",\"38\",\"39\"],\"preGap\":[0.838827838827839,0.901098901098901,0.5714285714285721,0.681318681318682,0.1868131868131866,0.1062271062271063,0.39194139194139144,-1.0915750915750948],\"postGap\":[0.8058608058608066,2.813186813186814,2.824175824175825,1.655677655677656],\"preSlope\":-0.21367521367521403,\"preRms\":0.5980905168668985},{\"week\":\"2022-01-17\",\"policy\":\"priority\",\"treated\":[\"10\",\"11\",\"12\",\"13\",\"14\",\"15\",\"21\",\"23\",\"24\",\"37\",\"42\",\"43\",\"45\"],\"controls\":[\"03\",\"04\",\"05\",\"16\",\"18\",\"19\",\"25\",\"29\",\"31\",\"36\",\"38\"],\"preGap\":[0.8581418581418578,1.103896103896103,1.280719280719281,0.9170829170829173,0.836163836163835,0.037962037962035566,0.9380619380619386,0.802197802197802],\"postGap\":[1.503496503496505,1.7652347652347657,1.59140859140859,1.7952047952047945],\"preSlope\":-0.05988059559488135,\"preRms\":0.33987180403176387},{\"week\":\"2022-01-24\",\"policy\":\"priority\",\"treated\":[\"01\",\"02\",\"06\",\"07\",\"08\",\"09\",\"17\",\"20\",\"22\",\"26\",\"27\",\"28\",\"32\",\"33\",\"40\",\"41\",\"44\",\"46\"],\"controls\":[\"03\",\"04\",\"05\",\"16\",\"18\",\"19\",\"25\",\"29\",\"31\",\"36\",\"38\"],\"preGap\":[0.28643578643578627,0.25324675324675416,0.08802308802308767,0.006493506493506107,-0.65007215007215,0.03391053391053411,-0.015873015873015817,0.2806637806637813],\"postGap\":[0.4898989898989887,0.5822510822510809,0.5894660894660895,0.46248196248196205],\"preSlope\":-0.026248883391740495,\"preRms\":0.28432781757062114},{\"week\":\"2022-01-31\",\"policy\":\"priority\",\"treated\":[\"30\"],\"controls\":[\"03\",\"04\",\"05\",\"16\",\"18\",\"19\",\"25\",\"29\",\"31\",\"36\",\"38\"],\"preGap\":[-0.3896103896103895,-0.6103896103896105,-0.49350649350649345,-1.896103896103897,-0.9740259740259747,-0.5714285714285712,0.2727272727272734,-0.025974025974026205],\"postGap\":[-0.15584415584415634,-0.11688311688311614,0.16883116883116855,-0.2857142857142856],\"preSlope\":0.0910636982065554,\"preRms\":0.6088831056644919},{\"week\":\"2022-02-07\",\"policy\":\"priority\",\"treated\":[\"39\"],\"controls\":[\"03\",\"04\",\"05\",\"16\",\"18\",\"19\",\"25\",\"29\",\"31\",\"36\",\"38\"],\"preGap\":[-0.03896103896103886,-0.49350649350649345,-1.7532467532467546,-1.116883116883117,-0.7142857142857135,-0.012987012987012214,-0.16883116883116944,-0.15584415584415634],\"postGap\":[0.025974025974026205,0.5974025974025965,-0.14285714285714235,0.45454545454545414],\"preSlope\":0.07653061224489796,\"preRms\":0.5754520944473829}]")
weeks=sorted(set(r["week_start"] for r in rows))
regions=sorted(set(r["prefecture_code"] for r in rows))
def exact(r):
    return finite(r,"residential_week_mean") and all(finite(r,k+"_lower") and finite(r,k+"_upper") and float(r[k+"_lower"])==float(r[k+"_upper"]) for k in ("emergency_days","priority_days"))
def days(r,p): return float(r[p+"_days_lower"])
def zero(r): return days(r,"emergency")==days(r,"priority")==0
actual=[]
for i in range(8,len(weeks)-3):
    window=weeks[i-8:i+4]
    assert (date.fromisoformat(window[-1])-date.fromisoformat(window[0])).days==77
    for policy in ("emergency","priority"):
        other="priority" if policy=="emergency" else "emergency"
        treated=[]; controls=[]
        for region in regions:
            rr=[lookup[(region,w)] for w in window]
            if not all(map(exact,rr)): continue
            if all(map(zero,rr)): controls.append(region)
            if all(map(zero,rr[:8])) and days(rr[8],policy)>0 and all(days(r,policy)==7 for r in rr[9:]) and all(days(r,other)==0 for r in rr[8:]): treated.append(region)
        if not treated or not controls: continue
        gap=[st.mean(float(lookup[(g,w)]["residential_week_mean"]) for g in treated)-st.mean(float(lookup[(g,w)]["residential_week_mean"]) for g in controls) for w in window]
        pre=gap[:8]; slope=st.linear_regression(range(8),pre).slope
        rms=math.sqrt(st.mean((v-st.mean(pre))**2 for v in pre))
        actual.append(dict(week=weeks[i],policy=policy,treated=treated,controls=controls,preGap=pre,postGap=gap[8:],preSlope=slope,preRms=rms))
assert len(actual)==len(expected_events)==16
for a,e in zip(actual,expected_events):
    for k in ("week","policy","treated","controls"): assert a[k]==e[k],(k,a,e)
    for k in ("preGap","postGap","preSlope","preRms"): np.testing.assert_allclose(a[k],e[k],atol=1e-9,rtol=1e-8)
    print(json.dumps(dict(event=a["week"],policy=a["policy"],treated=len(a["treated"]),controls=len(a["controls"]),preSlope=a["preSlope"],preRms=a["preRms"],status="PASS")))
print("EVENT_SCREEN_PASS_16_OF_16")


# Independent pre/post 2021-09-13 reporting-regime stratification (E01 sensitivity, non-causal).
# The 2021-09-13 week is omitted because the preceding-case covariate crosses regimes.
# The strata may also differ in variant, vaccine, policy, and season; coefficient
# differences must NEVER be interpreted as effects caused by the reporting change.
epoch_targets={
    "before_20210913": {
        "n":3235, "weeks":69,
        "beta":[1.4011000475430802,0.6829467264598014,0.0058440639358481854],
        "se":[0.1819323687074144,0.11139822788073012,0.0024498000895603576],
    },
    "after_20210913": {
        "n":2491, "weeks":53,
        "beta":[2.0740923900818067,0.43771706528901955,0.0012930015584415068],
        "se":[0.167974099021246,0.13676211646609052,0.00016846772861433718],
    },
}
for epoch,expected_epoch in epoch_targets.items():
    selected=[
        r for r in rows
        if valid(r) and (r["week_start"]<="2021-09-06" if epoch=="before_20210913"
            else r["week_start"]>="2021-09-20")
    ]
    # a already requires exact emergency/priority exposure and finite prior case reports.
    assert len(selected)==expected_epoch["n"],(epoch,len(selected))
    ee=np.array([
        [float(r["emergency_days_lower"])/7,
         float(r["priority_days_lower"])/7,
         float(r["prior_1week_reports_per_100k"]),
         float(r["residential_week_mean"])]
        for r in selected
    ])
    ge=np.array([r["prefecture_code"] for r in selected])
    we=np.array([r["week_start"] for r in selected])
    assert len(np.unique(ge))==47 and len(np.unique(we))==expected_epoch["weeks"]
    for iteration in range(1000):
        old=ee.copy()
        for group in (ge,we):
            for label in np.unique(group):
                mask=group==label
                ee[mask]-=ee[mask].mean(axis=0)
        if np.max(np.abs(ee-old))<1e-10: break
    else: raise RuntimeError("FE did not converge for epoch "+epoch)
    pe,pse=fit(
        ee[:,:3],ee[:,3],ge,
        3+len(np.unique(ge))+len(np.unique(we))-1
    )
    np.testing.assert_allclose(pe,expected_epoch["beta"],rtol=1e-7,atol=1e-10)
    np.testing.assert_allclose(pse,expected_epoch["se"],rtol=1e-7,atol=1e-10)
    print(json.dumps({
        "sensitivity":"reporting_epoch_"+epoch,
        "n":len(selected),
        "prefectures":len(np.unique(ge)),
        "weeks":len(np.unique(we)),
        "beta":pe.tolist(),
        "se":pse.tolist(),
        "status":"PASS_NONCAUSAL_SENSITIVITY",
    }))
print("H01_E01_REPORTING_EPOCH_SENSITIVITY_PASS_2_OF_2")
