"""Exploratory monthly screening per FIGURE_SELECTION_POLICY; no formal adoption."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from methodology_v12_confirmed_batch import run, SOURCE, OUTPUT

def classify(q,b,lo,hi):
    if not np.isfinite([q,b,lo,hi]).all():
        return "UNESTIMABLE"
    if q<.05:
        return "STRONG" if abs(b)>=.50 else "SIGNIFICANT_SMALL"
    return "BOUNDED_NEAR_ZERO" if lo>-.30 and hi<.30 else "INCONCLUSIVE"

def fit(y,x,lag):
    X=sm.add_constant(x,has_constant="add")
    if np.linalg.matrix_rank(X)!=X.shape[1] or len(y)<=X.shape[1]:
        raise ValueError("Rank or degrees of freedom")
    m=sm.OLS(y,X).fit(cov_type="HAC",cov_kwds={"maxlags":lag})
    return dict(beta=float(m.params["x"]),p=float(m.pvalues["x"]),
                lo90=float(m.conf_int(.10).loc["x",0]),hi90=float(m.conf_int(.10).loc["x",1]),
                lo95=float(m.conf_int(.05).loc["x",0]),hi95=float(m.conf_int(.05).loc["x",1]))

def main():
    results=run()
    obs=pd.read_csv(SOURCE/"observations.csv",dtype={"candidate_id":str,"period":str})
    rows=[]
    for a in results.to_dict("records"):
        row=dict(candidate_id=a["candidate_id"],x_id=a["x_id"],y_id=a["y_id"],family=a["family"],n=a["n"],formal_adoption="HOLD",classification="NOT_SCREENED",reason="")
        if a["status"]!="EXPLORATORY_HOLD" or a["frequency"]!="monthly" or a["model"]!="OLS_HAC":
            row["reason"]="Monthly HAC rule not applicable"
            rows.append(row);continue
        d=obs[obs.candidate_id==a["candidate_id"]].sort_values("period").copy()
        try:
            if "E00-1" in (a["x_id"],a["y_id"]) and d.period.min()<="2020-01":
                raise ValueError("Partial January 2020 requires exclusion and revalidation")
            x=(d.x_value-d.x_value.mean())/d.x_value.std(ddof=0)
            y=(d.y_value-d.y_value.mean())/d.y_value.std(ddof=0)
            X=pd.DataFrame({"x":x.to_numpy()})
            y=y.to_numpy()
            row.update(fit(y,X,3))
            for lag in (1,6):
                row["beta_lag"+str(lag)]=fit(y,X,lag)["beta"]
                row["p_lag"+str(lag)]=fit(y,X,lag)["p"]
            month=pd.PeriodIndex(d.period,freq="M").month
            Z=pd.concat([X,pd.Series(np.arange(len(d)),name="trend"),pd.get_dummies(month,drop_first=True,dtype=float)],axis=1)
            try:
                s=fit(y,Z,3)
                row.update(sensitivity_beta=s["beta"],sensitivity_p=s["p"],sensitivity_status="ESTIMATED")
            except ValueError as e:
                row["sensitivity_status"]=str(e)
            row["classification"]="PENDING_FDR"
        except (ValueError,TypeError,np.linalg.LinAlgError) as e:
            row["reason"]=str(e)
        rows.append(row)
    f=pd.DataFrame(rows)
    for _,idx in f[f.classification=="PENDING_FDR"].groupby("family").groups.items():
        # Retain failed monthly tests in the exploratory family as p=1 for conservative adjustment.
        family=f.loc[idx[0],"family"]
        all_idx=f.index[f.family==family]
        p=f.loc[all_idx,"p"].fillna(1)
        q=multipletests(p,method="fdr_bh")[1]
        f.loc[all_idx,"q_exploratory"]=q
        for i in idx:
            a=f.loc[i]
            f.loc[i,"classification"]=classify(a.q_exploratory,a.beta,a.lo90,a.hi90)
    f.to_csv(OUTPUT/"figure_screen.csv",index=False)
    summary={"recorded_at_jst":datetime.now(timezone(timedelta(hours=9))).isoformat(),"counts":f.classification.value_counts().to_dict(),"formal_figures":0,"family_status":"post-hoc exploratory","policy":"management/FIGURE_SELECTION_POLICY_20261215.md"}
    (OUTPUT/"figure_screen_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))

if __name__=="__main__":
    assert classify(.01,.6,.4,.8)=="STRONG"
    assert classify(.01,.1,.02,.18)=="SIGNIFICANT_SMALL"
    assert classify(.8,.01,-.2,.2)=="BOUNDED_NEAR_ZERO"
    assert classify(.8,.01,-.3,.2)=="INCONCLUSIVE"
    main()
