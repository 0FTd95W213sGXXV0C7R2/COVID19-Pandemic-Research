#!/usr/bin/env python3
"""C01 FY2017-21 source gap reconciliation: 2021 Kushiro partial and private zero schools.

Only counts directly printed for FY2021 Kushiro grades 1 and 7 are
independent school-grade corroboration. Other grade values are derived
arithmetic, even when resulting totals match the primary census.
"""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
BASE=Path(__file__).resolve().parents[1]/"data/metadata/c01"
ROOT=BASE.parents[2]
def rd(name):return json.loads((BASE/name).read_text(encoding="utf-8"))
candidate=rd("c01_fy2021_hokkaido_national_compulsory_school_residual_vs_kushiro_direct_grade_partial_20261201.json")
municipal=rd("c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json")
four=rd("c01_fy2021_four_of_five_national_original_owner_grade_partial_sha_qa_20261201.json")
private=rd("c01_fy2020_2021_nagano_private_compulsory_grade_direct_original_register_20261201.json")
schools=rd("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=rd("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
stage=rd("c01_fy2017_2021_national_private_stage_components_scope_arithmetic_20261201.json")
gate=rd("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v13_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
check(gate["schema"].endswith("_v13") and gate["passed"] is True and not gate["errors"],
      "C01 v13 source gate must PASS")
check(gate["direct_independent_school_stage_source_cases"]==56 and gate["independent_school_stage_source_holds"]==8,
      "C01 source gate must remain 56/64 with 8 hold")
check(four["passed_partial"] and four["four_school_grade_direct_total"]==3308 and
      len(four["sources"])==4,"2021 four school source audit not PASS")
check(municipal["passed"] and not municipal["errors"],"Original all/public 2017-21 municipality grade QA not PASS")
check(schools["passed"] and not schools["errors"],"Original national/private school-count QA not PASS")
check(mext["validation"]["passed"],"Official MEXT all-grade private/national totals not verified")
private2021=next(x for x in private["rows"] if x["year"]==2021)
all_row=next(x for x in municipal["comparisons"] if x["year"]==2021 and x["owner"]=="all")
public_row=next(x for x in municipal["comparisons"] if x["year"]==2021 and x["owner"]=="public")
calculated=[]
for grade in range(9):
    all_value=all_row["nine_grade_source_cells"][grade]["total"]
    public_value=public_row["nine_grade_source_cells"][grade]["total"]
    other_national=sum(x["grade_1_to_9"][grade] for x in four["sources"])
    p=private2021["grades"][grade]
    residual=all_value-public_value-other_national-p
    expected=candidate["candidate_arithmetic_grades"][grade] if "candidate_arithmetic_grades" in candidate else candidate["arithmetic_candidate_grades"][grade]
    check(residual==expected, f"2021 Hokkaido arithmetic candidate grade {grade+1} inconsistent with archived source")
    check(residual>=0,f"2021 Hokkaido arithmetic candidate grade {grade+1} negative")
    calculated.append(residual)
check(sum(calculated)==586 and sum(calculated)==mext["source_years"]["2021"]["national"]-3308,
      "2021 original university national source whole school count discrepancy")
check(sum(calculated[:6])==324 and sum(calculated[6:])==262,
      "2021 Hokkaido first-six / last-three arithmetic stage sum unexpected")
check(calculated[0]==58 and calculated[6]==75,"Kushiro City direct FY2021 new entrants differ from arithmetic")
check(candidate["independent_original_direct_grade_count"]==2 and
      candidate["independent_original_missing_grade_count"]==7,
      "2021 original grade provenance count changed")
check(candidate["independent_original_stage_1_6_total_verified"] is False and
      candidate["independent_original_stage_7_9_total_verified"] is False,
      "2021 Hokkaido stage original incorrectly declared directly verified")
check("exact count date not yet verified" in candidate["sources"][2]["source_time_scope"],
      "New entrant source date not correctly qualified")
no_private=[]
for year in (2017,2018,2019):
    owner=schools["years"][year-2017]["owner_school_count"]
    gov=mext["source_years"][str(year)]
    check(owner["private"]==0, f"{year} original table95 private compulsory school count is nonzero")
    check(gov["private"] is None and gov["private_display"]=="—",
          f"{year} MEXT private printed dash incorrectly treated as direct numeric zero")
    for sch in ("elementary","junior_high"):
        c=next(x for x in stage["cases"] if x["year"]==year and x["owner"]=="private" and x["school_type"]==sch)
        g=next(x for x in gate["owner_rows"] if x["year"]==year and x["school_ownership"]=="private" and x["school_type"]==sch)
        check(c["compulsory_component_arithmetic_only"]==0,
              f"{year} private {sch} historic no-private-school components arithmetic != 0")
        check(g["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED" and g["original_school_stage_component_verified"] is False,
              f"{year} private {sch} hold changed without direct original owner-grade school cells")
        no_private.append({"year":year,"school_type":sch,
            "original_private_school_count_95":0,
            "original_private_pupil_count_in_MEXT":"PUBLISHED_DASH_NOT_DIRECT_NUMERIC_ZERO",
            "arithmetic_compulsory_stage_component":0,
            "full_C01_denominator_gate":"HOLD_SOURCE_STAGE_UNVERIFIED"})
check(len(no_private)==6,"Six private 2017-19 owner-stage cases must remain held")
held=[(x["year"],x["school_type"],x["school_ownership"])
       for x in gate["owner_rows"] if x["original_school_stage_component_verified"] is False]
check(len(held)==8,"2021 national 2 and 2017-19 private six should remain held")
check(set(held)=={(y,s,"private") for y in (2017,2018,2019) for s in ("elementary","junior_high")} |
      {(2021,s,"national") for s in ("elementary","junior_high")},
      "C01 remaining source hold cases identity changed")
result={"schema":"c01_fy2021_kushiro_partial_original_2017_19_private_structural_source_qa_v1",
"recorded_at_jst":now,"checks_total":checks,"errors":errors,"passed":not errors,
"2021_hokkaido_reconstructed_grade_1_9":calculated,
"2021_hokkaido_grades_direct_original_corroborated_from_city":[1,7],
"2021_hokkaido_candidate_first_six_arithmetic":sum(calculated[:6]),
"2021_hokkaido_candidate_last_three_arithmetic":sum(calculated[6:]),
"new_complete_national_school_stage_original_cases":0,
"FY2017_2019_private_no_school_original_scope":no_private,
"FY2017_2019_private_no_school_case_count":len(no_private),
"c01_gate_direct":56,"c01_gate_held":8,
"interpretation":"Two Kushiro City FY2021 new-entrant grade counts support the candidate, but exact May-1 date equivalence is unverified. No original published 1–6/7–9 total. Historical zero private school counts do not constitute directly published numeric private student cells.",
"statistical_analysis_status":"HOLD_NO_NONATTENDANCE_RATES_TRENDS_CAUSAL"}
out=BASE/"c01_fy2021_kushiro_partial_2017_19_private_source_structural_qa_20261201.json"
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=ROOT/"docs/C01_FY2021_KUSHIRO_2017_2019_PRIVATE_HOLD_SOURCE_AUDIT_20261201.md"
lines=["# C01 2021 Kushiro partial source and 2017–2019 private structural zeros audit","",
f"JST: {now}",f"Checks: {checks}; errors: {len(errors)}; passed: {not errors}",
"","**No promotion: 56/64 directly verified; 8 source holds.**",
"","## FY2021 national Kushiro original evidence boundary",
"Directly printed by Kushiro City board (FY2021 new entrants): grade 1 = 58, grade 7 = 75.",
"All other seven grade values below are arithmetic differences; do not label them direct source cells.",
"| Grade | Arithmetic estimate | Independently printed in Kushiro City board? |",
"|---:|---:|---|"]
for i,c in enumerate(calculated):
    lines.append(f'| {i+1} | {c} | {"Yes (school-year entrants; date difference possible)" if i in (0,6) else "No"} |')
lines+=["",f"Arithmetic grades 1–6: {sum(calculated[:6])}; grades 7–9: {sum(calculated[6:])}; all: {sum(calculated)}.",
        "The 2021 school census May-1 enrollment reference date was not independently matched to the Kushiro board's entrance-count date.",
        f"- Kushiro Board primary proceedings: {candidate['sources'][2]['url']}",
        f"- Hokkaido government 2021 School Basic Survey original total: {candidate['sources'][1]['url']}",
        "","## Private 2017–2019 original-source structural boundary",
        "School Basic Survey table95 directly reports zero private compulsory schools in 2017, 2018 and 2019.",
        "MEXT whole-nine-grade private owner enrollment is printed as a dash, not original numeric zero. Six owner-stage source cases remain HOLD.",
        "","## Remaining 8 source holds"]
for y,sch,o in held:lines.append(f"- {y}, {sch}, {o}")
lines+=["","No nonattendance prevalence rates, time series, or causal estimates may be computed."]
if errors:lines+=["","## Errors"]+["- "+e for e in errors]
doc.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"at":now,"checks":checks,"passed":not errors,"errors":errors,
"held":len(held),"2021_Hokkaido_original_grades_direct":2},ensure_ascii=False))
if errors:raise SystemExit(1)
