"""Sensitivity analysis: calendar trend/month seasonality for exploratory monthly HAC models.

Treat all p/q values as exploratory; never change QA or formal paper adoption.
"""
from __future__ import annotations
from datetime import datetime,timedelta,timezone
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/analysis_confirmed/observations.csv"
SCREEN=ROOT/"data/analysis_results/methodology_v12_confirmed/figure_screen.csv"
OUTPUT=ROOT/"data/analysis_results/methodology_v12_robustness"
JST=timezone(timedelta(hours=9))

def classify(q,b,lo,hi):
    if not np.isfinite([q,b,lo,hi]).all():return "UNESTIMABLE"
    if q<.05:
        return "STRONG" if abs(b)>=.5 else "SIGNIFICANT_SMALL"
    return "BOUNDED_NEAR_ZERO" if lo>-.3 and hi<.3 else "INCONCLUSIVE"

def run():
    obs=pd.read_csv(SOURCE,dtype={"candidate_id":str,"period":str,"region_code":str,"x_id":str,"y_id":str})
    screen=pd.read_csv(SCREEN,dtype={"candidate_id":str},keep_default_na=False)
    if screen.candidate_id.duplicated().any():raise ValueError("Duplicate candidate ID in screen")
    if not screen.formal_adoption.eq("HOLD").all():raise ValueError("Review formal adoption before robustness run")
    rows=[]
    for a in screen.to_dict("records"):
        out={"candidate_id":a["candidate_id"],"x_id":a["x_id"],"y_id":a["y_id"],
             "family":a["family"],"initial_classification":a["classification"],
             "n":a["n"],"status":"NOT_ELIGIBLE","reason":"","beta":np.nan,
             "p_raw":np.nan,"lo90":np.nan,"hi90":np.nan,"lo95":np.nan,"hi95":np.nan,
             "q_exploratory":np.nan,"sensitivity_classification":"NOT_ELIGIBLE",
             "primary_beta":a.get("beta",""),"formal_adoption":"HOLD"}
        if a["classification"]=="NOT_SCREENED":
            out["reason"]="Monthly HAC figure rule not applicable";rows.append(out);continue
        d=obs.loc[obs.candidate_id==a["candidate_id"]].copy()
        try:
            if len(d)!=int(float(a["n"])):raise ValueError("Candidate observation counts differ")
            if d.region_code.nunique()!=1:raise ValueError("Not a national time series")
            if not d.x_id.eq(a["x_id"]).all() or not d.y_id.eq(a["y_id"]).all():
                raise ValueError("Candidate indicator IDs conflict with observations")
            if d[["x_value","y_value"]].isna().any().any():raise ValueError("Missing numerical values")
            period=pd.PeriodIndex(d.period,freq="M")
            if len(period.unique())!=len(d):raise ValueError("Duplicate months")
            d=d.assign(_period=period).sort_values("_period")
            p=pd.PeriodIndex(d.period,freq="M")
            if not list(p)==list(pd.period_range(p.min(),p.max(),freq="M")):raise ValueError("Missing months")
            if "E00-1" in (a["x_id"],a["y_id"]) and p.min()<=pd.Period("2020-01",freq="M"):
                raise ValueError("Partial January 2020 case reporting")
            x=pd.to_numeric(d.x_value,errors="coerce").to_numpy(float)
            y=pd.to_numeric(d.y_value,errors="coerce").to_numpy(float)
            if not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError("Nonfinite data")
            if np.std(x)==0 or np.std(y)==0:raise ValueError("Constant variables")
            x=(x-x.mean())/x.std();y=(y-y.mean())/y.std()
            month=pd.get_dummies(pd.Series(p.month,name="month"),prefix="month",drop_first=True,dtype=float)
            X=pd.concat([pd.Series(x,name="x"),pd.Series(np.arange(len(p),dtype=float),name="trend"),month],axis=1)
            X=sm.add_constant(X,has_constant="add")
            if np.linalg.matrix_rank(X)!=X.shape[1] or len(y)<=X.shape[1]:
                raise ValueError("Rank-deficient trend/seasonality specification")
            result=sm.OLS(y,X).fit(cov_type="HAC",cov_kwds={"maxlags":3})
            ci90=result.conf_int(alpha=.10).loc["x"]
            ci95=result.conf_int(alpha=.05).loc["x"]
            out.update(beta=float(result.params["x"]),p_raw=float(result.pvalues["x"]),
                lo90=float(ci90.iloc[0]),hi90=float(ci90.iloc[1]),
                lo95=float(ci95.iloc[0]),hi95=float(ci95.iloc[1]),
                status="EXPLORATORY_HOLD")
        except (ValueError,TypeError,KeyError,np.linalg.LinAlgError) as exc:
            out["status"]="UNESTIMABLE_HOLD";out["reason"]=f"{type(exc).__name__}: {exc}"
        rows.append(out)
    result=pd.DataFrame(rows)
    for fam,idx in result[result.initial_classification!="NOT_SCREENED"].groupby("family").groups.items():
        p=result.loc[idx,"p_raw"].astype(float).fillna(1).to_numpy()
        q=multipletests(p,alpha=.05,method="fdr_bh")[1]
        result.loc[idx,"q_exploratory"]=q
        for ix in idx:
            d=result.loc[ix]
            if d.status=="EXPLORATORY_HOLD":
                result.at[ix,"sensitivity_classification"]=classify(float(d.q_exploratory),float(d.beta),float(d.lo90),float(d.hi90))
    result["strong_survived"]=(result.initial_classification=="STRONG")&(result.sensitivity_classification=="STRONG")&(pd.to_numeric(result.primary_beta,errors="coerce")*result.beta>0)
    result["equivalence_survived"]=(result.initial_classification=="BOUNDED_NEAR_ZERO")&(result.sensitivity_classification=="BOUNDED_NEAR_ZERO")
    OUTPUT.mkdir(parents=True,exist_ok=True)
    result.to_csv(OUTPUT/"results.csv",index=False)
    summary={"recorded_at_jst":datetime.now(JST).isoformat(),
             "source_observations_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
             "source_screen_sha256":hashlib.sha256(SCREEN.read_bytes()).hexdigest(),
             "candidate_rows":len(result),
             "screened_monthly":int((result.initial_classification!="NOT_SCREENED").sum()),
             "sensitivity_status_counts":result.status.value_counts().to_dict(),
             "initial_classification_counts":result.initial_classification.value_counts().to_dict(),
             "sensitivity_classification_counts":result.sensitivity_classification.value_counts().to_dict(),
             "strong_survived_ids":result.loc[result.strong_survived,"candidate_id"].tolist(),
             "equivalence_survived_ids":result.loc[result.equivalence_survived,"candidate_id"].tolist(),
             "formal_adoption":"NONE","regression":"Standardized OLS with linear trend, calendar month dummies, HAC lag 3",
             "limitations":"Post-hoc exploratory model family. Trend/seasonality adjustment does not remove confounding/endogeneity or reporting-definition issues."}
    (OUTPUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
    return summary
if __name__=="__main__":
    assert classify(.01,.6,.3,.8)=="STRONG"
    assert classify(.8,.02,-.2,.2)=="BOUNDED_NEAR_ZERO"
    run()
