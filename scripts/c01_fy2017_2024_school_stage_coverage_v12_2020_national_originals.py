#!/usr/bin/env python3
"""C01 source completeness v12: promote FY2020 national stages only after SHA checks.

The privately-owned FY2020 compulsory school has 146 pupils and remains HOLD.
Do not promote 'all minus public': this includes BOTH national and private.
"""
import hashlib
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
def load(name):
    return json.loads((BASE/name).read_text(encoding="utf-8"))
def sha_ok(path,hash_value):
    f=ROOT/path
    return f.is_file() and bool(hash_value) and hashlib.sha256(f.read_bytes()).hexdigest()==hash_value
def get_original_national_f9(path):
    """Read authoritative F9 directly from national source sheet; no derived cells."""
    ns={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(ROOT/path) as z:
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            s=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in v.findall(".//x:t",ns)) for v in s.findall("x:si",ns)]
        for name in sorted(x for x in z.namelist() if x.startswith("xl/worksheets/sheet") and x.endswith(".xml")):
            doc=ET.fromstring(z.read(name))
            cells={}
            for c in doc.findall(".//x:sheetData/x:row/x:c",ns):
                target=c.attrib.get("r","")
                if target not in ("C3","F9"):continue
                typ=c.attrib.get("t","")
                v=c.find("x:v",ns)
                if typ=="inlineStr":cells[target]="".join(w.text or "" for w in c.findall(".//x:is/x:t",ns))
                elif v is not None and v.text is not None:cells[target]=shared[int(v.text)] if typ=="s" else v.text
            if "国" in cells.get("C3","") and "立" in cells.get("C3","") and "F9" in cells:
                return int(cells["F9"])
    raise ValueError("National ownership original sheet C3/F9 not found: "+str(path))
old=load("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v11_20261201.json")
src=load("c01_fy2020_four_national_compulsory_direct_grade_original_pdf_sha_audit_20261201.json")
reg=load("c01_fy2020_four_national_compulsory_grade_original_source_register_20261201.json")
table=load("c01_fy2017_2021_school_basic_exact_individual_source_ids_20261201.json")
secondary=load("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
mext=load("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
count=load("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def check(flag,msg):
    global checks
    checks+=1
    if not flag:errors.append(msg)
check(old["schema"]=="c01_fy2017_2024_school_stage_scope_owner_original_coverage_v11","v11 schema changed")
check(old["passed"] is True and not old["errors"],"v11 source audit failed")
check(old["direct_independent_school_stage_source_cases"]==50 and old["independent_school_stage_source_holds"]==14,"v11 50/64 baseline changed")
check(src["passed"] is True and not src["errors"] and src["checks_total"]>=34,"Four 2020 original national school source QA not PASS")
check(len(src["sources"])==4 and set(x["region"] for x in src["sources"])=={"Gifu","Shimane","Kyoto","Fukui"},
      "2020 direct national school originals must enumerate all four distinct source schools")
check(count["years"][3]["owner_school_count"]["national"]==4,"2020 national compulsory school count source changed")
check(count["years"][3]["owner_school_count"]["private"]==1,"2020 private compulsory school count source changed")
check(mext["source_years"]["2020"]["national"]==3383 and mext["source_years"]["2020"]["private"]==146,
      "2020 owner total original source changed")
check(src["national_early_1_to_6"]==1966 and src["national_late_7_to_9"]==1417,
      "2020 national 9-grade stage totals from originals changed")
check(src["national_direct_grade_1_to_9"]==[322,331,330,326,329,328,437,483,497],
      "2020 direct national grade originals changed")
check(src["private_2020_grade_residual_arithmetic_not_direct"]==[27,21,19,17,19,16,27,0,0],
      "Private original grade residual was modified or treated as source")
check(src["all_minus_public_residual_is_national_plus_private"] is True,
      "2020 all-public owner category must include private; do NOT equate to national")

pdfs=[]
for s in src["sources"]:
    ident=s["name"]
    status=s.get("source_validation",s.get("verified",""))
    check(status.startswith("PASS") or status.startswith("DIRECT_ORIGINAL"),
          "2020 school original source verification incomplete: "+ident)
    path=s.get("original_archive_path")
    hash_value=s.get("original_sha256")
    check(bool(path) and sha_ok(path,hash_value),
          "2020 school original SHA invalid: "+ident)
    check(len(s["grade"])==9 and sum(s["grade"])==s["total"],
          "2020 school nine directly published grade cells fail total: "+ident)
    pdfs.append({"institution":ident,"region":s["region"],"sha256":hash_value,"archive_path":path})
check(sum(s["total"] for s in src["sources"])==3383,
      "Four direct school whole totals must equal national owner total")
for i,row in enumerate(reg["grade_rows"]):
    check(row["grade"]==i+1 and row["four_school_national_direct"]==src["national_direct_grade_1_to_9"][i],
          f"FY2020 original grade transcript mismatch: grade {i+1}")
    check(row["private_residual_arithmetic_only"]==src["private_2020_grade_residual_arithmetic_not_direct"][i],
          f"FY2020 non-direct private grade residual mismatch: grade {i+1}")

direct_school={}
for name,total in (("elementary",36622),("junior_high",27701)):
    row=next((r for r in table["entries"] if r["fiscal_year"]==2020 and r["school"]==name),None)
    check(row is not None,"2020 school original missing "+name)
    if row is None:continue
    check(sha_ok(row["archive_path"],row["original_sha256"]),
          "2020 government original table48/75 SHA mismatch "+name)
    try:
        n=get_original_national_f9(row["archive_path"])
        check(n==total,"FY2020 national direct original F9 differs "+name+": "+str(n))
        direct_school[name]=n
    except Exception as exc:
        check(False,str(exc))
sec=next((r for r in secondary["sources"] if r["year"]==2020),None)
check(sec is not None,"2020 government secondary table181 source absent")
if sec:
    check(sha_ok(sec["archive_path"],sec["original_sha256"]),"2020 secondary181 original SHA failed")
    check(str(sec["sheets"][0]["first12"]["W9"])=="1431","2020 national secondary original W9 changed")

targets={(2020,"elementary","national"):{"school_only":36622,"compulsory_direct":1966,
                                          "secondary_early":0,"C01_total":38588},
         (2020,"junior_high","national"):{"school_only":27701,"compulsory_direct":1417,
                                          "secondary_early":1431,"C01_total":30549}}
rows=[];promoted=[]
for v in old["owner_rows"]:
    row=dict(v)
    key=(row["year"],row["school_type"],row["school_ownership"])
    if key in targets:
        t=targets[key]
        check(v["original_school_stage_component_verified"] is False and v["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED",
              "Previously non-HOLD 2020 case cannot be promoted "+str(key))
        check(row["published_C01_enrollment"]==t["C01_total"],
              "C01 published original school-stage mismatch "+str(key))
        check(sum(z for k,z in t.items() if k!="C01_total")==t["C01_total"],
              "2020 additive source components mismatch "+str(key))
        check(direct_school.get(row["school_type"])==t["school_only"],
              "2020 national school-only source missing "+str(key))
        row["original_school_stage_component_verified"]=True
        row["source_status"]="DIRECT_SOURCE_STAGE_COMPLETE"
        row["full_stage_direct_primary_source_provenance"]="2020 national original government school-only tables48/75 and secondary181, Gifu 21-3 national grade PDF, Shimane national grade original XLSX, Kyoto/Fukui original university grade PDFs, all SHA256 verified"
        row["school_component_original"]=t
        row["source_original_sha256s"]={r["institution"]:r["sha256"] for r in pdfs}
        row["source_promotion_recorded_at_jst"]=now
        promoted.append(key)
    rows.append(row)
direct=sum(r["original_school_stage_component_verified"] is True for r in rows)
held=len(rows)-direct
check(len(rows)==64,"C01 stage source universe changed")
check(set(promoted)==set(targets),"Only two national 2020 owner stage components may be promoted")
check(direct==52 and held==12,"Expected 52 direct, 12 HOLD in FY2017–24")
check(sum(r["year"]==2020 and r["original_school_stage_component_verified"] for r in rows)==6,
      "FY2020 must have six direct source cases, two private still HOLD")
check(all(not r["original_school_stage_component_verified"] for r in rows if r["year"]==2020 and r["school_ownership"]=="private"),
      "2020 private original source not yet found — do not promote")
check(all(r["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for r in rows if r["year"]==2020),
      "Cross-year analyses must stay HOLD")
check(all(r["original_school_stage_component_verified"]==prior["original_school_stage_component_verified"]
          for r,prior in zip(rows,old["owner_rows"])
          if (r["year"],r["school_type"],r["school_ownership"]) not in targets),
      "Nonpromoted case changed unexpectedly")
yearly={str(y):{"direct":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
                "held":sum(r["year"]==y and not r["original_school_stage_component_verified"] for r in rows)}
        for y in range(2017,2025)}
out={**old,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v12",
     "recorded_at_jst":now,"owner_rows":rows,"year_summary":yearly,
     "direct_independent_school_stage_source_cases":direct,
     "independent_school_stage_source_holds":held,
     "source_grade_owner_direct_census_holds_2017_2021":held,
     "verification_scope_v12":{"prior_version":"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v11_20261201.json",
        "newly_source_promoted":[{"year":y,"school_type":s,"owner":o} for y,s,o in promoted],
        "four_original_school_source_sha256":{r["institution"]:r["sha256"] for r in pdfs},
        "2020_national_nine_grades_direct":src["national_direct_grade_1_to_9"],
        "2020_private_ownership_still_requires_direct_original_grade_cells":True,
        "private_2020_all_public_minus_national_residual_is_not_primary":True,
        "rates_and_causal_analysis_allowed":False},
     "checks_total":checks,"errors":errors,"passed":not errors,
     "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
DEST=BASE/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v12_20261201.json"
DEST.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
DOC=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V12_20261201.md"
lines=["# C01 FY2017–24 source completeness v12: FY2020 national owner verified","",
       f"Recorded JST: {now}",f"Checks: {checks}; errors: {len(errors)}; passed: {not errors}",
       "","**52/64 directly verified; 12 HOLD.** v11 50/64 is preserved.",
       "","## FY2020 national original component reconciliation",
       "| C01 stage | MEXT original school-only | Four original school 1–6 / 7–9 | Secondary course national | Official C01 denominator |",
       "|---|---:|---:|---:|---:|"]
for (_,level,_),t in targets.items():
    lines.append(f'| {level} | {t["school_only"]} | {t["compulsory_direct"]} | {t["secondary_early"]} | {t["C01_total"]} |')
lines+=["","## Source hashes"]
for p in pdfs:lines.append(f'- {p["institution"]}: \`{p["sha256"]}\` — {p["archive_path"]}')
lines+=["","2020 all-minus-public compulsory school enrollment is **not national only**; it includes 146 private pupils. Private original grade sources remain HOLD.",
        "2020 national owner grade originals were directly published by Kyoto/Fukui universities and Shimane/Gifu prefectural government (same underlying School Basic Survey census).",
        "","## Year-by-year gate"]
for y in range(2017,2025):lines.append(f'- {y}: direct {yearly[str(y)]["direct"]}/8, HOLD {yearly[str(y)]["held"]}')
lines+=["","No nonattendance rates, cross-year comparisons or causal analysis while definition break remains unresolved."]
if errors:lines+=["","## Verification errors"]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"checks":checks,"errors":errors,"passed":not errors,
                  "direct":direct,"held":held,"promoted":promoted},ensure_ascii=False))
if errors:raise SystemExit(1)
