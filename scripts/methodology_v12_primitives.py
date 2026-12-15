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

if __name__=="__main__":
    assert descriptive(pd.Series([1,2,3]))["mean"]==2
    assert baseline_change(120,100)["percent_change"]==20
    assert abs(correlation([1,2,3,4],[2,4,6,8])["coefficient"]-1)<1e-10
    assert np.allclose(adjust_family([.01,.04,.03]),[.03,.04,.04])
    print("Synthetic primitive checks passed")
