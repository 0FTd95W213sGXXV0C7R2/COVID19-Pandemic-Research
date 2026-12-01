#!/usr/bin/env python3
"""C01 FY2017–2019 private compulsory-school *structural absence* primary QA.

No private compulsory schools existed in these three years in original
School Basic Survey table 95. Hence pupils in private compulsory schools
are structurally zero, even though MEXT displays a DASH rather than a
directly printed numeric zero. The QA keeps direct grade-cell coverage
separate from source-complete structural-absence coverage.
"""
import hashlib
import json
import unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
def load(name):
    return json.loads((BASE/name).read_text(encoding="utf-8"))
def sha_ok(path,sha):
    p=ROOT/path
    return bool(p.is_file() and sha and hashlib.sha256(p.read_bytes()).hexdigest()==sha)
def owner(s):
    return "".join(unicodedata.normalize("NFKC",str(s or "")).split())
def source_cell(path,source_type):
    book=load_workbook(ROOT/path,read_only=True,data_only=True)
    for sheet in book.worksheets:
        if source_type=="school_only":
            marker=owner(sheet["C3"].value)
            if "私立" in marker and (sheet.title.startswith("48") or sheet.title.startswith("75")):
                value=sheet["F9"].value
                if isinstance(value,(int,float)):return int(value),sheet.title,"F9"
        elif source_type=="secondary":
            if "私立" in owner(sheet["T3"].value) and sheet.title.startswith("181"):
                value=sheet["W9"].value
                if isinstance(value,(int,float)):return int(value),sheet.title,"W9"
    raise ValueError("Original private owner source cell was not located: "+str(path))
v13=load("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v13_20261201.json")
source95=load("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=load("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
comp=load("c01_fy2017_2021_national_private_stage_components_scope_arithmetic_20261201.json")
year17=load("c01_fy2017_2021_school_basic_exact_individual_source_ids_20261201.json")
year18=load("c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json")
year19=load("c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json")
sec17=load("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
sec1819=load("c01_fy2017_2019_secondary_181_original_short_archive_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0
errors=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
check(v13["passed"] and not v13["errors"],"Existing v13 gate must be PASS")
check(v13["direct_independent_school_stage_source_cases"]==56
      and v13["independent_school_stage_source_holds"]==8,"Expected v13 56 direct / 8 direct-grade holds")
check(source95["passed"] and source95["source_checks"]>=1100,"Government table95 source checks incomplete")
check(mext["validation"]["passed"],"MEXT national owner original source QA incomplete")
check(len(v13["owner_rows"])==64,"C01 source universe must be 64 rows")
expected_school={2017:{"elementary":77453,"junior_high":239400},
                 2018:{"elementary":77779,"junior_high":238326},
                 2019:{"elementary":78181,"junior_high":239106}}
expected_secondary={2017:3509,2018:3481,2019:3583}
originals=[]
for y in (2017,2018,2019):
    count=next(x for x in source95["years"] if x["year"]==y)
    release=mext["source_years"][str(y)]
    orig95=f'data/raw/education/c01/school_basic_2017_2021/{y}_compulsory_education_schoolcount_95_statInfId_{count["official_stat_inf_id"]}_original.xlsx'
    check(sha_ok(orig95,count["original_sha256"]),f"{y}: original table95 XLSX sha invalid")
    check(count["owner_school_count"]["private"]==0,f"{y}: original private compulsory school count not 0")
    check(count["owner_school_count"]["all"]==count["owner_school_count"]["national"]+count["owner_school_count"]["public"],
          f"{y}: table95 school count partition differs")
    check(release["private"] is None and release["private_display"]=="—",f"{y}: original MEXT private dash not preserved")
    check(release["private_schools"]==0,f"{y}: MEXT official private school count differs")
    check(release["all"]==release["national"]+release["public"],f"{y}: original all, national, public whole-school enrollment mismatch")
    check(release["national_schools"]==count["owner_school_count"]["national"],f"{y}: MEXT and table95 national school counts disagree")
    originals.append({"year":y,"school":"compulsory_education","owner":"private","source_file":orig95,
                      "sha256":count["original_sha256"],"official_source_url":release["url"],
                      "direct_original_private_school_count":0,
                      "private_enrollment_pupils_1_to_9_structural_zero":True,
                      "independent_direct_grade_cells":False,
                      "school_zero_is_primary_source":True,
                      "government_table95_cell":count["original_total_cells"]["private"],
                      "MEXT_published_owner_total_cell":"DASH_NOT_DIRECT_ZERO",
                      "MEXT_published_total_equals_national_plus_public":True})
    if y==2017:
        srcs={s:next(x for x in year17["entries"] if x["fiscal_year"]==2017 and x["school"]==s) for s in ("elementary","junior_high")}
        files={s:{"archive_path":srcs[s]["archive_path"],"sha256":srcs[s]["original_sha256"]} for s in srcs}
    elif y==2018:
        files={}
        for s in ("elementary","junior_high"):
            x=next(k for k in year18["owner_source_records"] if k["school"]==s and k["owner"]=="private")
            files[s]={"archive_path":str((RAW/f'{y}_{s}_statInfId_{x["official_file_id"]}_original.xlsx').relative_to(ROOT)),
                      "sha256":x["sha256"]}
    else:
        files={s:{"archive_path":x["archive_path"],"sha256":x["original_sha256"]}
              for s in ("elementary","junior_high")
              for x in year19["originals"] if x["school"]==s}
    for stage in ("elementary","junior_high"):
        file=files[stage]
        check(sha_ok(file["archive_path"],file["sha256"]),f"{y}/{stage}: private school-only source SHA missing/changed")
        try:
            value,sheet,cell=source_cell(file["archive_path"],"school_only")
            check(value==expected_school[y][stage],f"{y}/{stage}: direct private school-only enrollment F9 differs")
        except Exception as e:
            check(False,f"{y}/{stage}: "+str(e))
            value,sheet,cell=None,None,None
        originals.append({"year":y,"school":stage,"owner":"private","source_file":file["archive_path"],
                          "sha256":file["sha256"],"direct_private_school_only_students":value,
                          "original_sheet":sheet,"original_cell":cell})
    if y==2017:
        sec=next(x for x in sec17["sources"] if x["year"]==2017)
        secpath,secsha=sec["archive_path"],sec["original_sha256"]
    else:
        sec=next(x for x in sec1819["entries"] if x["fiscal_year"]==y)
        secpath,secsha=sec["archive_path"],sec["original_source_sha256"]
    check(sha_ok(secpath,secsha),f"{y}: original secondary school table181 SHA invalid")
    try:
        value,sheet,cell=source_cell(secpath,"secondary")
        check(value==expected_secondary[y],f"{y}: direct private secondary-school early original W9 differs")
    except Exception as e:
        check(False,f"{y}: secondary "+str(e));value,sheet,cell=None,None,None
    originals.append({"year":y,"school":"secondary_early","owner":"private",
                      "source_file":secpath,"sha256":secsha,"direct_private_secondary_early_students":value,
                      "original_sheet":sheet,"original_cell":cell})
    for stage in ("elementary","junior_high"):
        case=next(x for x in comp["cases"] if x["year"]==y and x["owner"]=="private" and x["school_type"]==stage)
        from_v13=next(x for x in v13["owner_rows"] if x["year"]==y and x["school_ownership"]=="private" and x["school_type"]==stage)
        s=expected_school[y][stage]
        secval=expected_secondary[y] if stage=="junior_high" else 0
        check(case["compulsory_component_arithmetic_only"]==0,
              f"{y}/{stage}: historical compulsory private 0 component changed")
        check(case["government_published_school_only_direct"]==s,
              f"{y}/{stage}: private school-only component changed")
        check(case["secondary_early_component_prior_original_reported"]==secval,
              f"{y}/{stage}: private secondary early original component changed")
        check(from_v13["published_C01_enrollment"]==s+secval,
              f"{y}/{stage}: published C01 enrollment differs from original components")
        check(from_v13["original_school_stage_component_verified"] is False,
              f"{y}/{stage}: historical source already direct original")
        check(from_v13["statistical_adoption"]=="HOLD_DEFINITION_BREAK",
              f"{y}/{stage}: rates have been unblocked unexpectedly")
rows=[]
certified=[]
for orig in v13["owner_rows"]:
    row=dict(orig)
    if row["year"] in (2017,2018,2019) and row["school_ownership"]=="private":
        row["structural_absence_from_primary_school_count_certified"]=True
        row["source_complete_via_original_structural_zero"]=True
        row["owner_grade_cells_directly_published"]=False
        row["source_proof_class"]="ORIGINAL_ZERO_PRIVATE_COMPULSORY_SCHOOLS_NOT_NUMERIC_GRADE_ZERO"
        row["source_status"]="SOURCE_COMPLETE_STRUCTURAL_ZERO_OWNER_SCHOOL"
        row["structural_zero_recorded_at_jst"]=now
        certified.append({"year":row["year"],"school_type":row["school_type"],"owner":"private"})
    else:
        row["source_complete_via_original_structural_zero"]=False
    rows.append(row)
check(len(certified)==6,"Exactly six FY2017-19 private owner-stage structural-zero cases certified")
direct=sum(r["original_school_stage_component_verified"] is True for r in rows)
structural=sum(r["source_complete_via_original_structural_zero"] is True for r in rows)
unresolved=len(rows)-direct-structural
check(direct==56 and structural==6 and unresolved==2,
      "Expected 56 direct-grade source, 6 original school-zero certified, 2 unresolved")
check(all(not r["source_complete_via_original_structural_zero"] or not r["original_school_stage_component_verified"]
          for r in rows),"Direct-grade and original structural-zero proofs must be disjoint")
check(all(r["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for r in rows),"Rates must remain HOLD")
yearly={str(y):{"direct_grade_or_original":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
               "structural_zero_original":sum(r["year"]==y and r["source_complete_via_original_structural_zero"] for r in rows),
               "unresolved":sum(r["year"]==y and not r["original_school_stage_component_verified"] and not r["source_complete_via_original_structural_zero"] for r in rows)}
        for y in range(2017,2025)}
out={**v13,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v14",
     "recorded_at_jst":now,"owner_rows":rows,
     "direct_independent_school_stage_source_cases":direct,
     "independent_school_stage_source_holds":len(rows)-direct,
     "additional_original_structural_zero_source_certified":structural,
     "source_complete_via_direct_or_original_structural_zero":direct+structural,
     "source_unresolved_count_excluding_structural_zero":unresolved,
     "year_summary_v14":yearly,
     "verification_scope_v14":{"baseline_v13":"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v13_20261201.json",
       "new_structural_zero_source_certifications":certified,
       "proof_type":"original direct school count=0, MEXT owner total dash, MEXT all=public+national, original 48/75 private F9 and original 181 private W9",
       "warning":"Six private grade counts are STRUCTURALLY ZERO, NOT original grade cells printed as numeric 0. Do not describe 62 as independently directly printed grade records.",
       "remaining_unresolved":[{"year":2021,"school_type":"elementary","owner":"national"},
                               {"year":2021,"school_type":"junior_high","owner":"national"}],
       "rates_trends_causal_permitted":False},
     "structural_zero_original_source_archive":originals,
     "checks_total":checks,"errors":errors,"passed":not errors,
     "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
path=BASE/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v14_20261201.json"
path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V14_20261201.md"
lines=["# C01 source completeness v14: pre-2020 original private-school structural absence","",
       f"Recorded JST: {now}; checks: {checks}; errors: {len(errors)}; PASS: {not errors}","",
       "**56 direct-original stage cases + 6 original school-count structural-zero cases = 62/64 source-complete; 2 unresolved.**",
       "The separately tracked 56 directly verified source cases stay unchanged; the historical direct-only 8 holds include 6 now certified structural-zero cases.",
       "","## FY2017–2019 certified source boundaries",
       "| FY | Private compulsory schools (original table95) | MEXT private owner count | Private compulsory 1–9 stage component | Private school-only elementary | Private school-only junior | Private secondary early |",
       "|---|---:|---|---|---:|---:|---:|"]
for y in (2017,2018,2019):
    lines.append(f'| {y} | 0 | published dash (not numeric 0) | STRUCTURAL ZERO (not printed grade cells) | {expected_school[y]["elementary"]} | {expected_school[y]["junior_high"]} | {expected_secondary[y]} |')
lines+=["","**Provenance:** each year's MEXT original table95 lists zero private compulsory schools. MEXT direct all, national, public nine-grade totals are additive with no private institution. The private-only ordinary school headcounts are from original table48/75 and private secondary early is from original table181.",
        "","**Important:** 2017–2019 private compulsory school enrollment '0' is a structural implication of the primary school count of 0, NOT a direct observed numerical grade population cell.",
        "The two remaining unsourced C01 ownership stage rows are the 2021 national elementary and junior-high stages.",
        "Cross-year nonattendance rates, trend comparison, causal analysis remain HOLD.",
        "","## Primary source references"]
for entry in originals:
    if entry.get("school")=="compulsory_education":
        lines.append(f'- {entry["year"]}: {entry["official_source_url"]} (table95 SHA256 {entry["sha256"]})')
if errors:lines+=["","## Verification errors"]+["- "+e for e in errors]
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"checks":checks,"passed":not errors,
                  "errors":errors,"direct":direct,"structural":structural,
                  "source_complete":direct+structural,"unresolved":unresolved},ensure_ascii=False))
if errors:raise SystemExit(1)
