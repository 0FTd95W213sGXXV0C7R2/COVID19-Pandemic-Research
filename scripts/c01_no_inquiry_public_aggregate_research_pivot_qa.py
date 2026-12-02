#!/usr/bin/env python3
"""Verify C01 source backed NO-INQUIRY fallback, without running statistical analysis.
Original data counts must be untouched; no imputation of unobserved A/S/P
individual day combinations, and no year-2019 to 2020/2022 to 2023
level-comparison or causal estimators.
"""
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
OUT=M/"c01_no_inquiry_public_data_study_design_qa_20261202.json"
FILES={
 "decision":M/"c01_no_inquiry_fallback_public_aggregate_study_gate_20261202.json",
 "reason":M/"c01_fy2020_2022_reason_source_category_36_owner_stage_cell_qa_20261202.json",
 "form":M/"c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json",
 "threshold":M/"c01_fy2017_2024_corrected_principal_attendance_P_bridge_gate_20261202.json",
 "legacy":M/"c01_fy2017_2024_absence_comparability_gate_v1_20261202.json",
 "design":ROOT/"docs/COVID19_NO_INQUIRY_PUBLIC_DATA_ETHICAL_RESEARCH_PIVOT_20261202.md",
 "request":ROOT/"docs/C01_SECONDARY_USE_AND_BRIDGE_TABULATION_REQUEST_20261202.md"}
qa=[]
def check(value,label):
 qa.append({"label":label,"passed":bool(value)})
data={}
for k,p in FILES.items():
 check(p.is_file(),k+" source on main")
 if p.is_file():
  data[k]=json.loads(p.read_text(encoding="utf-8")) if p.suffix==".json" else p.read_text(encoding="utf-8")
for k in ("reason","form","threshold","legacy"):
 check(data[k]["passed"] is True,k+" prior source QA passed")
r=data["reason"];d=data["decision"];p=data["threshold"]
check(r["number_of_year_school_owner_cases"]==36,"36 FY2020-22 ownership/stage original cases")
check(r["checks"]>=455 and len(r["errors"])==0,"455 verified original cell checks")
check(len(r["original_workbooks"])==3,"3 original annual source tables")
check(len({x["SHA256"] for x in r["original_workbooks"]})==3,"3 original unique hashes")
check(len(r["owner_stage_year_cases"])==36,"every original case retained")
check(all(x["source_reason_sum_verified"] is True for x in r["owner_stage_year_cases"]),
      "all 36 source cells reconcile within printed reasons")
check(all(x["bridge_exact_count"]=="NOT_IDENTIFIED" for x in r["owner_stage_year_cases"]),
      "no invented actual bridge count")
check(p["corrected_formula"]["bridge"]=="indicator[A+P<30 and A+S+P>=30]",
      "corrected P-inclusive bridge retained")
check(d["cross_break_2019_2020_and_2022_2023_comparisons"]=="HOLD",
      "cross-break national time series comparisons still HOLD")
check(d["person_days_A_S_P"]=="NOT_REQUIRED_FOR_NEW_DESCRIPTIVE_C01_AND_ETHICAL_GOVERNANCE_STUDY",
      "design no longer blocked on inaccessible pupil-level days")
check(d["inquiry"]=="NO_EXTERNAL_INQUIRY","no external inquiry")
check(d["no_missing_imputation"] and d["no_causal_claim"],"no missing-value fabrication and no causal claims")
check(all(k in data["design"] for k in ["A04","A05","C01","未着手","HOLD"]),
      "full research plan has medical core, C01 context, analysis approval HOLD")
check("C01の個別日数再構成探索は停止" in data["request"],"prior request marked STOP and archival")
check("現行依頼仕様（旧A/S二変数式を置換）" in data["request"],
      "legacy sources retained without changing original provenance")
check(d["reopen_trigger"].startswith("PASSIVE_ONLY_"),"research does not require further day-variable search")
errors=[v["label"] for v in qa if not v["passed"]]
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
status="PASS_SOURCE_BACKED_NO_INQUIRY_FALLBACK__NUMERICAL_ANALYSIS_AWAIT_PERMISSION" if not errors else "FAIL_SOURCE_PLAN_GATE"
out={"schema":"C01_public_data_no_inquiry_ethical_medical_research_pivot_qa_v1",
 "recorded_at_jst":now,"passed":not errors,"status":status,"qa_count":len(qa),
 "error_count":len(errors),"errors":errors,"checks":qa,
 "input_audited_raw_source_cells":r["number_of_year_school_owner_cases"],
 "original_excel_years":[x["year"] for x in r["original_workbooks"]],
 "original_source_urls":[x["official_original"] for x in r["original_workbooks"]],
 "public_aggregates_but_no_reconstruction":True,
 "missing_APS_joint_data_remains_unknown":True,
 "no_new_analytics_executed":True,
 "statistical_analysis_authorization_status":"AWAIT_USER",
 "main_analytic_stream":"A04_A05",
 "secondary_stream":"C01_SOURCE_DEFINED_REASON_MARGINALS_AND_PARTIAL_IDENTIFICATION",
 "cross_year_rate_and_causal":"HOLD"}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"qa_count":len(qa),"failed":len(errors),"status":status},ensure_ascii=False))
if errors:raise SystemExit(1)
