#!/usr/bin/env python3
"""Audit direct original grade cells for one national compulsory school, 2017–2021.

University of Fukui and Fukui Prefecture published the same School Basic Survey
population. Two official publications do NOT imply two independent measurements.
Never promote one school's grades into the full nationwide national-grade source.
"""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"data/metadata/c01"
REG=DIR/"c01_fy2017_2021_fukui_national_compulsory_crosspublisher_grade_reconciliation_20261201.json"
UNIV=DIR/"c01_fy2017_2021_fukui_university_national_compulsory_grade_primary_pdf_20261201.json"
COMP=DIR/"c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json"
MEXT=DIR/"c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json"
GATE=DIR/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json"
OUT=DIR/"c01_fy2017_2021_fukui_national_compulsory_grade_dual_source_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2021_FUKUI_NATIONAL_COMPULSORY_DIRECT_GRADE_20261201.md"
def read(path): return json.loads(path.read_text(encoding="utf-8"))
src,uni,sch,mext,gate=map(read,(REG,UNIV,COMP,MEXT,GATE))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
errors=[]
checks=0
def verify(ok,msg):
    global checks
    checks+=1
    if not ok: errors.append(msg)

rows=src["rows"]
uni_rows={x["fiscal_year"]:x for x in uni["rows"]}
mext_rows={(x["fiscal_year"],x["owner"]):x for x in mext["rows"]}
sch_rows={x["year"]:x for x in sch["years"]}
expected=set(range(2017,2022))
verify(len(rows)==5 and {r["fiscal_year"] for r in rows}==expected,"Expected five distinct FY2017–2021 records")
verify(src["passed"] and not src["checks_failed"] and src["compared_direct_source_pairs"]==45,"Initial dual publication evidence must be PASS")
verify(uni["checks"]["passed"] and uni["checks"]["original_school_grade_numeric_cells"]==45,"University original page visual audit not PASS")
verify(sch["passed"] and sch["source_prefecture_rows"]==235,"National school count source QA not PASS")
verify(mext["validation"]["passed"],"MEXT total owner original QA not PASS")
verify(gate["direct_independent_school_stage_source_cases"]==44 and gate["independent_school_stage_source_holds"]==20,"C01 gate changed")
verify(src["c01_gate"]["direct_full_stage_after"]==44 and src["c01_gate"]["held_full_stage_after"]==20,"Unjustified national full source gate promotion")
verify(src["same_underlying_survey_possible"] is True,"Do not call duplicate publications separate independent samples")
total_cells=0
for r in rows:
    y=r["fiscal_year"]
    earlier=uni_rows.get(y)
    schools=sch_rows.get(y)
    mext_nat=mext_rows.get((y,"national"))
    verify(earlier is not None and schools is not None and mext_nat is not None,f"{y}: missing prior source")
    if earlier is None or schools is None or mext_nat is None: continue
    source=r["university_direct_grade_1_9"]
    prefect=r["prefecture_direct_grade_1_9"]
    verify(len(source)==len(prefect)==9,f"{y}: expected all nine grades")
    for ix in range(9):
        verify(type(source[ix]) is int and source[ix]>=0 and source[ix]==prefect[ix],
               f"{y}: original grade {ix+1} university vs prefecture mismatch")
        total_cells+=1
    verify(source==earlier["grade_1_through_9"],f"{y}: university original visual register changed")
    early=sum(source[:6])
    late=sum(source[6:])
    total=sum(source)
    verify(early==r["direct_school_early_grade_1_6"],f"{y}: early stage incorrect")
    verify(late==r["direct_school_late_grade_7_9"],f"{y}: late stage incorrect")
    verify(total==r["direct_school_all_grades"]==r["published_prefecture_all_grades"],
           f"{y}: whole school published number discrepancy")
    verify(total==earlier["printed_total"],f"{y}: university original printed total mismatch")
    verify(schools["owner_school_count"]["national"]>=2 and r["prefecture_national_compulsory_school_count"]==1,
           f"{y}: regional sole-national institution assumption")
    verify(r["national_total_national_compulsory_school_count"]==schools["owner_school_count"]["national"],
           f"{y}: nationwide number of national schools changed")
    verify(mext_nat["direct_published_owner_total"]==r["national_total_owner_9_grades_from_MEXT"],
           f"{y}: MEXT national owner all grades mismatch")
    verify(r["other_national_schools_count"]==schools["owner_school_count"]["national"]-1,
           f"{y}: other national school count mismatched")
    verify(r["other_national_schools_all_grades_residual_arithmetic_only"]==
           mext_nat["direct_published_owner_total"]-total,
           f"{y}: arithmetic-only remaining national schools incorrect")
    verify(r["remaining_school_grade_direct_original_verified"] is False and
           r["national_c01_component_complete"] is False,
           f"{y}: remaining national school grades falsely claimed direct")
    verify(r["reference_date"]==f"{y}-05-01",f"{y}: reference date altered")
    verify("u-fukui.ac.jp" in r["university_primary_pdf"] and
           "pref.fukui.lg.jp" in r["prefecture_primary_pdf"],
           f"{y}: official publisher URLs changed")
verify(total_cells==45,"45 compared grade-number cells expected")
verify(src["c01_gate"]["analysis_status"]=="HOLD_NONATTENDANCE_RATES_YEAR_CROSSWALK_AND_CAUSAL",
       "C01 downstream statistical use erroneously enabled")
result={"schema":"c01_fy2017_2021_fukui_direct_grade_dual_publication_gate_qa_v1",
        "recorded_at_jst":now,"passed":not errors,"checks_total":checks,"errors":errors,
        "grades_checked":total_cells,"school_years_checked":len(rows),
        "national_compulsory_school_years_source_complete":0,
        "full_C01_stage_source_direct":44,"full_C01_stage_source_holds":20,
        "record_provenance":"University of Fukui grade table and Fukui Prefectural Government table 7. Same underlying School Basic Survey.",
        "research_status":"NEW_SCHOOL_LEVEL_DIRECT_GRADE_ORIGINAL_ONLY_NO_NATIONAL_PROMOTION"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
text=["# C01 national compulsory school Fukui original-grade census evidence (2017–2021)","",
      f"Recorded (JST): {now}",f"QA: {checks} checks, {len(errors)} errors, {'PASS' if not errors else 'FAIL'}","",
      "The University of Fukui original annual PDFs and Fukui Prefecture published grade cells for the sole national compulsory school in Fukui Prefecture.",
      "Both publications are based on the School Basic Survey, so this is a cross-publication check, not independent survey measurements.",
      "| Fiscal year | School grades 1–6 | School grades 7–9 | Total | Other national schools | Remaining nationwide total (arithmetic only) |",
      "|---|---:|---:|---:|---:|---:|"]
for r in rows:
    text.append(f'| {r["fiscal_year"]} | {r["direct_school_early_grade_1_6"]} | {r["direct_school_late_grade_7_9"]} | {r["direct_school_all_grades"]} | {r["other_national_schools_count"]} | {r["other_national_schools_all_grades_residual_arithmetic_only"]} |')
text+=["","## University original page references"]
for r in rows:
    text.append(f'- {r["fiscal_year"]}: {r["university_primary_pdf"]}')
text+=["","## Fukui Prefecture original for 2017–2021",rows[0]["prefecture_primary_pdf"],
       "","## Evidence boundary",
       "45 school-grade values are directly shown in the university PDF and also in a prefectural statistical PDF.",
       "The 2017–2021 nationwide national school grades remain incomplete; full C01 source coverage is 44/64 and 20 held.",
       "Do not treat residual counts for the other national institutions as direct original cells.",
       "PDF source SHA256 archival remains a separate task; this QA checks the visual-source transcription and cross-publication numeric agreement.",
       "No cross-year rates or causal estimates are permitted."]
if errors:text+=["","## QA failures"]+[f"- {e}" for e in errors]
DOC.write_text("\n".join(text)+"\n",encoding="utf-8")
print(json.dumps(result,ensure_ascii=False))
if errors:raise SystemExit(1)
