#!/usr/bin/env python3
"""C01 versioned source gate v10: promote FY2017 NATIONAL stage cells only.
Require both original source files, complete national school census, original
school-only and secondary originals. Preserve v9 as an immutable history.
"""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
def load(name):
    return json.loads((BASE/name).read_text(encoding="utf-8"))
def sha_ok(path,digest):
    p=ROOT/path
    return bool(p.is_file() and digest and hashlib.sha256(p.read_bytes()).hexdigest()==digest)
v9=load("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v9_20261201.json")
source=load("c01_fy2017_national_two_school_direct_original_grade_sha_audit_20261201.json")
school_originals=load("c01_fy2017_2021_school_basic_exact_individual_source_ids_20261201.json")
secondary=load("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
school95=load("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=load("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def check(flag,msg):
    global checks
    checks+=1
    if not flag:errors.append(msg)
check(v9["schema"]=="c01_fy2017_2024_school_stage_scope_owner_original_coverage_v9",
      "Unknown baseline schema")
check(v9["passed"] and not v9["errors"],"Baseline integrity not PASS")
check(v9["direct_independent_school_stage_source_cases"]==46 and v9["independent_school_stage_source_holds"]==18,
      "Baseline must be 46 direct / 18 held")
check(source["passed"] and not source["errors"] and source["checks_total"]>=31,
      "2017 original two-school SHA source audit failed")
check(len(source["grade_comparisons"])==9,"Nine direct owner-grade comparisons required")
check(source["national_school_count_direct_original"]==2 and
      school95["years"][0]["owner_school_count"]["national"]==2,
      "2017 national compulsory school census must have exactly two schools")
check(sha_ok(source["source_kyoto_xlsx"]["path"],source["source_kyoto_xlsx"]["sha256"]),
      "Kyoto prefecture original 19-21 XLSX changed or missing")
pdf=source["source_fukui_pdf"]
check(pdf["verification_status"]=="PASS_SHA256_NATIVE_NINE_GRADE_AND_TOTAL",
      "Fukui original PDF native grade source not directly validated")
check(sha_ok(pdf["archive_path"],pdf["pdf_sha256"]),"Fukui original PDF SHA mismatch")
check(all(r["national_two_school_sum"]==r["published_all_minus_public_arithmetic_corrob"]
          for r in source["grade_comparisons"]), "2017 nine-grade independent corroboration changed")
check(source["national_all_nine_grade_total"]==1620 and
      mext["source_years"]["2017"]["national"]==1620,"2017 MEXT total and both original schools differ")
check(source["national_early_stage_original"]==981 and
      source["national_late_stage_original"]==639,"2017 source stage originals changed")
check(school_originals["no_numeric_inference"] is True,"Original school level source manifest changed")
for school,count in (("elementary",37916),("junior_high",30101)):
    row=next((x for x in school_originals["entries"] if x["fiscal_year"]==2017 and x["school"]==school),None)
    check(row is not None,"Missing direct original 2017 table48/75 source "+school)
    if row:check(sha_ok(row["archive_path"],row["original_sha256"]),
                 "Direct government XLSX school-only source SHA mismatch "+school)
r181=next((x for x in secondary["sources"] if x["year"]==2017),None)
check(r181 is not None,"2017 secondary181 missing")
if r181:
    check(sha_ok(r181["archive_path"],r181["original_sha256"]),
          "2017 secondary original XLSX SHA mismatch")
    check(r181["sheets"][0]["first12"]["W9"]=="1458",
          "2017 national secondary early 181 W9 changed")
targets={(2017,"elementary","national"):{"school_only":37916,"compulsory_early":981,"secondary_early":0,"C01":38897},
         (2017,"junior_high","national"):{"school_only":30101,"compulsory_late":639,"secondary_early":1458,"C01":32198}}
rows=[];promoted=[]
for prior in v9["owner_rows"]:
    row=dict(prior)
    key=(row["year"],row["school_type"],row["school_ownership"])
    if key in targets:
        t=targets[key]
        check(not prior["original_school_stage_component_verified"] and
              prior["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED",
              "Prior 2017 national row not held "+str(key))
        check(sum(v for k,v in t.items() if k not in ("C01",))==t["C01"],
              "Original 2017 national stage sum incorrect "+str(key))
        check(row["published_C01_enrollment"]==t["C01"],
              "C01 original enrollment unexpected "+str(key))
        row["original_school_stage_component_verified"]=True
        row["source_status"]="DIRECT_SOURCE_STAGE_COMPLETE"
        row["full_stage_direct_primary_source_provenance"]="2017 original government school-only tables48/75 and secondary181; Kyoto prefecture 19-21 owner-grade original XLSX; Fukui university original PDF (SHA256)"
        row["school_component_original"]=t
        row["source_original_sha256s"]={
            "Kyoto_prefecture_2017_19_21":source["source_kyoto_xlsx"]["sha256"],
            "Fukui_University_2017":pdf["pdf_sha256"]}
        row["source_promotion_recorded_at_jst"]=now
        promoted.append(key)
    rows.append(row)
check(len(rows)==64,"64 original C01 source rows required")
direct=sum(r["original_school_stage_component_verified"] is True for r in rows)
held=64-direct
check(set(promoted)==set(targets),"Promote exactly two FY2017 national stage cells")
check(direct==48 and held==16,"Expected 48 direct and 16 hold")
check(sum(r["original_school_stage_component_verified"] for r in rows if r["year"]==2017)==6,
      "2017 must have 6/8 direct stages")
check(all(r["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for r in rows if r["year"]==2017),
      "Do not activate rates/causal analysis")
check(all(r["original_school_stage_component_verified"]==old["original_school_stage_component_verified"]
          for r,old in zip(rows,v9["owner_rows"])
          if (r["year"],r["school_type"],r["school_ownership"]) not in targets),
      "Other 62 source stages must remain unchanged")
summary={str(y):{"direct":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
                 "held":sum(r["year"]==y and not r["original_school_stage_component_verified"] for r in rows)}
         for y in range(2017,2025)}
out={**v9,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v10",
     "recorded_at_jst":now,"owner_rows":rows,"year_summary":summary,
     "direct_independent_school_stage_source_cases":direct,
     "independent_school_stage_source_holds":held,
     "source_grade_owner_direct_census_holds_2017_2021":16,
     "verification_scope_v10":{"baseline_v9":"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v9_20261201.json",
        "promoted":[{"year":y,"school_type":s,"ownership":o} for y,s,o in promoted],
        "primary_sha256s":{"Kyoto2017":source["source_kyoto_xlsx"]["sha256"],
                            "Fukui2017":pdf["pdf_sha256"]},
        "national_grade9_direct_verified":True,
        "remaining_unverified_year_school_owner":16,"analysis_rated_allowed":False},
     "checks_total":checks,"errors":errors,"passed":not errors,
     "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
DEST=BASE/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v10_20261201.json"
DEST.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V10_20261201.md"
lines=["# C01 FY2017–2024 school-stage original source completeness v10","",
       "Recorded JST: "+now,f"Checks: {checks}; errors: {len(errors)}; PASSED: {not errors}",
       "","**48/64 directly verified; 16 HOLD.** Previous v9 46/64 preserved unmodified.",
       "","## Newly promoted FY2017 national original stages",
       "| School level | School-only national original | Two national compulsory school original | Secondary school early | Published C01 denominator |",
       "|---|---:|---:|---:|---:|"]
for key,t in targets.items():
    comp=t.get("compulsory_early",t.get("compulsory_late"))
    lines.append(f'| {key[1]} | {t["school_only"]} | {comp} | {t["secondary_early"]} | {t["C01"]} |')
lines+=["","Original national compulsory school grades are sourced directly from Kyoto Prefecture 19-21 national row and Fukui University original grade PDF.",
        "All-public differences in 2017 national table102 are corroboration, not original owner-grade sources.",
        "Kyoto original XLSX SHA256: "+source["source_kyoto_xlsx"]["sha256"],
        "Fukui original PDF SHA256: "+pdf["pdf_sha256"],
        "",
        "## Yearly source gate"]
for y in range(2017,2025):
    lines.append(f'- {y}: direct {summary[str(y)]["direct"]} / 8; HOLD {summary[str(y)]["held"]}')
lines+=["","Nonattendance rates, cross-year trends and causal claims remain HOLD because the absence-threshold definition series break remains unresolved."]
if errors:lines+=["","## Errors"]+["- "+e for e in errors]
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"passed":not errors,"checks":checks,"errors":errors,
                  "direct":direct,"held":held,"promoted":promoted},ensure_ascii=False))
if errors:raise SystemExit(1)
