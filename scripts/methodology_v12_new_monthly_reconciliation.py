"""Audit 22 newly confirmed national monthly joined pairs; reanalyse 6 changed/new pairs.

National monthly observations, standardised HAC OLS, monthly differences, and
trend plus calendar-month sensitivity. Research status: exploratory HOLD only.
Never silently overwrite legacy 37-pair results. Recorded timestamps are JST.
"""
from __future__ import annotations
from datetime import datetime,timezone,timedelta
from pathlib import Path
import hashlib,json
import numpy as np,pandas as pd,statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"data/analysis_confirmed"
OUT=ROOT/"data/analysis_results/methodology_v12_new_monthly_reconciliation"
FILES=[
 "national_month_admissions_pair_join_20261216",
 "national_month_epi_outcome_join_20261216",
 "national_month_outpatient_pair_join_20261216",
 "national_month_remaining_five_pair_join_20261216"
]
CORRECTIONS={"448","498"}
NEW={"215","392","442","492"}
EXPECTED={ "national_month_admissions_pair_join_20261216":5,
 "national_month_epi_outcome_join_20261216":8,
 "national_month_outpatient_pair_join_20261216":4,
 "national_month_remaining_five_pair_join_20261216":5}
JST=timezone(timedelta(hours=9))
def now():return datetime.now(JST).isoformat()

def estimate(d,adjusted):
    d=d.sort_values("month").reset_index(drop=True)
    x=d.x_value.to_numpy(float);y=d.y_value.to_numpy(float)
    if len(d)<24 or not np.isfinite(x).all() or not np.isfinite(y).all() or x.std()<1e-12 or y.std()<1e-12:
        raise ValueError("Inadequate finite observations or constant variable")
    z=(x-x.mean())/x.std(); yy=(y-y.mean())/y.std()
    X=pd.DataFrame({"exposure":z})
    if adjusted:
        dates=pd.PeriodIndex(d.month,freq="M")
        X["linear_trend"]=np.array([p.year*12+p.month for p in dates],float)-(dates[0].year*12+dates[0].month)
        dummy=pd.get_dummies(pd.Series(dates.month),prefix="month",drop_first=True,dtype=float)
        X=pd.concat([X,dummy],axis=1)
    X=sm.add_constant(X)
    if np.linalg.matrix_rank(X.to_numpy(float))<X.shape[1] or len(d)-X.shape[1]<10:
        raise ValueError("Non-identifiable model or insufficient residual df")
    fit=sm.OLS(yy,X).fit(cov_type="HAC",cov_kwds={"maxlags":3})
    ci95=fit.conf_int(alpha=.05).loc["exposure"]
    ci90=fit.conf_int(alpha=.10).loc["exposure"]
    return {"n":len(d),"beta_std":float(fit.params["exposure"]),
        "p_hac":float(fit.pvalues["exposure"]),
        "ci95_lower":float(ci95.iloc[0]),"ci95_upper":float(ci95.iloc[1]),
        "ci90_lower":float(ci90.iloc[0]),"ci90_upper":float(ci90.iloc[1]),
        "pearson":float(np.corrcoef(x,y)[0,1]),
        "spearman":float(pd.Series(x).corr(pd.Series(y),method="spearman"))}

def run():
    source_sha={};frames=[];counts={}
    for basename in FILES:
        path=SRC/(basename+".csv");qa_path=SRC/(basename+"_qa.json")
        raw=pd.read_csv(path,dtype={"candidate_id":str,"month":str,"x_id":str,"y_id":str,"quality":str})
        qa=json.loads(qa_path.read_text(encoding="utf-8"))
        required={"candidate_id","month","x_id","y_id","x_value","y_value","quality"}
        if not required.issubset(raw.columns):raise ValueError("Unexpected source schema: "+basename)
        if not raw.quality.eq("HOLD").all() or raw.duplicated(["candidate_id","month"]).any():
            raise ValueError("Source quality/duplicate issue: "+basename)
        if raw[["x_value","y_value"]].isna().any().any():raise ValueError("Empty numerics in "+basename)
        expected={str(k):(int(v["n"]) if isinstance(v,dict) else int(v)) for k,v in qa["counts"].items()}
        actual={str(k):int(v) for k,v in raw.groupby("candidate_id").size().items()}
        if expected!=actual or len(expected)!=EXPECTED[basename]:
            raise ValueError("Counts mismatch for "+basename)
        raw["_file"]=basename;frames.append(raw);counts[basename]=actual
        source_sha[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
        source_sha[str(qa_path.relative_to(ROOT))]=hashlib.sha256(qa_path.read_bytes()).hexdigest()
    d=pd.concat(frames,ignore_index=True)
    if d.candidate_id.nunique()!=22 or len(d)!=659 or d.duplicated(["candidate_id","month"]).any():
        raise ValueError("Expected 22 unique candidates and 659 cells; inventory changed")
    obs_path=SRC/"observations.csv";old=pd.read_csv(obs_path,dtype={"candidate_id":str,"period":str,"region_code":str})
    source_sha[str(obs_path.relative_to(ROOT))]=hashlib.sha256(obs_path.read_bytes()).hexdigest()
    old=old[old.region_code=="00000"].copy()
    old=old.rename(columns={"period":"month"})[["candidate_id","month","x_value","y_value"]]
    if old.duplicated(["candidate_id","month"]).any():raise ValueError("Old observations have duplicate candidate/month")
    joined=d.merge(old,on=["candidate_id","month"],how="left",suffixes=("_new","_old"),
                   validate="one_to_one",indicator=True)
    joined["x_same"]=joined._merge.eq("both")&np.isclose(joined.x_value_new,joined.x_value_old,rtol=1e-10,atol=1e-8)
    joined["y_same"]=joined._merge.eq("both")&np.isclose(joined.y_value_new,joined.y_value_old,rtol=1e-10,atol=1e-8)
    audit=[]
    for cid,sub in joined.groupby("candidate_id"):
        same=sub._merge.eq("both")
        xd=int((same&~sub.x_same).sum());yd=int((same&~sub.y_same).sum());missing=int((~same).sum())
        if cid in CORRECTIONS:
            if len(sub)!=27 or xd!=0 or yd not in (0,27) or missing!=0:
                raise ValueError("Corrected all-cause reconciliation changed unexpectedly: "+cid)
            status=("CORRECTED_ALLCAUSE_ALREADY_APPLIED" if yd==0
                    else "CORRECTED_ALLCAUSE_REANALYSE")
        elif cid in NEW:
            if missing!=len(sub):raise ValueError("Unexpected preexisting new outpatient candidate: "+cid)
            status="NEW_MONTHLY_OUTPATIENT_REANALYSE"
        else:
            if xd or yd or missing:raise ValueError("Unexpected source mismatch: "+cid)
            status="RECONCILED_NO_NEW_INFERENCE"
        dates=pd.PeriodIndex(sub.month,freq="M").sort_values()
        if not dates.equals(pd.period_range(dates.min(),dates.max(),freq="M")):
            raise ValueError("Month gaps: "+cid)
        if sub.x_id.nunique()!=1 or sub.y_id.nunique()!=1:raise ValueError("Mixed indicator IDs")
        if (sub.x_id.iloc[0].startswith("E00-")) and dates.max()>=pd.Period("2022-09","M"):
            raise ValueError("Epidemiology case-definition break: "+cid)
        audit.append({"candidate_id":cid,"source_file":sub._file.iloc[0],
            "x_id":sub.x_id.iloc[0],"y_id":sub.y_id.iloc[0],"n":len(sub),
            "matched_old":int(same.sum()),"old_missing":missing,
            "x_mismatches":xd,"y_mismatches":yd,
            "start":str(dates.min()),"end":str(dates.max()),
            "action":status,"quality":"EXPLORATORY_HOLD","adoption":"HOLD"})
    models=[]
    for cid in sorted(CORRECTIONS|NEW,key=int):
        group=d.loc[d.candidate_id==cid].sort_values("month").copy()
        for difference in (False,True):
            use=group.copy()
            if difference:
                use[["x_value","y_value"]]=use[["x_value","y_value"]].diff()
                use=use.iloc[1:].copy()
            for adjusted in (False,True):
                row={"candidate_id":cid,"x_id":use.x_id.iloc[0],"y_id":use.y_id.iloc[0],
                     "source_file":use._file.iloc[0],
                     "model":"MONTHLY_DIFFERENCE" if difference else "MONTHLY_LEVEL",
                     "controls":"linear_trend_month_fe" if adjusted else "unadjusted",
                     "start":use.month.min(),"end":use.month.max(),
                     "status":"EXPLORATORY_HOLD","adoption":"HOLD"}
                try:row.update(estimate(use,adjusted))
                except (ValueError,TypeError,np.linalg.LinAlgError) as exc:
                    row.update({"status":"UNESTIMABLE_HOLD","reason":str(exc),
                                "n":len(use),"p_hac":np.nan,"beta_std":np.nan})
                models.append(row)
    m=pd.DataFrame(models)
    if len(m)!=24:raise ValueError("Expected 6 candidates times 4 model variants")
    for (_,controls),ids in m.groupby(["model","controls"]).groups.items():
        p=m.loc[ids,"p_hac"].astype(float).fillna(1).to_numpy()
        m.loc[ids,"q_posthoc"]=multipletests(p,method="fdr_bh")[1]
    m["classification"]=np.select([
       (m.q_posthoc<.05)&(m.beta_std.abs()>=.5),m.q_posthoc<.05,
       (m.ci90_lower>-.30)&(m.ci90_upper<.30)],
       ["STRONG_EXPLORATORY","SIGNIFICANT_SMALL_EXPLORATORY",
        "BOUNDED_NEAR_ZERO_EXPLORATORY"],default="INCONCLUSIVE")
    OUT.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(audit).to_csv(OUT/"source_reconciliation_22.csv",index=False)
    m.to_csv(OUT/"corrected_and_new_6_sensitivity.csv",index=False)
    summ={"recorded_at_jst":now(),"candidate_count":22,"source_rows":len(d),
          "reanalysed_candidates":sorted(CORRECTIONS|NEW,key=int),
          "reanalysis_models":len(m),
          "status_counts":pd.DataFrame(audit).action.value_counts().to_dict(),
          "initial_allcause_mismatch_cells":int(sum(x["y_mismatches"] for x in audit)),
          "input_sha256":source_sha,
          "model_status_counts":m.status.value_counts().to_dict(),
          "classification_counts":m.groupby(["model","controls","classification"]).size().rename_axis(["model","controls","classification"]).reset_index(name="count").to_dict("records"),
          "formal_adoption":"NONE",
          "warnings":["Existing 448 and 498 all-cause results used erroneous outcome values. Superseded, not formally valid.",
             "New monthly outpatient data from national transcription has source QA HOLD.",
             "All-cause mortality in corrected epi source uses a separate mortality join; original source still needs independent QA.",
             "Reported COVID deaths may be component of all-cause deaths; never interpret as independent effect.",
             "Nominal sales and policy endogeneity remain unadjusted where relevant.",
             "Monthly trend/seasonal controls and post-hoc BH are exploratory; no preregistered tests.",
             "No causal interpretation or formal publication approval."]}
    (OUT/"summary.json").write_text(json.dumps(summ,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summ,ensure_ascii=False))
if __name__=="__main__":run()
