#!/usr/bin/env python3
"""C01 versioned v12 gate: verify FY2020 national four schools direct original grades.
Never treat all-public residual as national when 2020 private school pupils exist.
Preserve v11 historical gate unmodified; all rates and causal estimates HOLD.
"""
import hashlib,json,zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
def read(n):return json.loads((BASE/n).read_text(encoding="utf-8"))
v11=read("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v11_20261201.json")
audit=read("c01_fy2020_four_national_compulsory_direct_grade_original_pdf_sha_audit_20261201.json")
gov=read("c01_fy2020_gifu_shimane_original_workbooks_acquisition_qa_20261201.json")
orig=read("c01_fy2017_2021_school_basic_exact_individual_source_ids_20261201.json")
secondary=read("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
mext=read("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
count=read("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
time=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def sha_valid(path,sha):
    p=ROOT/path
    return bool(p.is_file() and sha and hashlib.sha256(p.read_bytes()).hexdigest()==sha)
def original_f9(path,expected):
    ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(ROOT/path) as z:
        for n in z.namelist():
            if not n.startswith("xl/worksheets/sheet") or not n.endswith(".xml"):continue
            root=ET.fromstring(z.read(n))
            c=root.find(".//m:sheetData/m:row/m:c[@r='F9']/m:v",ns)
            if c is not None and c.text==str(expected):return True
    return False
check(v11["passed"] is True and not v11["errors"],"v11 baseline invalid")
check(v11["direct_independent_school_stage_source_cases"]==50 and v11["independent_school_stage_source_holds"]==14,"v11 baseline not 50/64")
check(audit["passed"] is True and not audit["errors"] and audit["checks_total"]>=34,"2020 4 national source PDFs not completely verified")
check(audit["eligible_two_national_C01_stage_cases"]==2,"2020 national components not eligible")
check(len(audit["sources"])==4,"2020 national source census must have four schools")
check(count["years"][3]["owner_school_count"]["national"]==4,"Original MEXT 2020 national institution count not four")
check(mext["source_years"]["2020"]["national"]==3383,"MEXT original national owner full total incorrect")
check(mext["source_years"]["2020"]["private"]==146,"MEXT original private total incorrect")
for x in audit["sources"]:
    path=x["original_archive_path"] if x["region"]=="Shimane" else x["original_archive_path"]
    check(sha_valid(path,x["original_sha256"]),f'Original SHA256 invalid: {x["name"]}')
    if x["region"]!="Shimane":
        check(x["source_validation"]=="PASS_DIRECT_ORIGINAL_PDF_SHA_AND_GRADE_SEQUENCE",
              f'Grade original not directly verified: {x["name"]}')
    else:
        check(x["verified"]=="DIRECT_ORIGINAL_GRADE_OWNER_SHEET52_E5_TO_AC5",
              "Shimane original grade sheet not directly verified")
check(sum(x["total"] for x in audit["sources"])==3383,"4 official original school totals not 3383")
check(audit["national_early_1_to_6"]==1966 and audit["national_late_7_to_9"]==1417,
      "2020 original nine-grade national stage counts changed")
check(audit["all_minus_public_residual_is_national_plus_private"] is True and
      sum(audit["private_2020_grade_residual_arithmetic_not_direct"])==146,
      "Do not mislabel private 146 as national")
for school,expected in (("elementary",36622),("junior_high",27701)):
    row=next((x for x in orig["entries"] if x["fiscal_year"]==2020 and x["school"]==school),None)
    check(row is not None,"Missing original school-only source 2020: "+school)
    if row:
        check(sha_valid(row["archive_path"],row["original_sha256"]),"School-only SHA mismatch: "+school)
        check(original_f9(row["archive_path"],expected),"School-only original FY2020 national F9 missing: "+school)
sec=next((x for x in secondary["sources"] if x["year"]==2020),None)
check(sec is not None,"2020 original secondary school source missing")
if sec:
    check(sha_valid(sec["archive_path"],sec["original_sha256"]),"2020 original secondary school 181 SHA mismatch")
    check(sec["sheets"][0]["first12"]["W9"]=="1431","2020 national secondary grade original source W9 changed")
expected={(2020,"elementary","national"):{"school_only":36622,"compulsory":1966,"secondary":0,"C01":38588},
          (2020,"junior_high","national"):{"school_only":27701,"compulsory":1417,"secondary":1431,"C01":30549}}
rows=[];new=[]
for r in v11["owner_rows"]:
    x=dict(r)
    key=(x["year"],x["school_type"],x["school_ownership"])
    if key in expected:
        t=expected[key]
        check(x["original_school_stage_component_verified"] is False and x["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED","Previous national 2020 stage not held: "+str(key))
        check(t["school_only"]+t["compulsory"]+t["secondary"]==t["C01"]==x["published_C01_enrollment"],"Full stage source original total wrong: "+str(key))
        x["original_school_stage_component_verified"]=True
        x["source_status"]="DIRECT_SOURCE_STAGE_COMPLETE"
        x["source_promotion_recorded_at_jst"]=time
        x["source_original_component_count"]=t
        x["source_full_component_description"]="2020 original school48/75 + four national school original grades (Gifu prefecture PDF, Shimane government XLSX, Kyoto and Fukui university PDFs) + secondary181"
        x["university_and_prefecture_source_sha256"]={s["name"]:s["original_sha256"] for s in audit["sources"]}
        new.append(key)
    rows.append(x)
direct=sum(r["original_school_stage_component_verified"] is True for r in rows)
held=len(rows)-direct
check(len(rows)==64 and direct==52 and held==12,"v12 exact 52/64 direct 12 HOLD required")
check(len(new)==2,"Only 2020 national elementary/junior may be newly promoted")
check(all(r["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for r in rows if r["year"]==2020),
      "No rate trend or causal analysis allowed")
check(all(r["original_school_stage_component_verified"]==prior["original_school_stage_component_verified"]
          for r,prior in zip(rows,v11["owner_rows"])
          if (r["year"],r["school_type"],r["school_ownership"]) not in expected),
      "Unaudited source gate rows changed")
summary={str(y):{"direct":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
                 "held":sum(r["year"]==y and not r["original_school_stage_component_verified"] for r in rows)}
         for y in range(2017,2025)}
result={**v11,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v12",
        "recorded_at_jst":time,"owner_rows":rows,"year_summary":summary,
        "direct_independent_school_stage_source_cases":direct,
        "independent_school_stage_source_holds":held,
        "source_grade_owner_direct_census_holds_2017_2021":held,
        "verification_scope_v12":{"prior_gate":"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v11_20261201.json",
          "newly_verified":[{"year":y,"school":s,"owner":o} for y,s,o in new],
          "2020_four_direct_sources_sha256":{r["name"]:r["original_sha256"] for r in audit["sources"]},
          "all_public_residual_cannot_be_treated_as_national":True,
          "private_national_2020_grade_source_complete":False,
          "rate_crossyear_causal_permitted":False},
        "checks_total":checks,"errors":errors,"passed":not errors,
        "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
path=BASE/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v12_20261201.json"
path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V12_20261201.md"
lines=["# C01 2017–2024 school-stage original ownership source gate v12","",
       f"Recorded JST: {time}",f"QA checks: {checks}; errors: {len(errors)}; PASS: {not errors}",
       "","**52/64 directly source verified; 12 HOLD.** Old v11 50/64 remains historical.","",
       "| FY2020 national stage | Ordinary school original | Compulsory stage four-school direct | Secondary school early original | Published C01 original |",
       "|---|---:|---:|---:|---:|"]
for key,t in expected.items():
    lines.append(f'| {key[1]} | {t["school_only"]} | {t["compulsory"]} | {t["secondary"]} | {t["C01"]} |')
lines.extend(["","The 2020 MEXT all-minus-public nine-grade residual includes **146 private compulsory pupils**; it is not the national original owner series.",
 "Direct national grade sources: official Gifu prefecture 2020 yearbook table21-3; Shimane prefecture 2020 compulsory final XLSX; Kyoto and Fukui original university PDFs.",
 "National four direct school grade totals matched 3,383 in MEXT ownership total.",
 "","### Original primary SHA256"])
for x in audit["sources"]:
    lines.append(f'- {x["name"]}: {x["original_sha256"]}')
lines+=["","### New gate by fiscal year"]
for y in range(2017,2025):
    lines.append(f'- FY{y}: {summary[str(y)]["direct"]}/8 original direct source verified')
lines+=["","No nonattendance rate, cross-year trend or causal inference is permitted until pandemic year definition/coverage gaps are resolved."]
if errors:lines+=["","## QA failures"]+["- "+str(e) for e in errors]
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":time,"checks":checks,"passed":not errors,"errors":errors,
                  "direct":direct,"holds":held,"promoted":new},ensure_ascii=False))
if errors:raise SystemExit(1)
