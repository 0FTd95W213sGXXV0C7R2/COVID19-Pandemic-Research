#!/usr/bin/env python3
"""Source-audit-only gate for no-inquiry A04/A05 medical ethics study.
No estimated rates, interpolated hospitalization observations, causal
analysis or private pupils' A/S/P reconstruction.
"""
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
meta=ROOT/"data/metadata"
out=meta/"consolidation/no_inquiry_A04_A05_C01_data_readiness_qa_20261202.json"
files={
 "decision":meta/"consolidation/no_inquiry_research_execution_priority_20261202.json",
 "a04":meta/"a04/source_cell_verification_audit.json",
 "a04_crosscheck":meta/"a04/existing_source_quality_crosscheck_20261130.json",
 "a05":meta/"a05/workforce_independent_regeneration_audit.json",
 "a05_gate":meta/"a05/workforce_gate_consolidated_20261130.json",
 "c01":meta/"c01/c01_fy2020_2022_reason_source_category_36_owner_stage_cell_qa_20261202.json",
 "c01_stop":meta/"c01/c01_no_inquiry_fallback_public_aggregate_study_gate_20261202.json",
 "plan":ROOT/"docs/COVID19_NO_INQUIRY_A04_A05_DATA_READINESS_EXECUTION_PLAN_20261202.md",
}
checks=[]
def ck(test,name):
 checks.append({"name":name,"passed":bool(test)})
data={}
for key,p in files.items():
 ck(p.is_file(),key+" source file is present")
 if p.is_file():data[key]=json.loads(p.read_text(encoding="utf-8")) if p.suffix==".json" else p.read_text(encoding="utf-8")
if len(data)==len(files):
 a04=data["a04"];a04prev=data["a04_crosscheck"];a05=data["a05"];a05gate=data["a05_gate"];c01=data["c01"];dec=data["decision"]
 ck(a04["weekly"]["source_count"]==171,"A04 verified weekly original 171 source count")
 ck(a04["weekly"]["total_cell_categories"]["hospitalized:numeric"]==8037,"A04 observed numeric hospitalized cell count")
 ck(a04["weekly"]["date_range"]==["2020-12-23","2024-03-27"],"A04 source date range anchored")
 ck(a04["acceptance"]["weekly"]=="hold","A04 full weekly analysis not adopted")
 ck(a04prev["gmis"]["snapshots"]==43,"A04 GMIS 43 snapshots retain separate universe")
 ck(a04prev["gmis"]["largest_coverage_shift"]["previous_only"]>=1000,
   "A04 GMIS population coverage discontinuity remains visible")
 ck(a05["summary"]["value_matches"]==2304 and a05["summary"]["provenance_matches"]==2304,
   "A05 2304 independently reconstructed values and provenance")
 ck(a05["summary"]["mismatches"]==[],"A05 independent regeneration no mismatch")
 ck(len(a05["sources"])==8,"A05 exactly eight official original source CSVs")
 ck(set((v["domain"],v["year"]) for v in a05["sources"])==set((dom,y) for dom in ["physician","nursing"] for y in [2018,2020,2022,2024]),
   "A05 year-by-occupation sources 2018/20/22/24 complete")
 ck(a05gate["acceptance"]=="hold" and a05gate["analysis_authorized"] is False,"A05 analysis still unapproved")
 ck(c01["number_of_year_school_owner_cases"]==36 and c01["checks"]>=455 and c01["passed"],"C01 source-defined aggregate table source provenance passed")
 ck(dec["policy"]=="NO_AGENCY_CONTACT_NO_PERSON_LEVEL_DAY_HUNT","no contact/no individual day hunt policy")
 ck(dec["regression_or_rate_computed"] is False and dec["missing_imputation"] is False,
   "decision forbids unapproved derived rates and imputation")
 ck("解析前データ辞書" in data["plan"] and "未公開の生徒別A/S/P" in data["plan"],"publication plan names approved forward work and STOP")
 ck(all(x["analysis_gate"].startswith("HOLD") for x in dec["sources"]),"source-specific hold gates intact")
failed=[c for c in checks if not c["passed"]]
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
result={"schema":"covid19_no_inquiry_data_readiness_original_qa_20261202_v1","recorded_at_jst":now,
 "status":"PASS_A05_A04_C01_PUBLIC_SOURCE_READINESS__NUMERICAL_ANALYSIS_HOLD" if not failed else "FAIL_SOURCE_READINESS",
 "passed":not failed,"check_count":len(checks),"errors":failed,
 "source_inventory":{"A04_weekly_originals":171,"A04_hospitalization_numeric_cells":8037,
 "A04_gmis_snapshot_count":43,"A05_original_csv":8,"A05_independently_regenerated_and_provenance_matched_cells":2304,
 "C01_source_qa":455,"C01_cases":36},
 "analysis_authorized":False,"inquiry_needed":False,"no_new_derived_statistical_calculations":True,
 "inputs":[str(p.relative_to(ROOT)) for p in files.values()],"checks":checks}
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"jst":now,"status":result["status"],"checks":len(checks),"errors":len(failed)},ensure_ascii=False))
if failed:raise SystemExit(1)
