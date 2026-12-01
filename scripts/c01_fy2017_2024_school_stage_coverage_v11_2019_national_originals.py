#!/usr/bin/env python3
"""C01 v11 primary-source stage coverage: promote FY2019 national 2 cases only.

Validate archived three-school original owner grade source SHA256, school
census, national all-grade official original and school stage component.
Leave historic v10 intact. Cross-year nonattendance trends remain blocked.
"""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
def load(n):return json.loads((META/n).read_text(encoding="utf-8"))
def sha_ok(p,hash_value):
    file=ROOT/p
    return bool(file.is_file() and hash_value and hashlib.sha256(file.read_bytes()).hexdigest()==hash_value)
v10=load("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v10_20261201.json")
src=load("c01_fy2019_three_national_school_direct_original_grade_sha_audit_20261201.json")
table2019=load("c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json")
count=load("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=load("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0
errors=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
check(v10["schema"]=="c01_fy2017_2024_school_stage_scope_owner_original_coverage_v10","v10 baseline schema changed")
check(v10["passed"] is True and not v10["errors"],"v10 source gate integrity not PASS")
check(v10["direct_independent_school_stage_source_cases"]==48 and v10["independent_school_stage_source_holds"]==16,
      "v10 baseline 48/64 and 16 HOLD not found")
check(src["passed"] is True and not src["errors"] and src["checks_total"]>=53,"2019 three-school original audit incomplete")
check(src["national_school_count"]==3 and count["years"][2]["owner_school_count"]["national"]==3,
      "2019 original national school count mismatch")
check(src["national_early_1_6"]==1335 and src["national_late_7_9"]==1000
      and src["national_all_grades"]==2335,"2019 three-school grade source changed")
check(mext["source_years"]["2019"]["national"]==2335,"2019 official MEXT national total changed")
check(src["source_2019_shimane_original"]["school_total"]==747,"Shimane original printed total changed")
check(sha_ok(src["source_2019_shimane_original"]["path"],src["source_2019_shimane_original"]["sha256"]),
      "Shimane original national owner grade XLSX SHA invalid")
check(len(src["university_originals"])==2,"Kyoto + Fukui original source pair missing")
for x in src["university_originals"]:
    check(x["grade_native_original_verified"] and x["status"]=="PASS_PDF_SHA_AND_NINE_GRADE_TOTAL_NATIVE",
          "University original native nine-grade source not validated: "+x["school"])
    check(sha_ok(x["archive_path"],x["sha256"]),
          "University original PDF archived SHA mismatch: "+x["school"])
check(len(src["direct_2019_three_school_grade_rows"])==9 and
      all(r["three_school_direct_total"]==r["all_public_residual_corroboration_only"]
          for r in src["direct_2019_three_school_grade_rows"]),
      "2019 original nine-grade corroboration failed")
check(table2019["passed"] is True and not table2019["errors"],"2019 original government table48/75/102/181 QA not PASS")
for typ,n in (("elementary",37347),("junior_high",28700)):
    entry=next((x for x in table2019["originals"] if x["school"]==typ),None)
    check(entry is not None,"Original school table48/75 missing "+typ)
    if entry:
        check(sha_ok(entry["archive_path"],entry["original_sha256"]),typ+" school-only original XLSX SHA mismatch")
        target_sheet="48(4-2)" if typ=="elementary" else "75(3-2)"
        sheet=next((s for s in entry["sheets"] if s["name"]==target_sheet),None)
        check(sheet is not None and str(sheet["first_10_rows"]["F9"])==str(n),
              typ+" national school-only source cell F9 changed")
secondary=table2019["table181"]
check(sha_ok(secondary["archive_path"],secondary.get("sha256",secondary.get("original_sha256"))),
      "2019 original secondary181 XLSX SHA changed")
targets={(2019,"elementary","national"):{"school_only":37347,"compulsory_direct":1335,
                                          "secondary_early":0,"C01_total":38682},
         (2019,"junior_high","national"):{"school_only":28700,"compulsory_direct":1000,
                                          "secondary_early":1445,"C01_total":31145}}
rows=[];promoted=[]
for source_row in v10["owner_rows"]:
    r=dict(source_row)
    key=(r["year"],r["school_type"],r["school_ownership"])
    if key in targets:
        expected=targets[key]
        check(r["original_school_stage_component_verified"] is False and
              r["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED",
              "Target original must be held in v10: "+str(key))
        check(sum(v for k,v in expected.items() if k!="C01_total")==expected["C01_total"],
              "2019 source stage decomposition arithmetic inconsistent: "+str(key))
        check(r["published_C01_enrollment"]==expected["C01_total"],
              "2019 original C01 published denominator changed: "+str(key))
        r["original_school_stage_component_verified"]=True
        r["source_status"]="DIRECT_SOURCE_STAGE_COMPLETE"
        r["full_stage_direct_primary_source_provenance"]="FY2019 MEXT original school tables48/75/181, Shimane prefecture national owner nine-grade XLSX, Kyoto/Fukui original university PDFs each SHA256 checked"
        r["school_component_original"]=expected
        r["source_original_sha256s"]={"Shimane_prefecture":src["source_2019_shimane_original"]["sha256"],
              **{u["school"]:u["sha256"] for u in src["university_originals"]}}
        r["source_promotion_recorded_at_jst"]=now
        promoted.append(key)
    rows.append(r)
direct=sum(r["original_school_stage_component_verified"] is True for r in rows)
held=len(rows)-direct
check(len(rows)==64,"C01 source universe changed")
check(set(promoted)==set(targets),"Promoted cases must be 2019 national elementary and junior only")
check(direct==50 and held==14,"Expected 50/64 source direct, 14 source holds")
check(sum(r["year"]==2019 and r["original_school_stage_component_verified"] is True for r in rows)==6,
      "FY2019 should have exactly six direct owner stage cases")
check(all(r["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for r in rows if r["year"]==2019),
      "Cross-year statistical interpretation must remain held")
check(all(r["original_school_stage_component_verified"]==prev["original_school_stage_component_verified"]
          for r,prev in zip(rows,v10["owner_rows"])
          if (r["year"],r["school_type"],r["school_ownership"]) not in targets),
      "Nonpromoted 62 source-stage owner rows changed")
yearly={str(y):{"direct":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
                "held":sum(r["year"]==y and not r["original_school_stage_component_verified"] for r in rows)}
        for y in range(2017,2025)}
out={**v10,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v11",
     "recorded_at_jst":now,"owner_rows":rows,"year_summary":yearly,
     "direct_independent_school_stage_source_cases":direct,
     "independent_school_stage_source_holds":held,
     "source_grade_owner_direct_census_holds_2017_2021":held,
     "verification_scope_v11":{
         "prior_version":"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v10_20261201.json",
         "newly_source_promoted": [{"year":y,"school_type":s,"owner":o} for y,s,o in promoted],
         "2019_owner_grade_shimane_sha256":src["source_2019_shimane_original"]["sha256"],
         "2019_university_sha256s":{u["school"]:u["sha256"] for u in src["university_originals"]},
         "national_2019_9_grades_primary_original":True,
         "rates_and_causal_analysis_allowed":False},
     "checks_total":checks,"errors":errors,"passed":not errors,
     "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
file=META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v11_20261201.json"
file.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V11_20261201.md"
lines=["# C01 school stage independent original source coverage v11 (2017–2024)","",
       "Recorded JST: "+now, f"QA: {checks} checks, {len(errors)} errors, PASS {not errors}","",
       "New source coverage **50/64 directly verified; 14 HOLD**. Prior v10 preserved as historical version.","",
       "## FY2019 national original grade component promotions",
       "| Stage | Direct school-only | Three schools compulsory original | Secondary school early original | C01 published enrollment |",
       "|---|---:|---:|---:|---:|"]
for (year,stage,owner),c in targets.items():
    lines.append(f'| {stage} | {c["school_only"]} | {c["compulsory_direct"]} | {c["secondary_early"]} | {c["C01_total"]} |')
lines+=["","The FY2019 Shimane prefecture original owner-specific national grade row directly lists nine grades and sex counts.",
        "FY2019 Kyoto University and Fukui University original PDFs each have nine-grade native-text and SHA256 validation.",
        "All nine grades sum to the original national population as verified by original table95 school census and national MEXT owner total.",
        "All-minus-public crosscheck is corroboration ONLY, never substituted for original national owner grade cells.",
        "","## Current yearly status"]
for y in range(2017,2025):
    lines.append(f'- {y}: direct {yearly[str(y)]["direct"]}/8, held {yearly[str(y)]["held"]}')
lines+=["","Nonattendance rates, year-over-year comparison, and causal studies remain blocked pending source/definition reconciliation."]
if errors:lines+=["","Errors:"]+["- "+e for e in errors]
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"checks":checks,"passed":not errors,"errors":errors,
                  "direct":direct,"held":held,"promoted":promoted},ensure_ascii=False))
if errors:raise SystemExit(1)
