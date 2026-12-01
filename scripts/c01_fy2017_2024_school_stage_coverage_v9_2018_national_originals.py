#!/usr/bin/env python3
"""C01 canonical versioned coverage gate v9: promote ONLY 2018 national school stages.

Preserve historical v8 (44/64) unchanged, verify all current source originals'
SHA256, then construct a reproducible v9 (46/64). Nonattendance rates stay HOLD.
"""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
def read(name):
    return json.loads((BASE/name).read_text(encoding="utf-8"))
def sha_matches(path,digest):
    p=ROOT/path
    return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==digest
old=read("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json")
archive=read("c01_fy2018_two_university_original_pdf_sha256_archive_20261201.json")
national=read("c01_fy2018_national_two_university_grade_direct_source_reconciliation_20261201.json")
national_qa=read("c01_fy2018_two_national_university_school_grade_qa_20261201.json")
school=read("c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json")
secondary=read("c01_fy2017_2019_secondary_181_original_short_archive_20261201.json")
mext=read("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
school_count=read("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def check(good,msg):
    global checks
    checks+=1
    if not good:errors.append(msg)
check(old["passed"] is True and not old["errors"],"Historical v8 source validation failed")
check(old["direct_independent_school_stage_source_cases"]==44 and old["independent_school_stage_source_holds"]==20,
      "Historical v8 must be 44/64")
check(len(old["owner_rows"])==64,"Historical full universe must be 64")
check(archive["passed"] is True and not archive["errors"],"Two original university PDF SHA audit must PASS")
check(len(archive["original_school_sources"])==2,"Expected exactly two original university PDFs")
check(national_qa["passed"] is True and national_qa["checks_total"]>=61 and not national_qa["errors"],
      "Nine-grade, full-two-school comparison did not pass")
check(national["passed"] is True and not national["errors"],"Original source crosswalk did not pass")
check(school["passed"] is True and not school["errors"],"Original national school-only table48/75 source QA failed")
check(school_count["passed"] is True and not school_count["errors"],"National compulsory institution count source failed")
check(mext["validation"]["passed"] is True,"MEXT direct FY2018 national nine-grade total source failed")
verifiedpdf={}
for f in archive["original_school_sources"]:
    name=f["institution"]
    check(f["status"]=="PASS_SOURCE_PDF_SHA256_AND_NATIVE_TEXT_9GRADE",f"Original PDF nine grades not validated: {name}")
    check(f["sha256"] is not None and sha_matches(f["archive_path"],f["sha256"]),
          f"PDF archived SHA mismatch: {name}")
    check(f["candidate_pages_zero_index"] and f["bytes"]>500_000,f"PDF source incomplete: {name}")
    verifiedpdf[name]=f
check(len(verifiedpdf)==2,"Two distinct national school identities required")
record2018=next((v for v in school_count["years"] if v["year"]==2018),None)
check(record2018 is not None and record2018["owner_school_count"]["national"]==2,
      "Census should show exactly two national compulsory schools in FY2018")
comp2018=next((r for r in secondary["entries"] if r["fiscal_year"]==2018),None)
check(comp2018 is not None,"FY2018 secondary school source required")
if comp2018 is not None:
    check(sha_matches(comp2018["archive_path"],comp2018["original_source_sha256"]),
          "Archived original 181 SHA mismatch")
    check(comp2018["sheets"][0]["first_10_rows"]["W9"]=="1433",
          "2018 original table181 national stage source cell W9 mismatch")
source_school={}
for schooltype in ("elementary","junior_high"):
    entry=next((r for r in school["owner_source_records"] if r["school"]==schooltype and r["owner"]=="national"),None)
    check(entry is not None,f"FY2018 source school national {schooltype} missing")
    if entry:
        path=f'data/raw/education/c01/school_basic_2017_2021/2018_{schooltype}_statInfId_{entry["official_file_id"]}_original.xlsx'
        check(sha_matches(path,entry["sha256"]),f"Original table48/75 SHA mismatch: {path}")
        source_school[schooltype]=entry
check(national_qa["stage_1_to_6_direct"]==983 and national_qa["stage_7_to_9_direct"]==619,
      "Two original national school stage totals changed")
check(mext["source_years"]["2018"]["national"]==1602,"MEXT whole school national owner total changed")
check(sum(f["school_total"] for f in archive["original_school_sources"])==1602,
      "Archived source total of both schools must be 1602")
check(sum(national_qa["national_grade_1_to_9_direct_from_school_originals"])==1602,
      "Nine-grade school original sum must be 1602")
target={(2018,"elementary","national"):{"school_only":37837,"compulsory_stage":983,"secondary_stage":0,"c01":38820},
        (2018,"junior_high","national"):{"school_only":29639,"compulsory_stage":619,"secondary_stage":1433,"c01":31691}}
rows=[]
promoted=[]
for orig in old["owner_rows"]:
    row=dict(orig)
    key=(row["year"],row["school_type"],row["school_ownership"])
    if key in target:
        expected=target[key]
        entry=source_school.get(row["school_type"])
        check(entry is not None and entry["F9"]==expected["school_only"],f"{key}: national school-only total source wrong")
        check(sum(expected[c] for c in ("school_only","compulsory_stage","secondary_stage"))==expected["c01"],
              f"{key}: original additive stage wrong")
        check(row["published_C01_enrollment"]==expected["c01"],f"{key}: published C01 denominator altered")
        check(row["original_school_stage_component_verified"] is False and
              row["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED",
              f"{key}: prior v8 row not HOLD")
        row["original_school_stage_component_verified"]=True
        row["source_status"]="DIRECT_SOURCE_STAGE_COMPLETE"
        row["full_stage_direct_primary_source_provenance"]="FY2018 tables 48/75 and 181 original XLSX; both Kyoto/Fukui university nine-grade original PDFs with SHA256"
        row["school_component_original"]=expected
        row["source_original_university_pdf_sha256"]={a["institution"]:a["sha256"] for a in archive["original_school_sources"]}
        row["source_promotion_recorded_at_jst"]=now
        promoted.append(key)
    rows.append(row)
direct=sum(r["original_school_stage_component_verified"] is True for r in rows)
held=len(rows)-direct
check(set(promoted)==set(target),"Must promote exactly FY2018 elementary/junior national")
check(direct==46 and held==18,"Expected 46 direct and 18 remaining holds")
check(sum(r["original_school_stage_component_verified"] for r in rows if r["year"]==2018)==6,
      "FY2018 must have six direct owner cases out of eight")
check(all(r["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for r in rows if r["year"]==2018),
      "Do not enable downstream analysis")
summary={str(y):{"direct":sum(x["year"]==y and x["original_school_stage_component_verified"] for x in rows),
                 "held":sum(x["year"]==y and not x["original_school_stage_component_verified"] for x in rows)}
         for y in range(2017,2025)}
result={**old,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v9",
        "recorded_at_jst":now,"owner_rows":rows,"year_summary":summary,
        "direct_independent_school_stage_source_cases":direct,
        "independent_school_stage_source_holds":held,
        "verification_scope_v9":{"baseline_v8": "c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json",
        "new_direct_cases":[{"year":y,"school_type":s,"ownership":o} for y,s,o in promoted],
        "original_pdf_shas":{f["institution"]:f["sha256"] for f in archive["original_school_sources"]},
        "unverified_private_and_other_national_cases":held,
        "partial_dataset_2018_national_owner_source":False,
        "rate_trend_and_causal_analysis_allowed":False},
        "checks_total":checks,"errors":errors,"passed":not errors,
        "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
fname=BASE/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v9_20261201.json"
fname.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
document=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V9_20261201.md"
lines=["# C01 2017–2024 school stage independent primary source coverage v9","",
       f"Recorded (JST): {now}",f"QA: {checks} checks; {len(errors)} errors; {'PASS' if not errors else 'FAIL'}",
       "","Earlier v8 is retained as a historical audit snapshot (44 direct, 20 held).",
       f"New v9: **{direct}/64 directly verified; {held} held**.",
       "","## FY2018 newly verified national owner stage components",
       "| C01 stage | School Basic Survey school-only direct | University original compulsory stage direct | Secondary school national original | C01 enrollment |",
       "|---|---:|---:|---:|---:|"]
for key,value in target.items():
    lines.append(f'| {key[1]} | {value["school_only"]} | {value["compulsory_stage"]} | {value["secondary_stage"]} | {value["c01"]} |')
lines+=["","## Original university PDF SHA256 source files"]
for a in archive["original_school_sources"]:
    lines.append(f'- {a["institution"]}: \`{a["sha256"]}\` — {a["url"]}')
lines+=["","Source corroboration: the combined nine original university grades match FY2018 table102 all minus public in each grade; residual cells are corroboration only, not direct original owner-grade source.",
        "The 2018 table95 original lists two national compulsory schools, and the two audited university schools account for their full MEXT national total 1,602.",
        "**The COVID-19 absence definition series break remains unresolved. No rate, cross-year trend or causal analysis is allowed.**"]
if errors:lines+=["","## Errors"]+[f"- {e}" for e in errors]
document.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"checks":checks,"passed":not errors,"errors":errors,
                 "direct":direct,"held":held,"promoted":promoted},ensure_ascii=False))
if errors:raise SystemExit(1)
