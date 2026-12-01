#!/usr/bin/env python3
"""C01: FY2017-2021 MEXT direct owner totals vs prior stage reconstructions.
Never interpret a published dash as a direct numeric original grade cell.
"""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"data/metadata/c01"
SOURCE=DIR/"c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json"
STAGE=DIR/"c01_fy2017_2021_national_private_stage_components_scope_arithmetic_20261201.json"
GATE=DIR/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json"
DEST=DIR/"c01_fy2017_2021_mext_compulsory_direct_owner_total_gate_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2021_MEXT_COMPULSORY_DIRECT_OWNER_TOTALS_GATE_20261201.md"
src=json.loads(SOURCE.read_text(encoding="utf-8"))
stage=json.loads(STAGE.read_text(encoding="utf-8"))
gate=json.loads(GATE.read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0
errors=[]
def assert_(ok,msg):
    global checks
    checks+=1
    if not ok: errors.append(msg)
rows=src["rows"]
expected={(year,owner) for year in range(2017,2022) for owner in ("national","private")}
index={(r["fiscal_year"],r["owner"]):r for r in rows}
stages={(r["year"],r["school_type"],r["owner"]):r for r in stage["cases"]}
assert_(len(rows)==10 and set(index)==expected,"Missing duplicate/owner-year source cases")
assert_(src["validation"]["passed"] is True and not src["validation"]["errors"],"Source crosswalk is not PASS")
assert_(src["validation"]["source_direct_numeric_owner_year_totals"]==7,"Expected seven official owner numeric totals")
assert_(src["validation"]["source_published_dash_owner_year_cases"]==3,"Expected three official private dashes")
assert_(gate["direct_independent_school_stage_source_cases"]==44,"Source direct gate has changed")
assert_(gate["independent_school_stage_source_holds"]==20,"Source hold gate has changed")
for year in range(2017,2022):
    yr=src["source_years"][str(year)]
    assert_(yr["national"]+yr["public"]+(yr["private"] or 0)==yr["all"],f"{year} published owner additivity")
    assert_(yr["url"].startswith("https://www.mext.go.jp/"),f"{year} MEXT source URL must be official")
    assert_(yr["published"][:4]==str(year),f"{year} reporting source date mismatch")
for year,owner in sorted(expected):
    r=index.get((year,owner))
    if r is None:continue
    early=stages.get((year,"elementary",owner))
    late=stages.get((year,"junior_high",owner))
    assert_(early is not None and late is not None,f"{year}/{owner} incomplete stage components")
    if early is None or late is None:continue
    direct=src["source_years"][str(year)][owner]
    comp_early=early["compulsory_component_arithmetic_only"]
    comp_late=late["compulsory_component_arithmetic_only"]
    assert_(r["prior_reconstructed_first_six"]==comp_early,f"{year}/{owner} first-six component changed")
    assert_(r["prior_reconstructed_last_three"]==comp_late,f"{year}/{owner} last-three component changed")
    assert_(r["prior_reconstruction_total"]==comp_early+comp_late,f"{year}/{owner} owner component additive mismatch")
    assert_(direct==r["direct_published_owner_total"],f"{year}/{owner} source owner total mismatch")
    assert_(r["grade_or_stage_split_directly_visible"] is False,f"{year}/{owner} invented directly published stage")
    assert_(r["denominator_gate"]=="HOLD_SOURCE_STAGE_UNVERIFIED",f"{year}/{owner} improperly promoted")
    if direct is None:
        assert_(owner=="private" and year<2020 and r["source_cell_rendered"]=="—"
                and r["source_classification"]=="PUBLISHED_DASH_NOT_DIRECT_ZERO"
                and r["prior_reconstruction_total"]==0,
                f"{year}/{owner} published dash incorrectly promoted to direct zero")
    else:
        assert_(direct==comp_early+comp_late and r["source_classification"]=="DIRECT_PUBLISHED_OWNER_TOTAL_ALL_GRADES",
                f"{year}/{owner} direct whole-school owner total mismatch")
assert_(sum(r["direct_published_owner_total"] is not None for r in rows)==7,"Direct owner total count")
assert_(sum(r["source_cell_rendered"]=="—" for r in rows)==3,"Dash count")
assert_(src["source_gate"]["direct_before"]==src["source_gate"]["direct_after"]==44,"Direct case gate promoted")
assert_(src["source_gate"]["held_before"]==src["source_gate"]["held_after"]==20,"Hold case gate promoted")
result={"schema":"c01_fy2017_2021_mext_direct_compulsory_owner_total_gate_qa_v1","recorded_at_jst":now,
        "checks_total":checks,"errors":errors,"passed":not errors,"year_owner_pairs":10,
        "direct_original_all_grade_owner_total_cases":7,"published_dash_not_direct_numeric_cases":3,
        "grade_owner_stage_direct_source_new_cases":0,
        "full_stage_direct_gate":"44/64","full_stage_hold_gate":20,
        "analysis_status":"HOLD_RATES_CROSS_YEAR_AND_CAUSAL"}
DEST.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01: FY2017–2021 MEXT compulsory school owner original totals","",f"Recorded at JST: {now}",
       f"Checks: {checks}; failures: {len(errors)}; status: {'PASS' if not errors else 'FAIL'}","",
       "Source: original annual MEXT School Basic Survey finalized reports, table 1.",
       "The national/private owner total is independently printed for all nine grades, but **no first-six / last-three direct owner split** is shown here.",
       "The official private column uses a dash in 2017–2019; this is NOT a published numeric zero.","",
       "| Year | Owner | Direct MEXT all-grade total | Earlier arithmetic 1–6 | Earlier arithmetic 7–9 | Status |",
       "|---|---|---:|---:|---:|---|"]
for row in rows:
    n=row["direct_published_owner_total"]
    lines.append(f'| {row["fiscal_year"]} | {row["owner"]} | {n if n is not None else "—"} | {row["prior_reconstructed_first_six"]} | {row["prior_reconstructed_last_three"]} | {row["source_classification"]} |')
lines.extend(["","## Source PDFs"])
for year in range(2017,2022):
    lines.append(f'- {year}: {src["source_years"][str(year)]["url"]}')
lines.extend(["","The source is the same original statistical survey, not an independent new survey. Completeness of full C01 stage denominators remains 44/64, 20 HOLD.","No nonattendance rate, cross-year comparison, or causal inference may be performed."])
if errors:lines.extend(["","## Failures",*[f"- {e}" for e in errors]])
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps(result,ensure_ascii=False))
if errors:raise SystemExit(1)
