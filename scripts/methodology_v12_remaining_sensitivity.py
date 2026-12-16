"""Exploratory M07/M09 checks: 9 weekly series, 2 region-time panels. JST audit; HOLD."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import hashlib,json
import numpy as np,pandas as pd,statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from methodology_v12_primitives import twfe
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/"data/analysis_confirmed"
MASTER=ROOT/"data/analysis_ready/CROSS_DOMAIN_PREFECTURE_MONTH_MASTER_CANDIDATE_20261215.csv"
OUT=ROOT/"data/analysis_results/methodology_v12_remaining_sensitivity"
def calc_week(d):
    d=d.sort_values("period").reset_index(drop=True)
    t=pd.to_datetime(d.period,format="%Y-%m-%d")
    if len(d)<30 or not pd.DatetimeIndex(t).equals(pd.date_range(t.iloc[0],t.iloc[-1],freq="W-MON")):
        raise ValueError("Non-contiguous weekly keys")
    x=d.x_value.to_numpy(float);y=d.y_value.to_numpy(float)
    if not np.isfinite(x).all() or not np.isfinite(y).all() or x.std()<1e-12 or y.std()<1e-12:
        raise ValueError("Invalid numeric values")
    x=(x-x.mean())/x.std();y=(y-y.mean())/y.std();w=np.arange(len(d),dtype=float)
    angle=2*np.pi*w/(365.2425/7)
    X=sm.add_constant(pd.DataFrame({"x":x,"trend":w,"sin_annual":np.sin(angle),"cos_annual":np.cos(angle)}))
    if np.linalg.matrix_rank(X)!=X.shape[1]:raise ValueError("Collinear controls")
    z=sm.OLS(y,X).fit(cov_type="HAC",cov_kwds={"maxlags":4})
    ci=z.conf_int(.10).loc["x"];ci95=z.conf_int(.05).loc["x"]
    return {"n":len(d),"first_week":d.period.iloc[0],"last_week":d.period.iloc[-1],
        "beta":float(z.params["x"]),"p":float(z.pvalues["x"]),
        "ci90_low":float(ci.iloc[0]),"ci90_high":float(ci.iloc[1]),
        "ci95_low":float(ci95.iloc[0]),"ci95_high":float(ci95.iloc[1])}
def run():
    obs=pd.read_csv(SRC/"observations.csv",dtype={"candidate_id":str,"period":str,"region_code":str})
    batch=pd.read_csv(SRC/"batch.csv",dtype=str,keep_default_na=False)
    if not len(batch) or batch.candidate_id.duplicated().any() or int(batch["n"].astype(int).sum())!=len(obs):
        raise ValueError("Candidate counts do not reconcile with observations")
    rows=[]
    for record in batch.to_dict("records"):
        cid=record["candidate_id"]
        d=obs[obs.candidate_id==cid].copy()
        if len(d)!=int(record["n"]) or not d.quality.eq("HOLD").all() or d.duplicated(["period","region_code"]).any():
            raise ValueError("Invalid candidate source: "+cid)
        if not d.period.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():continue
        if record["model"]!="OLS_HAC" or d.region_code.nunique()!=1:raise ValueError("Unexpected weekly model")
        dates=pd.to_datetime(d.period,format="%Y-%m-%d")
        if not dates.dt.weekday.eq(0).all():raise ValueError("Week anchor mismatch")
        for window in ("pre_2022_09_26","full_recorded"):
            subset=d.loc[dates<=pd.Timestamp("2022-09-19")] if window.startswith("pre") else d
            row={"candidate_id":cid,"x_id":record["x_id"],"y_id":record["y_id"],
                 "window":window,"status":"EXPLORATORY_HOLD","adoption":"HOLD"}
            row.update(calc_week(subset));rows.append(row)
    weekly=pd.DataFrame(rows)
    if weekly.candidate_id.nunique()!=9 or len(weekly)!=18:raise ValueError("Expected 9 weekly candidates x 2 windows")
    for _,idx in weekly.groupby("window").groups.items():
        weekly.loc[idx,"q_posthoc"]=multipletests(weekly.loc[idx,"p"].to_numpy(),method="fdr_bh")[1]
    weekly["screen"]=np.select([
        (weekly.q_posthoc<.05)&(weekly.beta.abs()>=.50),
        weekly.q_posthoc<.05,
        (weekly.ci90_low>-.30)&(weekly.ci90_high<.30)],
        ["STRONG_EXPLORATORY","SIGNIFICANT_SMALL_EXPLORATORY","BOUNDED_NEAR_ZERO_EXPLORATORY"],
        default="INCONCLUSIVE")
    m=pd.read_csv(MASTER,dtype={"region_code":str,"month":str})
    panels=[]
    for cid,lo,up in (("72","emergency_lower_share","emergency_upper_share"),
                      ("140","priority_lower_share","priority_upper_share")):
        d=obs[obs.candidate_id==cid].copy()
        if len(d)!=1457 or d.region_code.nunique()!=47 or not d.quality.eq("HOLD").all():
            raise ValueError("Panel input mismatch")
        keys=d.merge(m[["region_code","month","death_net_change_per100k","death_status","quality",lo,up]],
                     left_on=["region_code","period"],right_on=["region_code","month"],
                     how="left",validate="one_to_one",indicator=True)
        if not keys._merge.eq("both").all() or (not keys.quality_x.eq("HOLD").all() or not keys.quality_y.eq("HOLD").all()) or not keys.death_status.eq("net_cumulative_change").all():
            raise ValueError("Panel source lineage changed")
        for a,b in ((keys.x_value,keys[lo]),(keys.y_value,keys.death_net_change_per100k)):
            if not np.allclose(a,b,rtol=1e-10,atol=1e-10):raise ValueError("Panel value mismatch")
        if keys[up].lt(keys[lo]).any():raise ValueError("Exposure bounds inverted")
        differences=int((~np.isclose(keys[lo],keys[up])).sum())
        for label,col in (("lower",lo),("upper",up)):
            frame=keys.assign(exposure=keys[col],outcome=keys.y_value)
            result=twfe(frame,"region_code","period","outcome","exposure")
            panels.append({"candidate_id":cid,"bound":label,"n":result["n"],
                "prefectures":result["clusters"],"policy_bound_difference_rows":differences,
                "coefficient":result["coefficients"][1],"p":result["p"][1],
                "ci95_low":result["ci95"][1][0],"ci95_high":result["ci95"][1][1],
                "status":"EXPLORATORY_HOLD","adoption":"HOLD"})
    panel=pd.DataFrame(panels)
    if len(panel)!=4:raise ValueError("Expected 4 TWFE bounds")
    OUT.mkdir(parents=True,exist_ok=True)
    weekly.to_csv(OUT/"weekly_sensitivity.csv",index=False)
    panel.to_csv(OUT/"prefecture_bounds.csv",index=False)
    summary={"recorded_at_jst":datetime.now(timezone(timedelta(hours=9))).isoformat(),
        "weekly_candidates":9,"weekly_model_rows":len(weekly),
        "weekly_screen_counts":weekly.groupby(["window","screen"]).size().rename_axis(["window","screen"]).reset_index(name="count").to_dict("records"),
        "panel_candidates":2,"panel_models":len(panel),
        "panel_bound_difference_rows":panel.groupby("candidate_id").policy_bound_difference_rows.first().to_dict(),
        "input_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [SRC/"observations.csv",SRC/"batch.csv",MASTER]},
        "formal_adoption":"NONE",
        "cautions":["Pre-break weekly window ends 2022-09-19; full period may cross 2022-09-26 reporting change.",
         "Annual Fourier harmonics and trend do not resolve policy endogeneity or confounding.",
         "Reported cumulative monthly death increases are not independently verified death-date mortality.",
         "Post-hoc BH-FDR within each weekly window is exploratory; no prespecified confirmatory inference.",
         "If upper/lower policies are identical on observed-outcome keys, bound sensitivity cannot test ambiguity."]}
    (OUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":run()
