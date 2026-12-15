#!/usr/bin/env python3
"""Selective paper-figure screening with HAC-robust regression for monthly data.
Artifact publishing uses a rebase-before-push workflow to tolerate concurrent commits.
The source master is HOLD: outputs are exploratory and not confirmatory evidence.
"""
from pathlib import Path
import json, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
from scipy.stats import spearmanr
from statsmodels.stats.multitest import multipletests

ROOT=Path(__file__).resolve().parents[1]
INPUT=ROOT/"data/analysis_ready/CROSS_DOMAIN_NATIONAL_MONTH_MASTER_CANDIDATE_20261215.csv"
OUT=ROOT/"figures/selected_results"
OUT.mkdir(parents=True,exist_ok=True)
ALPHA=.05
MIN_ABS_BETA=.50
EQUIV_BOUND=.30
MIN_N=20
HAC_LAGS=3
PAIRS=[
 ("stringency_mean","unemployment_rate_pct","政策厳格度","完全失業率"),
 ("stringency_mean","npa_suicide_count","政策厳格度","自殺死亡数"),
 ("stringency_mean","real_wage_index","政策厳格度","実質賃金指数"),
 ("school_code3_days","unemployment_rate_pct","学校閉鎖日数","完全失業率"),
 ("school_code3_days","npa_suicide_count","学校閉鎖日数","自殺死亡数"),
 ("school_code3_days","real_wage_index","学校閉鎖日数","実質賃金指数"),
 ("stayhome_code1_days","unemployment_rate_pct","外出自粛日数","完全失業率"),
 ("stayhome_code1_days","npa_suicide_count","外出自粛日数","自殺死亡数"),
 ("stayhome_code1_days","real_wage_index","外出自粛日数","実質賃金指数"),
]
plt.rcParams.update({"font.family":"sans-serif","font.sans-serif":["Noto Sans CJK JP","IPAexGothic","DejaVu Sans"],"axes.unicode_minus":False,"figure.dpi":140,"savefig.dpi":400,"font.size":10})
df=pd.read_csv(INPUT)
if "month" not in df: raise ValueError("month column missing")
rows=[]
for x,y,xlab,ylab in PAIRS:
    if x not in df or y not in df:
        warnings.warn(f"skip missing columns: {x}, {y}"); continue
    z=df[["month",x,y]].copy()
    z[x]=pd.to_numeric(z[x],errors="coerce"); z[y]=pd.to_numeric(z[y],errors="coerce")
    z=z.dropna().sort_values("month")
    n=len(z)
    if n<MIN_N or z[x].nunique()<2 or z[y].nunique()<2: continue
    # Standardize both variables; HAC slope is a standardized association measure.
    sx=z[x].std(ddof=1); sy=z[y].std(ddof=1)
    zx=(z[x]-z[x].mean())/sx; zy=(z[y]-z[y].mean())/sy
    fit=sm.OLS(zy,sm.add_constant(zx)).fit(cov_type="HAC",cov_kwds={"maxlags":min(HAC_LAGS,n-2)})
    beta=float(fit.params.iloc[1]); p_hac=float(fit.pvalues.iloc[1])
    ci90=fit.conf_int(alpha=.10).iloc[1].tolist()
    ci95=fit.conf_int(alpha=.05).iloc[1].tolist()
    sr=spearmanr(z[x],z[y])
    rows.append(dict(x=x,y=y,x_label=xlab,y_label=ylab,n=n,pearson=float(np.corrcoef(z[x],z[y])[0,1]),
      spearman=float(sr.statistic),hac_standardized_beta=beta,p_hac=p_hac,
      ci90_low=float(ci90[0]),ci90_high=float(ci90[1]),ci95_low=float(ci95[0]),ci95_high=float(ci95[1]),
      start=str(z.month.iloc[0]),end=str(z.month.iloc[-1])))
if not rows: raise RuntimeError("No eligible pairs")
res=pd.DataFrame(rows)
res["q_hac"]=multipletests(res.p_hac,method="fdr_bh")[1]
res["classification"]="not_selected"
res.loc[(res.q_hac<ALPHA)&(res.hac_standardized_beta.abs()>=MIN_ABS_BETA),"classification"]="notable_association"
# Equivalence-style screen: 90% HAC CI must lie wholly within predeclared +/-0.30.
# This is evidence against effects larger than the bound, not proof of exactly zero.
res.loc[(res.ci90_low>-EQUIV_BOUND)&(res.ci90_high<EQUIV_BOUND),"classification"]="bounded_near_zero"
# Sensitivity model: predictor + linear time trend + calendar-month fixed effects.
# With only 36 months and 12 seasonal indicators, this is exploratory and low-powered.
sens=[]
for x,y,xlab,ylab in PAIRS:
    z=df[["month",x,y]].copy()
    z[x]=pd.to_numeric(z[x],errors="coerce"); z[y]=pd.to_numeric(z[y],errors="coerce")
    z=z.dropna().sort_values("month").copy()
    n=len(z)
    if n<24 or z[x].nunique()<2 or z[y].nunique()<2: continue
    z["time_index"]=np.arange(n,dtype=float)
    z["calendar_month"]=pd.to_datetime(z["month"]+"-01").dt.month.astype(str)
    zx=(z[x]-z[x].mean())/z[x].std(ddof=1)
    zy=(z[y]-z[y].mean())/z[y].std(ddof=1)
    season=pd.get_dummies(z["calendar_month"],drop_first=True,dtype=float)
    design=pd.concat([pd.Series(1.0,index=z.index,name="const"),zx.rename("predictor"),z["time_index"],season.set_index(z.index)],axis=1)
    fit=sm.OLS(zy,design).fit(cov_type="HAC",cov_kwds={"maxlags":min(HAC_LAGS,n-2)})
    ci=fit.conf_int(alpha=.05).loc["predictor"].tolist()
    sens.append(dict(x=x,y=y,n=n,standardized_beta=float(fit.params["predictor"]),
      p_hac=float(fit.pvalues["predictor"]),ci95_low=float(ci[0]),ci95_high=float(ci[1]),
      controls="linear_time_trend+calendar_month_fixed_effects"))
if sens:
    s=pd.DataFrame(sens)
    s["q_hac_bh"]=multipletests(s.p_hac,method="fdr_bh")[1]
    s.to_csv(OUT/"trend_seasonality_sensitivity.csv",index=False,encoding="utf-8-sig")

res.to_csv(OUT/"all_tested_pairs.csv",index=False,encoding="utf-8-sig")
selected=res[res.classification.isin(["notable_association","statistically_significant_small_association","bounded_near_zero"])]
for _,row in selected.iterrows():
    z=df[["month",row.x,row.y]].copy()
    z[row.x]=pd.to_numeric(z[row.x],errors="coerce"); z[row.y]=pd.to_numeric(z[row.y],errors="coerce")
    z=z.dropna().sort_values("month")
    fig,ax=plt.subplots(figsize=(6.8,5.0))
    ax.scatter(z[row.x],z[row.y],s=30,alpha=.78,edgecolor="white",linewidth=.35)
    slope,intercept=np.polyfit(z[row.x],z[row.y],1)
    xx=np.linspace(z[row.x].min(),z[row.x].max(),100)
    ax.plot(xx,slope*xx+intercept,linewidth=1.5)
    ax.set_xlabel(row.x_label); ax.set_ylabel(row.y_label)
    ax.set_title(f"{row.x_label}と{row.y_label}の関連（探索的）")
    ax.text(.02,.98,f"n={int(row.n)}  標準化係数={row.hac_standardized_beta:.2f}\nHAC p={row.p_hac:.3g}  BH-q={row.q_hac:.3g}\n95% CI [{row.ci95_low:.2f}, {row.ci95_high:.2f}]",
      transform=ax.transAxes,va="top",ha="left",bbox=dict(boxstyle="round",facecolor="white",alpha=.88))
    ax.grid(alpha=.22); fig.tight_layout()
    name=f"{row.x}__{row.y}"
    fig.savefig(OUT/f"{name}.png",bbox_inches="tight"); fig.savefig(OUT/f"{name}.pdf",bbox_inches="tight")
    plt.close(fig)
meta={"input":str(INPUT.relative_to(ROOT)),"period":[str(df.month.min()),str(df.month.max())],
 "tested_pairs":len(res),"selected_pairs":len(selected),"trend_seasonality_sensitivity_models":len(sens),"alpha":ALPHA,
 "inference":"OLS with Newey-West/HAC heteroskedasticity-and-autocorrelation-consistent standard errors; maxlags=3 months; BH-FDR across tested pairs",
 "selection":{"notable":"BH-adjusted HAC q<0.05 and absolute standardized beta>=0.50",
 "statistically_significant_small_association":"BH-adjusted HAC q<0.05 and absolute standardized beta<0.50; report as small association, never as null",
 "bounded_near_zero":"BH-adjusted HAC q>=0.05 and 90% HAC CI wholly within (-0.30,+0.30); evidence against effects beyond the bound, not proof of zero"},
 "limitations":["Only nine preselected pairs are screened; multiplicity family must be expanded if more tests are performed.",
 "The separate trend+calendar-month fixed-effects sensitivity model is exploratory; with 36 observations it has limited degrees of freedom and low power. HAC with 36 monthly observations and 3 lags does not remove policy endogeneity or omitted confounding.",
 "No causal interpretation; policy endogeneity and omitted confounding remain.",
 "Spearman coefficient is descriptive; its conventional p-value is intentionally not used.",
 "Input source master remains HOLD; no confirmatory/paper-ready claim is permitted."]}
(OUT/"figure_selection_manifest.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(meta,ensure_ascii=False,indent=2))
