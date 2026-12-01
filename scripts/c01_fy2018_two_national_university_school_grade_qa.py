#!/usr/bin/env python3
"""C01 FY2018 national compulsory enrollment from TWO university school originals.

Confirm grade-by-grade independent source reconciliation while preserving the
separate global gate until original university PDFs have been SHA archived.
"""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
def rd(name):return json.loads((BASE/name).read_text(encoding="utf-8"))
ky=rd("c01_fy2018_2020_2021_kyoto_national_compulsory_original_grade_sources_20261201.json")
fu=rd("c01_fy2017_2021_fukui_university_national_compulsory_grade_primary_pdf_20261201.json")
source=rd("c01_fy2018_national_two_university_grade_direct_source_reconciliation_20261201.json")
muni=rd("c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json")
owners=rd("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=rd("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
prev=rd("c01_fy2017_2021_national_private_stage_components_scope_arithmetic_20261201.json")
gate=rd("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
errors=[];checks=0
def test(ok,msg):
    global checks
    checks+=1
    if not ok: errors.append(msg)
k=next(x for x in ky["entries"] if x["fiscal_year"]==2018)
f=next(x for x in fu["rows"] if x["fiscal_year"]==2018)
a=next(x for x in muni["comparisons"] if x["year"]==2018 and x["owner"]=="all")
p=next(x for x in muni["comparisons"] if x["year"]==2018 and x["owner"]=="public")
cells=source["nine_grade_direct_sum_and_indirect_crosscheck"]
test(len(cells)==9,"Expected nine direct university grade sums")
test(len(k["grade_1_to_9"])==len(f["grade_1_through_9"])==9,"Expected two school nine-grade originals")
test(owners["years"][1]["owner_school_count"]["national"]==2,"2018 national institution census must be two")
test(k["total"]==862 and f["printed_total"]==740,"University school totals changed")
test(mext["source_years"]["2018"]["national"]==1602,"Original 2018 national compulsory total changed")
test(source["whole_school_total_MEXT"]==1602 and source["grades_1_to_9_direct"]==1602,"New school-level original sum differs")
test(source["school_census"]["university_source_pdf_sha256_status"]=="PENDING_ARCHIVAL","Original university PDF SHA not yet recorded; do not claim SHA archived")
test(gate["direct_independent_school_stage_source_cases"]==44 and gate["independent_school_stage_source_holds"]==20,"Global gate must stay unchanged in this workflow")
test(source["coverage_promotion"]["global_c01_gate_updated"] is False,"Do not silently modify 64-row coverage gate")
grade=[]
for i in range(9):
    kx,fx=k["grade_1_to_9"][i],f["grade_1_through_9"][i]
    total=kx+fx
    diff=a["nine_grade_source_cells"][i]["total"]-p["nine_grade_source_cells"][i]["total"]
    direct=cells[i]
    test(kx==direct["kyoto_university_direct"],f"Kyoto original grade {i+1} changed")
    test(fx==direct["fukui_university_direct"],f"Fukui original grade {i+1} changed")
    test(total==direct["direct_two_school_sum"],f"Original university sum grade {i+1} changed")
    test(diff==direct["independent_all_public_original_residual"],f"Two independently published municipal-original and table102 grade residual {i+1} changed")
    test(total==diff,f"Direct national grade {i+1} conflicts with original all/public grade totals")
    grade.append(total)
early=sum(grade[:6]);late=sum(grade[6:])
test(early==983 and late==619,"Full owner stage totals should be 983 early and 619 late")
test(early==a["municipal_early_grades1_6"]-p["municipal_early_grades1_6"],"Original municipal early stage differs")
test(late==a["municipal_late_grades7_9"]-p["municipal_late_grades7_9"],"Original municipal late stage differs")
for school,expected in (("elementary",983),("junior_high",619)):
    r=next(x for x in prev["cases"] if x["year"]==2018 and x["owner"]=="national" and x["school_type"]==school)
    test(r["compulsory_component_arithmetic_only"]==expected, f"{school} prior C01 stage component differs")
test(sum(grade)==k["total"]+f["printed_total"]==1602,"Two-school direct sum must equal nationally published total")
test(source["errors"]==[] and source["passed"] is True,"Source audit must be PASS")
out={"schema":"c01_fy2018_two_university_complete_national_original_grades_qa_v1","recorded_at_jst":now,
    "passed":not errors,"checks_total":checks,"errors":errors,"source_school_count":2,
    "two_school_original_grade_cells":18,"national_grade_1_to_9_direct_from_school_originals":grade,
    "independent_all_minus_public_grade_checks":9,"stage_1_to_6_direct":early,"stage_7_to_9_direct":late,
    "fiscal_year_owner_component_supported":2,
    "global_C01_source_gate_direct":44,"global_C01_source_gate_held":20,
    "pending":"Archive SHA256 of two official original university PDFs; then safely migrate global source gate and adjust all upstream/downstream assertions.",
    "no_rates_cross_year_or_causal_analysis":True}
target=BASE/"c01_fy2018_two_national_university_school_grade_qa_20261201.json"
target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=ROOT/"docs/C01_FY2018_TWO_NATIONAL_UNIVERSITY_ORIGINAL_SCHOOL_GRADE_20261201.md"
lines=["# C01 FY2018 complete two national compulsory-school original grades","",
       f"Recorded (JST): {now}","",
       f"QA: {checks} checks; {len(errors)} errors; {'PASS' if not errors else 'FAIL'}","",
       "| Grade | Kyoto University original | Fukui University original | Two-school direct sum | all−public corroboration |",
       "|---:|---:|---:|---:|---:|"]
for i,x in enumerate(cells):
    lines.append(f'| {i+1} | {x["kyoto_university_direct"]} | {x["fukui_university_direct"]} | {grade[i]} | {x["independent_all_public_original_residual"]} |')
lines+=["",f"Grades 1–6: **{early}**; grades 7–9: **{late}**; all grades: **{sum(grade)}**.",
        "University-published school original grade cells cover both national compulsory schools in FY2018 (two schools per original MEXT table95).",
        "All−public differential is corroboration, NOT the direct source; two university PDFs are the direct grade sources.",
        "University and national school survey values refer to the same underlying census; do not count as independent samples.",
        "",
        "## Sources",
        f"- Kyoto University original: {k['source_pdf']}",
        f"- Fukui University original: {f['source_url']}",
        f"- MEXT all/public source: https://www.e-stat.go.jp/stat-search/files?stat_infid=000031812536",
        "",
        "**Current global C01 coverage gate remains 44/64 direct and 20 HOLD** pending original PDF SHA archival and careful gate migration.",
        "No rates, cross-year comparisons, or causal inference are permitted."]
if errors:lines+=["","Errors:"]+[f"- {e}" for e in errors]
report.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps(out,ensure_ascii=False))
if errors:raise SystemExit(1)
