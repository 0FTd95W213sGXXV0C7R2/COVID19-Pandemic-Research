"""FDMA 52-fire-department weekly descriptive analysis, M01/M02, HOLD.
Not population-wide incidence. No rate denominator, so no causal or regression claim.
"""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/analysis_confirmed"
OUTPUT=ROOT/"data/analysis_results/methodology_v12_fdma"
CSV=SOURCE/"d_group_fdma_policy_weekly_20261216.csv"
QA=SOURCE/"d_group_fdma_policy_weekly_qa_20261216.json"
JST=timezone(timedelta(hours=9))

def run():
    source=pd.read_csv(CSV,dtype=str,keep_default_na=False)
    qa=json.loads(QA.read_text(encoding="utf-8"))
    required={"week_start","week_end","prefecture","fire_department","source_row",
              "emergency_days_lower","emergency_days_upper","priority_days_lower",
              "priority_days_upper","transport_difficulty_total","weekly_original_total_reconciles","adoption"}
    if not required.issubset(source.columns):
        raise ValueError("FDMA source schema changed")
    if not qa.get("join",{}).get("candidate_pairs"):
        raise ValueError("Source QA does not define analysis pairs")
    if len(source)!=int(qa["join"]["panel_rows"]):
        raise ValueError("Input cardinality does not match QA")
    if source[["week_start","fire_department","prefecture"]].eq("").any().any():
        raise ValueError("Missing grouping keys")
    if source.duplicated(["week_start","fire_department"]).any():
        raise ValueError("Duplicate week/fire-department keys")
    if not source["adoption"].eq("HOLD").all() or qa.get("formal_adoption")!="HOLD":
        raise ValueError("Unexpected source adoption; explicitly review before reclassifying")
    start=pd.to_datetime(source.week_start,format="%Y-%m-%d",errors="raise")
    end=pd.to_datetime(source.week_end,format="%Y-%m-%d",errors="raise")
    if not (start.dt.weekday==0).all() or not ((end-start).dt.days==6).all():
        raise ValueError("Weekly calendar anchors inconsistent")
    expected_weeks=pd.date_range(start.min(),start.max(),freq="W-MON")
    weeks=pd.DatetimeIndex(sorted(start.unique()))
    if not weeks.equals(expected_weeks):
        raise ValueError("Weekly series has gaps or duplicates")
    if len(weeks)!=int(qa["source"]["weeks"]) or source.fire_department.nunique()!=int(qa["source"]["fire_departments"]):
        raise ValueError("Weeks/headquarters disagree with QA")
    if source.prefecture.nunique()!=int(qa["source"]["prefectures"]):
        raise ValueError("Prefecture count disagrees with QA")
    columns=["emergency_days_lower","emergency_days_upper","priority_days_lower","priority_days_upper"]
    for col in columns:
        source[col]=pd.to_numeric(source[col],errors="raise")
        if not np.isfinite(source[col]).all() or not source[col].between(0,7).all():
            raise ValueError("Policy exposure outside [0,7]: "+col)
    for lo,hi in (("emergency_days_lower","emergency_days_upper"),("priority_days_lower","priority_days_upper")):
        if not source[lo].le(source[hi]).all():
            raise ValueError("Policy lower bound exceeds upper bound")
    source["total"]=pd.to_numeric(source.transport_difficulty_total,errors="coerce")
    invalid=source.total.isna() & source.transport_difficulty_total.ne("")
    if invalid.any() or (source.total.dropna()<0).any():
        raise ValueError("Unrecognized or negative outcome")
    if source.total.notna().sum()!=int(qa["source"]["numerical_total_cases"]):
        raise ValueError("Nonmissing totals disagree with QA")
    discrepancies=qa["source"]["source_mismatch_weeks"]
    incomplete=qa["source"].get("source_incomplete_weeks",[])
    corrected=qa["source"].get("corrected_complete_weeks",[])
    mismatch_weeks={r["week"] for r in discrepancies}
    incomplete_weeks={r["week"] for r in incomplete}
    if mismatch_weeks & incomplete_weeks:
        raise ValueError("Conflicting weekly QA classifications")
    bad_weeks=mismatch_weeks | incomplete_weeks
    if not bad_weeks:
        raise ValueError("QA exclusion list unavailable")
    for item,flag in ([(r,"SOURCE_MISMATCH") for r in discrepancies]
                     +[(r,"SOURCE_INCOMPLETE") for r in incomplete]
                     +[(r,"PASS") for r in corrected]):
        z=source.loc[source.week_start==item["week"]]
        if (len(z)!=int(qa["source"]["fire_departments"])
            or not z.weekly_original_total_reconciles.eq(flag).all()
            or int(z.total.isna().sum())!=item["missing_cells"]
            or z.total.sum()!=item["source_sum"]):
            raise ValueError("Weekly source QA does not match the panel: "+item["week"])
    bad_count=int(source.week_start.isin(mismatch_weeks).sum())
    outcomes=source.copy()
    outcomes["source_discrepancy_week"]=outcomes.week_start.isin(bad_weeks)
    outcomes["eligible"]=~outcomes.source_discrepancy_week & outcomes.total.notna()
    if outcomes.groupby("week_start").fire_department.nunique().ne(int(qa["source"]["fire_departments"])).any():
        raise ValueError("At least one week lacks the expected headquarters")
    group_rows=[]; week_rows=[]; headquarters_rows=[]; diagnostics=[]
    for item in qa["join"]["candidate_pairs"]:
        cid=str(item["candidate_id"])
        x_id=item["x_id"]
        if x_id=="P01-6": lo,hi="emergency_days_lower","emergency_days_upper"
        elif x_id=="P01-7": lo,hi="priority_days_lower","priority_days_upper"
        else: raise ValueError("Unexpected policy ID "+x_id)
        if item["x_fields"]!=[lo,hi] or item["y_field"]!="transport_difficulty_total":
            raise ValueError("Policy/outcome metadata mismatch")
        subset=outcomes.loc[outcomes.week_start.between(item["allowed_week_start"],item["last_exposure_week"])].copy()
        if subset.empty: raise ValueError("No overlapping weeks for candidate "+cid)
        subset["exposure_group"]=np.select(
            [subset[lo]>0,subset[hi]==0],
            ["政策対象日あり（確定）","政策対象日なし（確定）"],
            default="政策対象が境界日の扱いで変わる")
        clean=subset.loc[subset.eligible].copy()
        for label,g in clean.groupby("exposure_group"):
            v=g.total
            group_rows.append(dict(candidate_id=cid,policy_id=x_id,exposure_group=label,
                headquarters=g.fire_department.nunique(),weeks=g.week_start.nunique(),observations=len(g),
                mean_cases_per_headquarters_week=float(v.mean()),median_cases_per_headquarters_week=float(v.median()),
                observed_cases_sum=int(v.sum()),min_cases=int(v.min()),max_cases=int(v.max()),
                lower_policy_days_sum=float(g[lo].sum()),upper_policy_days_sum=float(g[hi].sum()),
                status="DESCRIPTIVE_HOLD",interpretation="記述的集計。政策効果・全国発生率ではない。"))
        for week,g in subset.groupby("week_start",sort=True):
            ok=g.loc[g.eligible]
            week_rows.append(dict(candidate_id=cid,policy_id=x_id,week_start=week,
                headquarters=len(g),valid_headquarters=int(g.total.notna().sum()),
                comparison_allowed=int(g.eligible.sum())==len(g),
                discrepancy_excluded=week in mismatch_weeks,
                incomplete_source_excluded=week in incomplete_weeks,
                sample_total_cases=int(ok.total.sum()) if len(ok)==len(g) else np.nan,
                sample_mean_cases_per_headquarters=float(ok.total.mean()) if len(ok)==len(g) else np.nan,
                headquarters_policy_exposed_lower=int((g[lo]>0).sum()),
                headquarters_policy_exposed_upper=int((g[hi]>0).sum()),
                policy_days_lower_total=float(g[lo].sum()),policy_days_upper_total=float(g[hi].sum()),
                status="DESCRIPTIVE_HOLD"))
        for (pref,dept),g in clean.groupby(["prefecture","fire_department"]):
            headquarters_rows.append(dict(candidate_id=cid,policy_id=x_id,prefecture=pref,
                fire_department=dept,observed_weeks=len(g),sum_cases=int(g.total.sum()),
                mean_cases_per_week=float(g.total.mean()),median_cases_per_week=float(g.total.median()),
                weeks_with_certain_policy=int((g[lo]>0).sum()),
                weeks_with_possible_policy=int((g[hi]>0).sum()),
                status="DESCRIPTIVE_HOLD"))
        diagnostics.append(dict(candidate_id=cid,policy_id=x_id,
            first_week=subset.week_start.min(),last_week=subset.week_start.max(),
            source_headquarters=source.fire_department.nunique(),source_weeks=source.week_start.nunique(),
            candidate_rows=len(subset),candidate_clean_rows=len(clean),
            source_discrepancy_rows=int(subset.week_start.isin(mismatch_weeks).sum()),
            source_incomplete_rows=int(subset.week_start.isin(incomplete_weeks).sum()),
            outcome_missing_rows=int(subset.total.isna().sum()),
            unknown_boundary_exposure_rows=int(((subset[lo]==0)&(subset[hi]>0)).sum()),
            definite_policy_rows=int((clean[lo]>0).sum()),
            definitely_unexposed_rows=int((clean[hi]==0).sum()),
            eligible_for_inference=False))
    OUTPUT.mkdir(parents=True,exist_ok=True)
    for name,records in (("policy_group_summary.csv",group_rows),
                         ("weekly_sample_summary.csv",week_rows),
                         ("headquarters_summary.csv",headquarters_rows),
                         ("candidate_audit.csv",diagnostics)):
        pd.DataFrame(records).to_csv(OUTPUT/name,index=False)
    summary=dict(recorded_at_jst=datetime.now(JST).isoformat(),
        input_csv=str(CSV.relative_to(ROOT)),input_qa=str(QA.relative_to(ROOT)),
        input_csv_sha256=hashlib.sha256(CSV.read_bytes()).hexdigest(),
        input_qa_sha256=hashlib.sha256(QA.read_bytes()).hexdigest(),
        observed_rows=len(source),observed_weeks=len(weeks),
        fire_departments=source.fire_department.nunique(),prefectures=source.prefecture.nunique(),
        missing_total_cases=int(source.total.isna().sum()),
        published_sum_discrepancy_weeks=sorted(mismatch_weeks),
        incomplete_source_weeks=sorted(incomplete_weeks),
        excluded_rows_in_incomplete_weeks=int(source.week_start.isin(incomplete_weeks).sum()),
        excluded_rows_in_discrepancy_weeks=bad_count,
        candidate_ids=[x["candidate_id"] for x in diagnostics],
        policy_group_summary_rows=len(group_rows),weekly_summary_rows=len(week_rows),
        headquarters_summary_rows=len(headquarters_rows),
        candidates=diagnostics,
        formal_adoption="NONE",quality="DESCRIPTIVE_PANEL_HOLD",
        methodological_notes=[
            "52消防本部の標本であり、都道府県全体・全国の搬送困難発生率ではない。",
            "曝露日数は週内の政策日数、上下限は境界日の解釈差を示す。",
            "公表値との不一致週および原表に空欄がある不完全週を区別し、どちらも集計比較から除外。",
            "都道府県指定を各消防本部の直接的な曝露や自治体単位の要請とみなさない。",
            "出動件数などの分母未取得につき回帰・仮説検定・因果評価を実施しない。",
            "政策対象週と非対象週の記述比較は交絡・時間変化を調整しない。"
        ])
    (OUTPUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:summary[k] for k in ("recorded_at_jst","observed_rows","fire_departments","candidate_ids","missing_total_cases","policy_group_summary_rows","weekly_summary_rows","headquarters_summary_rows","formal_adoption")},ensure_ascii=False))
    return summary
if __name__=="__main__":
    run()
