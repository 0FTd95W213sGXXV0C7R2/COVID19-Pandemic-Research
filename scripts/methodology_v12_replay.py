"""Conservative exploratory replay of explicit monthly OLS_HAC routes."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import json
import pandas as pd
import numpy as np
from methodology_v12_primitives import correlation,regression
ROOT=Path(__file__).resolve().parents[1]
def run():
    m=pd.read_csv(ROOT/"data/analysis_items/ANALYSIS_AB_RUN_MANIFEST_51_V3_20261216.csv",dtype=str,keep_default_na=False)
    if m.candidate_id.duplicated().any():
        raise ValueError("Duplicate candidate IDs")
    results=[]
    for a in m.to_dict("records"):
        out={"candidate_id":a["candidate_id"],"adoption":"HOLD","status":"SKIPPED","reason":"","source":a["source_path"]}
        try:
            if a["run_status"] not in {"EXPLORATORY_REPLAY","EXPLORATORY_NEW_CONDITIONAL"} or a["model"]!="OLS_HAC" or a["keys"]!="month":
                raise ValueError("Unsupported route")
            if a["filter_spec"] not in {"","complete_numeric"} or "E00-1" in (a["x"],a["y"]):
                raise ValueError("Explicit filter/reporting regime review required")
            p=(ROOT/a["source_path"]).resolve()
            if not p.is_relative_to(ROOT):
                raise ValueError("Unsafe path")
            x,y=a["x_field"],a["y_field"]
            d=pd.read_csv(p)[["month",x,y]].copy()
            d["month"]=pd.PeriodIndex(d.month,freq="M")
            if d.month.isna().any() or d.month.duplicated().any():
                raise ValueError("Invalid keys")
            d[[x,y]]=d[[x,y]].apply(pd.to_numeric,errors="coerce")
            d=d.replace([np.inf,-np.inf],np.nan).dropna().sort_values("month")
            if len(d)<12 or d.month.tolist()!=list(pd.period_range(d.month.iloc[0],d.month.iloc[-1],freq="M")):
                raise ValueError("Insufficient or noncontiguous months")
            lag=int(np.floor(4*(len(d)/100)**(2/9)))
            fit=regression(d[y],d[[x]],cov_type="HAC",maxlags=lag)
            out.update(status="EXPLORATORY_ONLY",n=len(d),start=str(d.month.iloc[0]),end=str(d.month.iloc[-1]),pearson=correlation(d[x],d[y])["coefficient"],spearman=correlation(d[x],d[y],"spearman")["coefficient"],slope=fit["coefficients"][1],p_unadjusted=fit["p"][1],ci95=fit["ci95"][1],hac_lag=lag,reason="No formal inference; family and sensitivity review pending")
        except (ValueError,KeyError,OSError,TypeError) as e:
            out["reason"]=str(e)
        results.append(out)
    dest=ROOT/"data/analysis_results/methodology_v12_replay"
    dest.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(results).to_csv(dest/"results.csv",index=False)
    summary={"recorded_at_jst":datetime.now(timezone(timedelta(hours=9))).isoformat(),"counts":pd.Series([a["status"] for a in results]).value_counts().to_dict(),"formal_adoption":"NONE"}
    (dest/"summary.json").write_text(json.dumps(summary,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":
    run()
