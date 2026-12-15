"""Exploratory two-way fixed-effects panel models.
Outcome is the recorded monthly net change in cumulative COVID-19 deaths per 100k,
not an independently validated death-incidence series. Source master is HOLD.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"data/analysis_ready/CROSS_DOMAIN_PREFECTURE_MONTH_MASTER_CANDIDATE_20261215.csv"
OUT=ROOT/"data/analysis_results/prefecture_twfe"
OUT.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(SRC,dtype={"region_code":str})
df["month"]=df["month"].astype(str)
df["y"]=pd.to_numeric(df["death_net_change_per100k"],errors="coerce")
for c in ["emergency_lower_share","emergency_upper_share","priority_lower_share","priority_upper_share"]:
    df[c]=pd.to_numeric(df[c],errors="coerce")
df=df.sort_values(["region_code","month"])
rows=[]
# Check whether lower/upper policy-duration uncertainty is represented among rows
# with an observed outcome. This prevents reporting artificial sensitivity tests.
complete=df.dropna(subset=["y"])
boundary_all=(df["emergency_lower_share"]-df["emergency_upper_share"]).abs()>1e-12
boundary_complete=(complete["emergency_lower_share"]-complete["emergency_upper_share"]).abs()>1e-12
boundary_audit={"all_rows_with_lower_upper_difference":int(boundary_all.sum()),
 "outcome_observed_rows_with_lower_upper_difference":int(boundary_complete.sum()),
 "outcome_missing_rows_with_lower_upper_difference":int(boundary_all.sum()-boundary_complete.sum())}
for lag in [0,1]:
    d=df.copy()
    if lag:
        d["policy_lower"]=d.groupby("region_code")["emergency_lower_share"].shift(lag)
        d["policy_upper"]=d.groupby("region_code")["emergency_upper_share"].shift(lag)
    else:
        d["policy_lower"]=d["emergency_lower_share"]
        d["policy_upper"]=d["emergency_upper_share"]
    for bound,col in [("lower","policy_lower"),("upper","policy_upper")]:
        z=d[["region_code","month","y",col]].dropna().copy()
        if z.region_code.nunique()<30 or z.month.nunique()<12: continue
        z["y_std"]=(z.y-z.y.mean())/z.y.std(ddof=1)
        z["policy_std"]=(z[col]-z[col].mean())/z[col].std(ddof=1)
        reg=pd.get_dummies(z.region_code,prefix="region",drop_first=True,dtype=float)
        mon=pd.get_dummies(z.month,prefix="month",drop_first=True,dtype=float)
        X=pd.concat([pd.Series(1.0,index=z.index,name="const"),z["policy_std"],reg,mon],axis=1)
        fit=sm.OLS(z.y_std,X).fit(cov_type="cluster",cov_kwds={"groups":z.region_code,"use_correction":True})
        ci=fit.conf_int().loc["policy_std"].tolist()
        rows.append({"model":"two_way_fixed_effects","policy":"emergency_declaration_share",
          "bound":bound,"lag_months":lag,"n":len(z),"prefectures":z.region_code.nunique(),
          "months":z.month.nunique(),"standardized_beta":float(fit.params["policy_std"]),
          "cluster_robust_se":float(fit.bse["policy_std"]),"p_value":float(fit.pvalues["policy_std"]),
          "ci95_low":float(ci[0]),"ci95_high":float(ci[1]),
          "controls":"prefecture_fixed_effects+month_fixed_effects",
          "covariance":"standard_errors_clustered_by_prefecture"})
if not rows: raise RuntimeError("No panel models estimated")
res=pd.DataFrame(rows)
res.to_csv(OUT/"twfe_results.csv",index=False,encoding="utf-8-sig")
meta={"source":str(SRC.relative_to(ROOT)),"source_quality":"HOLD",
 "period":["2020-01","2022-12"],"source_rows":len(df),
 "complete_outcome_rows":int(df.y.notna().sum()),"prefectures":int(df.region_code.nunique()),
 "models":len(res),"policy_bound_overlap_audit":boundary_audit,"recorded_outcome":"monthly net change in cumulative death count per 100,000 as supplied in source; not independently validated as monthly incident deaths",
 "method":"Two-way fixed-effects OLS with prefecture and month indicators; standard errors clustered by prefecture; contemporaneous and one-month lagged emergency-declaration share; lower/upper policy-duration bounds reported separately.",
 "limitations":["Source master marked HOLD; results exploratory only.",
 "235 region-month outcome cells are missing; balanced complete-case panel has 31 months per prefecture.",
 "The outcome definition requires validation against original mortality source before substantive interpretation.",
 "Policy duration lower/upper bounds encode interval uncertainty and are estimated separately, not averaged.",
 "Time-varying confounders and policy endogeneity are not controlled; association is not causation.",
 "Only 47 prefecture clusters; cluster-robust inference should be treated cautiously.",
 "The 2022-09-26 change concerns case notification scope; no case-count series is used here."]}
# Coefficient plot: show estimates and 95% cluster-robust confidence intervals.
fig,ax=plt.subplots(figsize=(8,4.8))
labels=[f'{r["bound"]}, lag {r["lag_months"]} month(s)' for _,r in res.iterrows()]
yy=np.arange(len(res))
ax.errorbar(res["standardized_beta"],yy,
 xerr=[res["standardized_beta"]-res["ci95_low"],res["ci95_high"]-res["standardized_beta"]],
 fmt="o",capsize=3)
ax.axvline(0,linewidth=1,linestyle="--")
ax.set_yticks(yy,labels); ax.set_xlabel("Standardized coefficient (95% cluster-robust CI)")
ax.set_title("Emergency declaration share and recorded death-related outcome\nExploratory two-way fixed-effects estimates")
ax.grid(axis="x",alpha=.25); fig.tight_layout()
fig.savefig(OUT/"twfe_coefficient_plot.png",dpi=400,bbox_inches="tight")
fig.savefig(OUT/"twfe_coefficient_plot.pdf",bbox_inches="tight")
plt.close(fig)
(OUT/"manifest.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"metadata":meta,"results":rows},ensure_ascii=False,indent=2))
