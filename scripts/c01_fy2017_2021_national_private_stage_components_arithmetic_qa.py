#!/usr/bin/env python3
"""C01 national/private 2017-2021 stage arithmetic QA; no promotion of reconstructed grade cells."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
SOURCE=META/"c01_fy2017_2021_national_private_stage_components_scope_arithmetic_20261201.json"
COVERAGE=META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json"
SCHOOL=META/"c01_fy2017_2021_statistics_bureau_grade_owner_source_audit_20261201.json"
OUT=META/"c01_fy2017_2021_national_private_stage_components_arithmetic_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2021_NATIONAL_PRIVATE_COMPONENT_ARITHMETIC_QA_20261201.md"
source=json.loads(SOURCE.read_text(encoding="utf-8"))
coverage=json.loads(COVERAGE.read_text(encoding="utf-8"))
school=json.loads(SCHOOL.read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
errors=[]
checks=0
def test(value,msg):
    global checks
    checks+=1
    if not value: errors.append(msg)
cases=source["cases"]
expect={(y,s,o) for y in range(2017,2022) for s in ("elementary","junior_high") for o in ("national","private")}
actual={(r["year"],r["school_type"],r["owner"]) for r in cases}
published={(r["year"],r["school_type"],r["school_ownership"]):r for r in coverage["owner_rows"]}
school_only={(r["fiscal_year"],r["school_type"],r["owner"]):r for r in school["cases"]}
test(len(cases)==20 and actual==expect,"Missing/duplicated year-school-owner case")
test(source["passed"] is True and not source["errors"] and source["arithmetic_checks"]>=145,"Prior source arithmetic QA is not PASS")
test(coverage["direct_independent_school_stage_source_cases"]==44,"Direct source coverage changed")
test(coverage["independent_school_stage_source_holds"]==20,"Held source count changed")
test(source["validated_components"]["compulsory_owner_grade"]=="ARITHMETIC_RECONSTRUCTION_NOT_DIRECT","Compulsory grade residual incorrectly promoted")
test(source["validated_components"]["secondary_early"]=="PRIOR_REPORTED_SOURCE_NOT_CELL_RECHECKED_IN_THIS_PASS","Secondary source scope incorrectly claimed")
for row in cases:
    k=(row["year"],row["school_type"],row["owner"])
    d=published.get(k)
    s=school_only.get(k)
    test(d is not None and s is not None,f"Source coverage or printed school data missing {k}")
    if not d or not s: continue
    school_count=row["government_published_school_only_direct"]
    compulsory=row["compulsory_component_arithmetic_only"]
    secondary=row["secondary_early_component_prior_original_reported"]
    target=row["published_c01_stage_total"]
    test(school_count==s["official_school_only_owner_total"],f"School-only government source changed {k}")
    test(school_count+compulsory+secondary==target==row["arithmetic_sum"],f"Stage additive arithmetic mismatch {k}")
    test(compulsory>=0 and secondary>=0,f"Negative additional school component {k}")
    test(target==d["published_C01_enrollment"],f"Published C01 total changed {k}")
    test(d["original_school_stage_component_verified"] is False and d["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED",f"Unverified full stage promoted {k}")
    test(row["compulsory_owner_grade_direct_original_verified"] is False and row["secondary_direct_original_cell_here_verified"] is False,f"Unvalidated original cell claim {k}")
    test(row["full_stage_independent_source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED",f"Full stage status changed {k}")
    test(compulsory+secondary==s["c01_minus_school_only"],f"Source scope difference mismatch {k}")
test(sum(r["compulsory_component_arithmetic_only"]==0 for r in cases)==6,"Private compulsory zero-school cases should be six")
test(sum(r["arithmetic_sum"]==r["government_published_school_only_direct"] for r in cases)==3,"Expected three school-only equal C01 totals")
test(source["stage_complete_direct_cases_before"]==source["stage_complete_direct_cases_after"]==44,"Direct stage source gate changed by arithmetic")
test(source["stage_holds_before"]==source["stage_holds_after"]==20,"Hold gate changed by arithmetic")
test(source["statistical_adoption"]=="HOLD_NONATTENDANCE_RATES_CROSS_YEAR_AND_CAUSAL_ANALYSIS","Statistical analysis prematurely allowed")
result={"schema":"c01_fy2017_2021_national_private_stage_components_recheck_v1","recorded_at_jst":now,"checks_total":checks,"errors":errors,"passed":not errors,"cases_checked":len(cases),"matched_arithmetic_cases":sum(r["arithmetic_equal"] for r in cases),"independent_full_stage_source_coverage":"44/64","held_full_stage_source_cases":20,"analysis_status":"HOLD_NONATTENDANCE_RATES_CROSS_YEAR_CAUSAL"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2017-2021 national/private stage component arithmetic", "",f"Recorded JST: {now}",f"QA: {checks} checks; {len(errors)} errors; {'PASS' if not errors else 'FAIL'}", "", "Directly published ordinary school counts are distinguished from inferred compulsory-school owner-grade components.", "The prior secondary-school component was not independently re-read in this step.", "", "| Fiscal year | School type | Owner | School-only direct | Compulsory arithmetic only | Secondary prior record | C01 published |", "|---|---|---|---:|---:|---:|---:|"]
for r in sorted(cases,key=lambda x:(x["year"],x["school_type"],x["owner"])):
    lines.append(f'| {r["year"]} | {r["school_type"]} | {r["owner"]} | {r["government_published_school_only_direct"]:,} | {r["compulsory_component_arithmetic_only"]:,} | {r["secondary_early_component_prior_original_reported"]:,} | {r["published_c01_stage_total"]:,} |')
lines.extend(["","20/20 additive identities validated. This is an arithmetic consistency check, NOT an independent direct source of the compulsory national/private grades.","Private compulsory-school count is zero in 2017–2019; this does not establish the presence of independently published zero student original cells.","**Complete stage source gate remains 44/64 directly sourced and 20 held.**","No rates, cross-year estimates, or causal analyses are authorized.","","Official grade source PDFs:"])
for y in range(2017,2022):
    u=next(r["source_register"] for r in cases if r["year"]==y)
    lines.append(f"- FY{y}: {u}")
if errors: lines.extend(["","Errors:"]+[f"- {error}" for error in errors])
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps(result,ensure_ascii=False))
if errors:raise SystemExit(1)
