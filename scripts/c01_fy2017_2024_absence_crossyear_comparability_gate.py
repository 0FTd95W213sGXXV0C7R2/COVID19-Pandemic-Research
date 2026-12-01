#!/usr/bin/env python3
"""C01 2017-2024 source-definition comparability; no statistics computed."""
import csv,json
from itertools import combinations
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]; META=ROOT/"data/metadata/c01"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def csv_read(name):
 with (META/name).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def js(name):return json.loads((META/name).read_text(encoding="utf-8"))
defin=csv_read("c01_fy2017_2024_school_type_long_absence_definition_audit_20261201.csv")
baseline=js("c01_fy2017_2024_definition_denominator_integrity_gate_20261201.json")
v15=js("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v15_20261202.json")
source=js("c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json")
duration=js("c01_fy2017_2024_high_school_native_duration_definition_crosswalk_20261201.json")
orig={int(x["fiscal_year"]):x for x in source["documents"]}
rows={(int(x["fiscal_year"]),x["school_type"]):x for x in defin}
checks=0;errors=[]
def verify(ok,msg):
 global checks
 checks+=1
 if not ok:errors.append(msg)
verify(len(rows)==24 and len(defin)==24,"24 unique annual school definition rows")
verify(baseline["passed"] and not baseline["errors"] and baseline["checks_total"]==942,"previous denominator audit 942 checks")
verify(v15["passed"] and v15["source_complete_via_direct_or_original_structural_zero"]==64 and v15["source_unresolved_count_excluding_structural_zero"]==0,"v15 64/64")
verify(len(orig)==8 and len(duration["annual_records"])==8,"original eight MEXT annual reports and duration records")
def period(year):
 return "2017-2019" if year<=2019 else "2020-2022" if year<=2022 else "2023-2024"
for year in range(2017,2025):
 for school in ("elementary","junior_high","high_school"):
  d=rows.get((year,school))
  verify(d is not None,"missing year school record "+str((year,school)))
  if d is None:continue
  expected="ABSENCE_PLUS_SUSPENSION_BEREAVEMENT_DAYS" if 2020<=year<=2022 else "ABSENCE_DAYS_ONLY"
  verify(d["long_absence_threshold_basis"]==expected,str((year,school))+" original threshold")
  verify(int(d["number_of_reason_columns"])==(5 if 2020<=year<=2022 else 4),str((year,school))+" original reason count")
  verify(d["yearly_primary_pdf_url"]==orig[year]["official_url"] and d["yearly_primary_pdf_sha256"]==orig[year]["sha256"],str((year,school))+" source URL and SHA")
  verify(d["analysis_status"].startswith("HOLD"),str((year,school))+" prior research gate")
cross=[]
for school in ("elementary","junior_high","high_school"):
 for ya,yb in combinations(range(2017,2025),2):
  a,b=rows[ya,school],rows[yb,school]
  same_day=a["long_absence_threshold_basis"]==b["long_absence_threshold_basis"]
  same_reasons=a["reason_set"]==b["reason_set"]
  for metric in (["long_absence_total","nonattendance","covid_avoidance","other_reason"]+(["high_school_duration"] if school=="high_school" else [])):
   if metric=="long_absence_total":
    decision="SAME_THRESHOLD_DEFINITION_ONLY_HOLD" if same_day else "BREAK_30DAY_ELIGIBILITY_NOT_DIRECTLY_COMPARABLE"
    note="Absence plus suspension/bereavement days vs absence-days-only changes long absence eligibility." if not same_day else "Same nominal 30-day basis does not prove full coverage, behavior, or census comparability."
   elif metric=="nonattendance":
    decision="REASON_SPECIFIC_INCLUSION_NEEDS_AUDIT" if not same_day else "SAME_REASON_LABEL_SCOPE_HOLD"
    note="The long-absence total definition change is NOT automatically an equal change in the nonattendance subgroup; reason-specific 30-day selection needs original questionnaire audit."
   elif metric=="covid_avoidance":
    decision="WITHIN_COVID_REASON_PROTOCOL_ONLY_SCOPE_HOLD" if (2020<=ya<=2022 and 2020<=yb<=2022) else "INDEPENDENT_CATEGORY_UNAVAILABLE_NOT_ZERO"
    note="Separate COVID avoidance reason exists only 2020-2022; its absence in other years is NOT a numeric zero."
   elif metric=="other_reason":
    decision="REASON_SCHEMA_SAME_BUT_SCOPE_HOLD" if same_reasons else "BREAK_REASON_RECLASSIFICATION"
    note="OTHER counts can vary with independent COVID avoidance classification and suspension-only attendance."
   else:
    ba=int(a["native_high_school_absence_duration_band_count"])
    bb=int(b["native_high_school_absence_duration_band_count"])
    decision="NATIVE_BANDS_SAME_SCOPE_HOLD" if ba==bb else "ONLY_DEFINITION_CROSSWALK_30_49_PLUS_50_89_TO_30_89"
    note="From 2023 the 30-89-day band is split into 30-49 and 50-89; no historical split is inferred."
   cross.append({
    "start_year":ya,"end_year":yb,"school_type":school,"metric":metric,"start_period":period(ya),"end_period":period(yb),
    "same_30day_basis":same_day,"same_reason_schema":same_reasons,
    "both_enrollment_reference_dates_directly_verified":school=="high_school" or ya>=2023,
    "institutional_scope_identical_verified":False,"comparability_class":decision,"caveat":note,
    "statistical_adoption":"HOLD","rate_or_trend_or_causal_computed":False,
    "start_source_url":a["yearly_primary_pdf_url"],"start_source_sha256":a["yearly_primary_pdf_sha256"],
    "end_source_url":b["yearly_primary_pdf_url"],"end_source_sha256":b["yearly_primary_pdf_sha256"]})
verify(len(cross)==364,"364 pairwise metric rows")
verify(all(x["statistical_adoption"]=="HOLD" and not x["rate_or_trend_or_causal_computed"] for x in cross),"all research analyses held")
verify(all(x["institutional_scope_identical_verified"] is False for x in cross),"do not invent equivalent populations")
counts=dict(Counter(x["comparability_class"] for x in cross))
status="PASS_DEFINITION_ONLY_ANALYSIS_HOLD" if not errors else "FAIL"
out={"schema":"c01_cross_year_definition_comparability_2017_2024_v1","recorded_at_jst":NOW,
 "status":status,"passed":not errors,"checks":checks,"errors":errors,
 "baseline_942_checks_passed":baseline["passed"],"v15_complete_source_cases":64,
 "source_definition_register_rows":len(defin),"pairwise_comparison_rows":len(cross),
 "decision_counts":counts,
 "year_phases":[
  {"years":"2017-2019","criterion":"absence days >= 30","reason_count":4},
  {"years":"2020-2022","criterion":"absence days + suspension/bereavement etc >= 30","reason_count":5},
  {"years":"2023-2024","criterion":"absence days >= 30","reason_count":4}],
 "open_gates":[
  "Nonattendance reason subgroup eligibility during 2020-22 is not automatically the long-absence total eligibility.",
  "FY2017-22 elementary/junior absenteeism-denominator direct May 1 source link unverified.",
  "High-school full-time/part-time/correspondence coverage for long absence questionnaire remains unverified.",
  "Attendance-treatment and classification scope changes may remain even within equal nominal year phases.",
  "No rates, statistical trend comparison, or causal estimates permitted."],
 "official_source_bases":{
  "source_registry":"data/metadata/c01/c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json",
  "annual_definition":"data/metadata/c01/c01_fy2017_2024_school_type_long_absence_definition_audit_20261201.csv",
  "previous_942":"data/metadata/c01/c01_fy2017_2024_definition_denominator_integrity_gate_20261201.json",
  "source_64":"data/metadata/c01/c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v15_20261202.json"}}
p=META/"c01_fy2017_2024_absence_comparability_gate_v1_20261202.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
with (META/"c01_fy2017_2024_absence_pairwise_comparability_v1_20261202.csv").open("w",encoding="utf-8",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(cross[0]));w.writeheader();w.writerows(cross)
doc=ROOT/"docs/C01_FY2017_2024_ABSENCE_CROSSYEAR_COMPARABILITY_MATRIX_20261202.md"
lines=["# C01 annual absence definitions and comparison eligibility 2017–2024","",
 "Recorded JST: "+NOW,"Status: "+status+"; checks: "+str(checks)+"; errors: "+str(len(errors)),
 "Pairwise audit rows: "+str(len(cross))+"; year-school source definitions: "+str(len(defin)),"",
 "| Years | Long absence 30 day counting | COVID avoidance separate category | Reason columns |",
 "|---|---|---|---|",
 "| 2017–2019 | Absence days only | No independent field (not zero) | 4 |",
 "| 2020–2022 | Absence plus suspension/bereavement etc days | Yes | 5 |",
 "| 2023–2024 | Absence days only | No independent field (not zero) | 4 |",
 "",
 "The altered long-absence total eligibility does not establish an equal alteration to the nonattendance subgroup: retain reason-specific investigation.",
 "Similar nominal 30-day basis does not certify full populations or reporting/attendance practices.",
 "High-school duration: 2017–2022 30–89 single bin; from 2023 30–49 and 50–89 separate. Definitional aggregation mapping only, no numerical correction.",
 "2017–2022 elementary/junior source-denominator reference day (in the absenteeism survey itself) unresolved; School Basic Survey May 1 date cannot be substituted.",
 "High-school full-time, part-time and correspondence course inclusion in the long absence questionnaire unresolved.",
 "",
 "## Original sources",
 "- MEXT 2022 report: https://www.mext.go.jp/content/20231004-mxt_jidou01-100002753_1.pdf",
 "- MEXT 2023 report: https://www.mext.go.jp/content/20241031-mxt_jidou02-100002753_1_2.pdf",
 "- MEXT 2024 corrected overview: https://www.mext.go.jp/content/20260116-mxt_jidou02-100002753_2_2.pdf",
 "- All eight original official URLs and SHA256: data/metadata/c01/c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json",
 "",
 "## Machine-readable outputs",
 "- data/metadata/c01/c01_fy2017_2024_absence_comparability_gate_v1_20261202.json",
 "- data/metadata/c01/c01_fy2017_2024_absence_pairwise_comparability_v1_20261202.csv",
 "",
 "**Research analysis remains HOLD; no rates, quantitative trends or causal inference computed.**",
 "Errors: "+json.dumps(errors,ensure_ascii=False)]
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"status":status,"checks":checks,"errors":errors,"rows":len(cross),"decisions":counts},ensure_ascii=False))
if errors: raise SystemExit(1)
