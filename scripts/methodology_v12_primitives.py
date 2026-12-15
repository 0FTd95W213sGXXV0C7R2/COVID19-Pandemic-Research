"""Methodology v1.2: preliminary statistical primitives, not an eligibility engine.
Recorded 2026-12-16 JST. Synthetic tests only; no research adoption implied.
"""
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

def descriptive(s):
    s = pd.to_numeric(s, errors="coerce").replace([np.inf,-np.inf],np.nan).dropna()
    return {"n":len(s),"mean":s.mean(),"sd":s.std(),"median":s.median(),"min":s.min(),"max":s.max()}

def baseline_change(value, baseline):
    if not np.isfinite([value,baseline]).all() or baseline == 0:
        raise ValueError("Invalid or zero baseline")
    return {"difference":value-baseline,"percent_change":100*(value-baseline)/baseline}

def correlation(x,y,method="pearson"):
    d=pd.DataFrame({"x":x,"y":y}).replace([np.inf,-np.inf],np.nan).dropna()
    if len(d)<4 or d.nunique().min()<2:
        raise ValueError("Insufficient variation or observations")
    if method not in ("pearson","spearman"):
        raise ValueError("Unknown method")
    f=stats.pearsonr if method=="pearson" else stats.spearmanr
    a=f(d.x,d.y)
    return {"n":len(d),"coefficient":float(a.statistic),"p_iid_only":float(a.pvalue),"status":"descriptive_only_pending_dependence_review"}

def adjust_family(pvalues):
    p=np.asarray(pvalues,dtype=float)
    if not len(p) or not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError("Invalid prespecified family")
    return multipletests(p,alpha=.05,method="fdr_bh")[1]

def regression(y,X,cov_type="HC3",groups=None,maxlags=None):
    # Caller must verify eligibility, time order, complete keys and model specification.
    X=sm.add_constant(X,has_constant="add")
    if not np.isfinite(np.asarray(X,dtype=float)).all() or not np.isfinite(np.asarray(y,dtype=float)).all():
        raise ValueError("Nonfinite model input")
    if len(X)<=X.shape[1] or np.linalg.matrix_rank(X)<X.shape[1]:
        raise ValueError("Rank deficient or insufficient degrees of freedom")
    kw={}
    if cov_type=="HAC":
        if not isinstance(maxlags,int) or not 0<=maxlags<len(X):
            raise ValueError("Invalid HAC lag")
        kw={"maxlags":maxlags}
    elif cov_type=="cluster":
        if groups is None or len(groups)!=len(X) or len(set(groups))<2:
            raise ValueError("Invalid clusters")
        kw={"groups":groups}
    elif cov_type!="HC3":
        raise ValueError("Unsupported covariance")
    fit=sm.OLS(y,X,missing="raise").fit(cov_type=cov_type,cov_kwds=kw,use_t=True)
    return {"n":int(fit.nobs),"covariance":cov_type,"coefficients":fit.params.tolist(),"p":fit.pvalues.tolist(),"ci95":np.asarray(fit.conf_int()).tolist()}


def lag_correlation(frame, time, x, y, lag, freq):
    if not isinstance(lag,int):
        raise ValueError("Prespecify integer lag")
    d=frame[[time,x,y]].copy()
    d[time]=pd.PeriodIndex(d[time],freq=freq)
    if d[time].isna().any() or d[time].duplicated().any():
        raise ValueError("Invalid or duplicate time keys")
    a=d[[time,x]].copy()
    a[time]=a[time]+lag
    b=a.merge(d[[time,y]],on=time,validate="one_to_one")
    return dict(correlation(b[x],b[y]),lag=lag,frequency=freq)

def partial_correlation(frame,x,y,controls):
    if not controls or len(set([x,y,*controls]))!=2+len(controls):
        raise ValueError("Distinct prespecified controls required")
    d=frame[[x,y,*controls]].replace([np.inf,-np.inf],np.nan).dropna()
    z=sm.add_constant(d[controls],has_constant="add")
    df=len(d)-len(controls)-2
    if df<=1 or np.linalg.matrix_rank(z)<z.shape[1]:
        raise ValueError("Insufficient residual degrees of freedom")
    a=sm.OLS(d[x],z).fit().resid
    b=sm.OLS(d[y],z).fit().resid
    if np.std(a)<1e-12 or np.std(b)<1e-12:
        raise ValueError("No residual variation")
    r=float(np.clip(stats.pearsonr(a,b).statistic,-1,1))
    p=0.0 if abs(r)==1 else float(2*stats.t.sf(abs(r)*np.sqrt(df/(1-r*r)),df))
    return {"n":len(d),"coefficient":r,"p_iid_only":p,"status":"descriptive_only_pending_dependence_review"}

def panel_frame(frame,unit,time,columns):
    d=frame[[unit,time,*columns]].copy()
    if d[[unit,time]].isna().any().any() or d.duplicated([unit,time]).any():
        raise ValueError("Invalid panel keys")
    return d.replace([np.inf,-np.inf],np.nan).dropna()

def twfe(frame,unit,time,y,x,controls=()):
    d=panel_frame(frame,unit,time,[y,x,*controls])
    if d[unit].nunique()<2 or d[time].nunique()<2:
        raise ValueError("Insufficient panel dimensions")
    z=pd.concat([d[[x,*controls]],pd.get_dummies(d[unit],prefix="unit",drop_first=True,dtype=float),pd.get_dummies(d[time],prefix="time",drop_first=True,dtype=float)],axis=1)
    out=regression(d[y],z,cov_type="cluster",groups=d[unit])
    return dict(out,terms=["const",*z.columns.tolist()],clusters=d[unit].nunique(),status="exploratory_pending_design_review")

def did(frame,unit,time,y,treated,post,design_review=False):
    if design_review is not True:
        raise ValueError("Document comparison group and parallel-trend review first")
    d=panel_frame(frame,unit,time,[y,treated,post])
    if set(d[treated])!={0,1} or set(d[post])!={0,1}:
        raise ValueError("Binary treatment and period required")
    if d.groupby(unit)[treated].nunique().max()!=1 or d.groupby(time)[post].nunique().max()!=1:
        raise ValueError("Only common-adoption two-group design supported")
    if d.groupby([treated,post]).size().size!=4:
        raise ValueError("Missing group-period cell")
    d["did_interaction"]=d[treated]*d[post]
    return twfe(d,unit,time,y,"did_interaction")

if __name__=="__main__":
    assert descriptive(pd.Series([1,2,3]))["mean"]==2
    assert baseline_change(120,100)["percent_change"]==20
    assert abs(correlation([1,2,3,4],[2,4,6,8])["coefficient"]-1)<1e-10
    assert np.allclose(adjust_family([.01,.04,.03]),[.03,.04,.04])
    assert abs(correlation([1,2,3,4],[4,3,2,1],"spearman")["coefficient"]+1)<1e-10
    lagdata=pd.DataFrame({"t":["2020-01","2020-02","2020-03","2020-04","2020-05"],"x":[1,3,2,5,4],"y":[99,1,3,2,5]})
    assert abs(lag_correlation(lagdata,"t","x","y",1,"M")["coefficient"]-1)<1e-10
    rng=np.random.default_rng(123)
    z=rng.normal(size=80)
    x=rng.normal(size=80)
    y=2*x+3*z
    d=pd.DataFrame({"x":x+z,"y":y,"z":z})
    assert abs(partial_correlation(d,"x","y",["z"])["coefficient"]-1)<1e-10
    fit=regression(y,pd.DataFrame({"x":x,"z":z}))
    assert np.allclose(fit["coefficients"],[0,2,3])
    panel=pd.DataFrame([(i,t,int(i>=4),int(t>=3)) for i in range(8) for t in range(6)],columns=["unit","time","treated","post"])
    panel["x"]=panel.treated*panel.post
    panel["y"]=panel.unit+2*panel.time+4*panel.x
    assert abs(twfe(panel,"unit","time","y","x")["coefficients"][1]-4)<1e-10
    assert abs(did(panel,"unit","time","y","treated","post",True)["coefficients"][1]-4)<1e-10
    try:
        did(panel,"unit","time","y","treated","post")
    except ValueError:
        pass
    else:
        raise AssertionError("DiD design gate failed")
    print("M01-M09 synthetic point-estimate checks passed")
