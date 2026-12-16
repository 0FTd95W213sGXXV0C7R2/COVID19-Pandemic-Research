"""M01-M04/M07 exploratory industry bankruptcy audit: no pseudoreplication.

The national epidemiological exposure is duplicated across 10 industries in each
month, so regression is performed exclusively on national monthly sums (19/23
independent months), never on the 610 repeated rows. Source QA remains HOLD.
All analysis records are timestamped in JST.
"""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

ROOT=Path(__file__).resolve().parents[1]
IN=ROOT/"data/analysis_confirmed/national_month_industry_bankruptcy_join_20261216.csv"
QA=ROOT/"data/analysis_confirmed/national_month_industry_bankruptcy_join_20261216_qa.json"
ORIGIN=ROOT/"data/curated/research_candidates/CODEX_C04_TSR_CALENDAR_BRIDGE_HOLD_20261211.csv"
OUT=ROOT/"data/analysis_results/methodology_v12_bankruptcy_industry"
JST=timezone(timedelta(hours=9))
IDS={"429":("E00-1","C04-4",23),"479":("E00-7","C04-4",19),"529":("E00-8","C04-4",19)}

def model(d:pd.DataFrame,delta:bool,trend:bool,exclude_month:str|None=None):
    d=d.sort_values("month").copy()
    if delta:
        d[["x_value","y_total"]]=d[["x_value","y_total"]].diff()
        d=d.iloc[1:].copy()
    # Remove a DIFFERENCED month only after computing changes on the intact
    # original series. Otherwise the differenced gap would span two months.
    if exclude_month is not None:
        if exclude_month not in set(d.month):
            raise ValueError("Omitted month absent from eligible month set")
        d=d.loc[d.month!=exclude_month].copy()
    x=d.x_value.to_numpy(float)
    y=d.y_total.to_numpy(float)
    if len(d)<15 or not np.isfinite(x).all() or not np.isfinite(y).all() or x.std()<1e-12 or y.std()<1e-12:
        raise ValueError("Insufficient variation or observations")
    x=(x-x.mean())/x.std()
    y=(y-y.mean())/y.std()
    X=pd.DataFrame({"exposure":x})
    if trend:
        dates=pd.PeriodIndex(d.month,freq="M")
        X["linear_trend"]=np.array([a.year*12+a.month for a in dates],float)-(dates[0].year*12+dates[0].month)
    X=sm.add_constant(X,has_constant="add")
    if np.linalg.matrix_rank(X)!=X.shape[1] or len(d)-X.shape[1]<12:
        raise ValueError("Insufficient regression residual degrees of freedom")
    fit=sm.OLS(y,X).fit(cov_type="HAC",cov_kwds={"maxlags":2})
    ci95=fit.conf_int(alpha=.05).loc["exposure"]
    ci90=fit.conf_int(alpha=.10).loc["exposure"]
    return {"n":len(d),"start":d.month.min(),"end":d.month.max(),
        "coefficient_std":float(fit.params["exposure"]),
        "p_hac_exploratory":float(fit.pvalues["exposure"]),
        "ci95_low":float(ci95.iloc[0]),"ci95_high":float(ci95.iloc[1]),
        "ci90_low":float(ci90.iloc[0]),"ci90_high":float(ci90.iloc[1]),
        "pearson":float(np.corrcoef(x,y)[0,1]),
        "spearman":float(pd.Series(x).corr(pd.Series(y),method="spearman"))}

def run():
    qa=json.loads(QA.read_text(encoding="utf-8"))
    data=pd.read_csv(IN,dtype={"candidate_id":str,"month":str,"industry":str,
                               "x_id":str,"y_id":str,"quality":str},keep_default_na=False)
    origin=pd.read_csv(ORIGIN,dtype={"period":str,"industry":str,"quality":str})
    required={"candidate_id","month","industry","x_id","y_id","x_value","y_value","quality"}
    if not required.issubset(data.columns) or not {"period","industry","count_candidate"}.issubset(origin.columns):
        raise ValueError("Source columns are inconsistent")
    if len(data)!=610 or data.candidate_id.nunique()!=3:
        raise ValueError("Inventory changed; stop before inference")
    if not data.quality.eq("HOLD").all() or not origin.quality.eq("HOLD").all():
        raise ValueError("Source quality unexpected")
    if data.duplicated(["candidate_id","month","industry"]).any() or origin.duplicated(["period","industry"]).any():
        raise ValueError("Duplicate month/industry source rows")
    if data[["month","industry"]].eq("").any().any():
        raise ValueError("Empty temporal or industry keys")
    merged=data.merge(origin[["period","industry","count_candidate"]],how="left",
                      left_on=["month","industry"],right_on=["period","industry"],
                      validate="many_to_one",indicator=True)
    if not merged._merge.eq("both").all() or not np.allclose(
        merged.y_value.to_numpy(float),merged.count_candidate.to_numpy(float),atol=0,rtol=0):
        raise ValueError("Industry counts disagree with original TSR transcription")
    if not (data.y_value.ge(0).all() and np.isfinite(data.x_value).all() and np.isfinite(data.y_value).all()):
        raise ValueError("Negative or nonfinite observations")
    expected={str(k):int(v) for k,v in qa["counts"].items()}
    if expected!={cid:n*10 for cid,(_,_,n) in IDS.items()}:
        raise ValueError("QA expected rows changed")
    if set(data.candidate_id)!=set(IDS):
        raise ValueError("Unknown candidate IDs")
    if data.industry.nunique()!=10:
        raise ValueError("Missing industry category")
    exposures=data.groupby(["candidate_id","month"]).x_value.agg(["nunique","first"])
    if exposures["nunique"].ne(1).any():
        raise ValueError("National x is not identical across industries by month")
    totals=[]
    for cid,(xid,yid,nmonths) in IDS.items():
        frame=data.loc[data.candidate_id==cid].copy()
        if (len(frame)!=nmonths*10 or frame.month.nunique()!=nmonths or
            not frame.x_id.eq(xid).all() or not frame.y_id.eq(yid).all()):
            raise ValueError("Per-candidate structure mismatch "+cid)
        if frame.groupby("month").industry.nunique().ne(10).any():
            raise ValueError("Incomplete industry month: "+cid)
        dates=pd.PeriodIndex(sorted(frame.month.unique()),freq="M")
        if not dates.equals(pd.period_range(dates.min(),dates.max(),freq="M")):
            raise ValueError("Missing monthly sequence "+cid)
        agg=frame.groupby("month",as_index=False).agg(
            x_value=("x_value","first"),y_total=("y_value","sum"),
            categories=("industry","nunique"),repeated_x_rows=("x_value","size"))
        agg["candidate_id"]=cid
        agg["x_id"]=xid
        agg["y_id"]=yid
        agg["quality"]="DESCRIPTIVE_HOLD"
        totals.append(agg)
    total=pd.concat(totals,ignore_index=True)
    # All candidate national bankruptcy monthly sums must be the same on overlap.
    wide=total.pivot(index="month",columns="candidate_id",values="y_total")
    for left,right in (("429","479"),("429","529"),("479","529")):
        pair=wide[[left,right]].dropna()
        if len(pair)<19 or not np.array_equal(pair[left].to_numpy(),pair[right].to_numpy()):
            raise ValueError("Identical national bankruptcy totals differ across candidate join")
    stats=[]
    for cid in IDS:
        d=total[total.candidate_id==cid].sort_values("month")
        vals=d.y_total
        stats.append({"candidate_id":cid,"months":len(d),"from":d.month.min(),"to":d.month.max(),
                      "sum_count":int(vals.sum()),"mean_monthly_count":float(vals.mean()),
                      "median_monthly_count":float(vals.median()),"min_monthly_count":int(vals.min()),
                      "max_monthly_count":int(vals.max()),"units":"TSR bankruptcies count, debt >=10 million JPY",
                      "status":"DESCRIPTIVE_HOLD"})
    industry=data.groupby(["candidate_id","industry"],as_index=False).agg(
        months=("month","nunique"),cases_total=("y_value","sum"),
        mean_cases_month=("y_value","mean"),median_cases_month=("y_value","median"),
        min_cases_month=("y_value","min"),max_cases_month=("y_value","max"))
    industry["quality"]="DESCRIPTIVE_HOLD"
    # Year-on-year descriptives compare identical calendar months (2021 minus 2020).
    yoy=[]
    for cid in IDS:
        data0=total[total.candidate_id==cid].copy()
        pv=data0.assign(year=data0.month.str[:4],mon=data0.month.str[5:7]).pivot(
            index="mon",columns="year",values="y_total").dropna(subset=["2020","2021"])
        for mon,row in pv.iterrows():
            yoy.append({"candidate_id":cid,"calendar_month":mon,
                        "count_2020":int(row["2020"]),"count_2021":int(row["2021"]),
                        "difference_2021_minus_2020":int(row["2021"]-row["2020"]),
                        "pct_change_2021_vs_2020":float(100*(row["2021"]-row["2020"])/row["2020"]) if row["2020"] else np.nan,
                        "status":"DESCRIPTIVE_HOLD"})
    regressions=[]
    for cid in IDS:
        d=total[total.candidate_id==cid].copy()
        for delta in (False,True):
            for trend in (False,True):
                rec={"candidate_id":cid,"x_id":IDS[cid][0],"y_id":"C04-4",
                     "spec":"MONTHLY_CHANGE" if delta else "MONTHLY_LEVEL",
                     "adjustment":"linear_trend" if trend else "unadjusted",
                     "status":"EXPLORATORY_HOLD","adoption":"HOLD"}
                try:rec.update(model(d,delta,trend))
                except (ValueError,TypeError,np.linalg.LinAlgError) as e:
                    rec.update({"status":"UNESTIMABLE_HOLD","reason":str(e),
                                "p_hac_exploratory":np.nan,"coefficient_std":np.nan})
                regressions.append(rec)
    fits=pd.DataFrame(regressions)
    for (_,adjustment),idx in fits.groupby(["spec","adjustment"]).groups.items():
        vals=fits.loc[idx,"p_hac_exploratory"].astype(float).fillna(1)
        fits.loc[idx,"q_posthoc"]=multipletests(vals.to_numpy(),method="fdr_bh")[1]
    fits["classification"]=np.select([
        (fits.q_posthoc<.05)&(fits.coefficient_std.abs()>=.5),
        fits.q_posthoc<.05,
        (fits.ci90_low>-.3)&(fits.ci90_high<.3)],
        ["STRONG_EXPLORATORY","SIGNIFICANT_SMALL_EXPLORATORY","BOUNDED_NEAR_ZERO_EXPLORATORY"],
        default="INCONCLUSIVE")
    loo=[]
    for cid in IDS:
        series=total.loc[total.candidate_id==cid].copy()
        for delta in (False,True):
            clean=series.sort_values("month")
            eligible=clean.month.iloc[1:].tolist() if delta else clean.month.tolist()
            base=model(series,delta,True)
            for month in eligible:
                row={"candidate_id":cid,
                     "spec":"MONTHLY_CHANGE" if delta else "MONTHLY_LEVEL",
                     "omitted_month":month,
                     "baseline_beta_std":base["coefficient_std"],
                     "status":"EXPLORATORY_HOLD"}
                try:
                    check=model(series,delta,True,exclude_month=str(month))
                    row.update({"n":check["n"],"omitted_beta_std":check["coefficient_std"],
                                "omitted_p_hac":check["p_hac_exploratory"],
                                "beta_shift":check["coefficient_std"]-base["coefficient_std"],
                                "sign_preserved":bool(check["coefficient_std"]*base["coefficient_std"]>0)})
                except (ValueError,TypeError,np.linalg.LinAlgError) as exc:
                    row.update({"status":"UNESTIMABLE_HOLD","reason":str(exc),
                                "n":np.nan,"omitted_beta_std":np.nan,"omitted_p_hac":np.nan,
                                "beta_shift":np.nan,"sign_preserved":False})
                loo.append(row)
    influence=pd.DataFrame(loo)
    loo_summary=[]
    for (cid,spec),frame in influence.groupby(["candidate_id","spec"],sort=True):
        valid=frame[frame.status=="EXPLORATORY_HOLD"]
        loo_summary.append({"candidate_id":cid,"spec":spec,
            "baseline_beta_std":float(frame.baseline_beta_std.iloc[0]),
            "leave_one_out_attempts":len(frame),
            "estimable_models":len(valid),
            "sign_flip_count":int((~valid.sign_preserved).sum()),
            "min_omitted_beta_std":float(valid.omitted_beta_std.min()) if len(valid) else np.nan,
            "max_omitted_beta_std":float(valid.omitted_beta_std.max()) if len(valid) else np.nan,
            "largest_absolute_beta_shift":float(valid.beta_shift.abs().max()) if len(valid) else np.nan,
            "status":"EXPLORATORY_HOLD"})
    OUT.mkdir(parents=True,exist_ok=True)
    influence.to_csv(OUT/"leave_one_month_out.csv",index=False)
    pd.DataFrame(loo_summary).to_csv(OUT/"leave_one_month_out_summary.csv",index=False)
    total.to_csv(OUT/"national_monthly_by_candidate.csv",index=False)
    pd.DataFrame(stats).to_csv(OUT/"candidate_descriptive.csv",index=False)
    industry.to_csv(OUT/"industry_descriptive.csv",index=False)
    pd.DataFrame(yoy).to_csv(OUT/"matched_calendar_month_yoy.csv",index=False)
    fits.to_csv(OUT/"national_monthly_exploratory_hac.csv",index=False)
    summary={"recorded_at_jst":datetime.now(JST).isoformat(),
        "input_rows":len(data),"origin_matched_rows":len(merged),"candidate_ids":list(IDS),
        "distinct_industries":data.industry.nunique(),
        "independent_national_months_by_candidate":{cid:int(IDS[cid][2]) for cid in IDS},
        "national_monthly_rows":len(total),"independent_national_exposure_months_across_candidates":int(total.month.nunique()),
        "industry_descriptive_rows":len(industry),
        "matched_yoy_rows":len(yoy),"models":len(fits),
        "leave_one_month_out_models":len(influence),
        "leave_one_month_out_model_status":influence.status.value_counts().to_dict(),
        "leave_one_month_out_sign_flip_counts":{str(x["candidate_id"])+"/"+x["spec"]:x["sign_flip_count"] for x in loo_summary},
        "model_status_counts":fits.status.value_counts().to_dict(),
        "model_classification":fits.groupby(["spec","adjustment","classification"]).size().rename_axis(["spec","adjustment","classification"]).reset_index(name="count").to_dict("records"),
        "source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (IN,QA,ORIGIN)},
        "formal_adoption":"NONE","research_qa":"HOLD",
        "limitations":[
          "The 610 industry rows are not 610 independent national exposures; only 23 or 19 national months per candidate enter regressions.",
          "The 3 candidate series share the same monthly bankruptcy counts, so candidate tests are correlated.",
          "TSR bankruptcy observations are from a provisional bridge requiring original-source QA and coverage review.",
          "19-23 months do not permit reliable seasonal fixed effects; trend-only sensitivity does not adjust seasonality.",
          "HAC regression and post-hoc FDR are exploratory; short time series and confounding limit confidence.",
          "Leave-one-month-out sensitivity is a post-hoc influence diagnostic, not independent replications or a causal test.",
          "2020 vs 2021 month matching is descriptive and not a causal pandemic-policy estimate.",
          "All inputs HOLD; no automatic promotion to formal paper figures."]}
    (OUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
    return summary

if __name__=="__main__":run()
