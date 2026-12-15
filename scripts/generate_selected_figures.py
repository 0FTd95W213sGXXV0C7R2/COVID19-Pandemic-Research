#!/usr/bin/env python3
"""Generate selective, reproducible paper figures from the national monthly master.
Only statistically supported notable associations and well-bounded near-zero results
are plotted. This is exploratory: the source master is currently marked HOLD.
"""
from pathlib import Path
import json, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import pearsonr, spearmanr, t
from statsmodels.stats.multitest import multipletests

ROOT=Path(__file__).resolve().parents[1]
INPUT=ROOT/"data/analysis_ready/CROSS_DOMAIN_NATIONAL_MONTH_MASTER_CANDIDATE_20261215.csv"
OUT=ROOT/"figures/selected_results"
OUT.mkdir(parents=True,exist_ok=True)
ALPHA=.05
MIN_ABS_R=.50
NULL_BOUND=.30
MIN_N=20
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
    if x not in df or y not in df: warnings.warn(f"skip missing columns: {x}, {y}"); continue
    z=df[["month",x,y]].copy()
    z[x]=pd.to_numeric(z[x],errors="coerce"); z[y]=pd.to_numeric(z[y],errors="coerce")
    z=z.dropna().sort_values("month")
    n=len(z)
    if n<MIN_N or z[x].nunique()<2 or z[y].nunique()<2: continue
    pr=pearsonr(z[x],z[y]); sr=spearmanr(z[x],z[y])
    # Fisher-z approximate 95% CI for Pearson r
    r=float(pr.statistic); se=1/np.sqrt(n-3) if n>3 else np.inf
    zr=np.arctanh(np.clip(r,-.999999,.999999))
    ci=(float(np.tanh(zr-1.96*se)),float(np.tanh(zr+1.96*se)))
    rows.append(dict(x=x,y=y,x_label=xlab,y_label=ylab,n=n,pearson=r,p_pearson=float(pr.pvalue),
      spearman=float(sr.statistic),p_spearman=float(sr.pvalue),ci95_low=ci[0],ci95_high=ci[1],
      start=str(z.month.iloc[0]),end=str(z.month.iloc[-1])))
if not rows: raise RuntimeError("No eligible pairs")
res=pd.DataFrame(rows)
res["q_pearson"]=multipletests(res.p_pearson,method="fdr_bh")[1]
res["q_spearman"]=multipletests(res.p_spearman,method="fdr_bh")[1]
# A near-zero result is only described as evidence against a moderate correlation
# when the full 95% CI is inside +/- NULL_BOUND. This is not a proof of zero effect.
res["classification"]="not_selected"
res.loc[(res.q_pearson<ALPHA)&(res.pearson.abs()>=MIN_ABS_R),"classification"]="notable_association"
res.loc[(res.ci95_low>-NULL_BOUND)&(res.ci95_high<NULL_BOUND),"classification"]="bounded_near_zero"
res.to_csv(OUT/"all_tested_pairs.csv",index=False,encoding="utf-8-sig")
selected=res[res.classification!="not_selected"]
for _,row in selected.iterrows():
    z=df[["month",row.x,row.y]].copy()
    z[row.x]=pd.to_numeric(z[row.x],errors="coerce");z[row.y]=pd.to_numeric(z[row.y],errors="coerce")
    z=z.dropna().sort_values("month")
    fig,ax=plt.subplots(figsize=(6.8,5.0))
    ax.scatter(z[row.x],z[row.y],s=30,alpha=.78,edgecolor="white",linewidth=.35)
    if z[row.x].nunique()>1:
        slope,intercept=np.polyfit(z[row.x],z[row.y],1)
        xx=np.linspace(z[row.x].min(),z[row.x].max(),100);ax.plot(xx,slope*xx+intercept,linewidth=1.5)
    ax.set_xlabel(row.x_label);ax.set_ylabel(row.y_label)
    ax.set_title(f"{row.x_label}と{row.y_label}の関連")
    ax.text(.02,.98,f"n={int(row.n)}  Pearson r={row.pearson:.2f}\np={row.p_pearson:.3g}  BH-q={row.q_pearson:.3g}\n95% CI [{row.ci95_low:.2f}, {row.ci95_high:.2f}]",
      transform=ax.transAxes,va="top",ha="left",bbox=dict(boxstyle="round",facecolor="white",alpha=.88))
    ax.grid(alpha=.22);fig.tight_layout()
    name=f"{row.x}__{row.y}"
    fig.savefig(OUT/f"{name}.png",bbox_inches="tight");fig.savefig(OUT/f"{name}.pdf",bbox_inches="tight");plt.close(fig)
meta={"input":str(INPUT.relative_to(ROOT)),"period":[str(df.month.min()),str(df.month.max())],
 "tested_pairs":len(res),"selected_pairs":len(selected),"alpha":ALPHA,"fdr":"Benjamini-Hochberg separately for Pearson and Spearman families",
 "selection":{"notable":"BH-adjusted Pearson q<0.05 and |r|>=0.50","near_zero":"Pearson 95% CI entirely within (-0.30,0.30); descriptive bounded-near-zero, not proof of no effect"},
 "caution":"Input source master is marked HOLD. These results are exploratory and must not be presented as confirmatory paper findings until source QA, time-series autocorrelation/seasonality, pre-specified hypotheses, and robustness checks are completed."}
(OUT/"figure_selection_manifest.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(meta,ensure_ascii=False,indent=2))
