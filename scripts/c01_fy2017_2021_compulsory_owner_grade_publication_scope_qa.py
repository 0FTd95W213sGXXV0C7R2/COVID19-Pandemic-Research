#!/usr/bin/env python3
"""C01: independently verify the old vs new publication-scope boundary.
Never promote owner-grade residuals to directly published original cells.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
FILE=META/"c01_fy2017_2021_compulsory_owner_grade_publication_scope_20261201.json"
MEXT=META/"c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json"
MUNICIPAL=META/"c01_fy2017_2021_municipality_original_grade_owner_scope_boundary_20261201.json"
HISTORY=META/"c01_fy2017_2021_compulsory_national_private_unpublished_source_targets_20261201.json"
COVERAGE=META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json"
OUT=META/"c01_fy2017_2021_compulsory_owner_grade_publication_scope_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2021_COMPULSORY_OWNER_GRADE_PUBLICATION_SCOPE_20261201.md"
def read(path): return json.loads(path.read_text(encoding="utf-8"))
source,mext,municipality,history,coverage=map(read,[FILE,MEXT,MUNICIPAL,HISTORY,COVERAGE])
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0
errors=[]
def verify(ok,msg):
    global checks
    checks+=1
    if not ok: errors.append(msg)
rows=source["audits"]
expected={(year,owner) for year in range(2017,2022) for owner in ("national","private")}
keyed={(x["year"],x["owner"]):x for x in rows}
mextrows={(x["fiscal_year"],x["owner"]):x for x in mext["rows"]}
historyrows={(x["fiscal_year"],x["school_ownership"]):x for x in history["entries"]}
muni={x["year"]:x for x in municipality["year_source_audits"]}
verify(len(rows)==10 and set(keyed)==expected,"Expected exactly 10 owner-year cases")
verify(source["passed"] and not source["errors"] and source["checks_total"]>=70,"Stored scope audit failed")
verify(coverage["direct_independent_school_stage_source_cases"]==44,"Direct stage gate altered")
verify(coverage["independent_school_stage_source_holds"]==20,"Stage source hold gate altered")
verify(municipality["passed"] and municipality["checks_total"]>=94,"Municipality original-source scope QA failed")
verify(mext["validation"]["passed"] and mext["validation"]["source_direct_numeric_owner_year_totals"]==7,"MEXT original total QA failed")
verify(source["new_direct_grade_owner_cases"]==0,"Unproven grade-source cases promoted")
for year,owner in sorted(expected):
    row=keyed.get((year,owner))
    direct=mextrows.get((year,owner))
    old=historyrows.get((year,owner))
    municipal=muni.get(year)
    verify(row is not None and direct is not None and old is not None and municipal is not None,
           f"{year}/{owner}: missing original source audit")
    if row is None or direct is None or old is None or municipal is None: continue
    verify(row["official_mext_owner_total"]==direct["direct_published_owner_total"],
           f"{year}/{owner}: MEXT owner total changed")
    verify(row["official_mext_rendered"]==direct["source_cell_rendered"],
           f"{year}/{owner}: dash vs number altered")
    verify(row["municipality_owner_grade_direct"] is False and
           municipal[f"{owner}_grade_owner_source_direct"] is False,
           f"{year}/{owner}: six archived municipality sources incorrectly promoted")
    verify(row["municipality_original_workbook_id"]==municipal.get("source_stat_infid"),
           f"{year}/{owner}: original municipality source identity changed")
    verify(row["old_unpublished_table_7_9_direct"] is False and old["stat_inf_id"] is None and
           old["status"]=="HOLD_NO_7_OR_9_IN_HISTORICAL_CATEGORY__ALTERNATE_ORIGINAL_SOURCE_NEEDED",
           f"{year}/{owner}: historical listing incorrectly identifies new owner-grade tables")
    verify(row["grade_or_stage_split_directly_visible"] is False if "grade_or_stage_split_directly_visible" in row
           else row["new_independently_verified_direct_grade_source"] is False,
           f"{year}/{owner}: invented original grade split")
    verify(row["gate"]=="HOLD_SOURCE_STAGE_UNVERIFIED",
           f"{year}/{owner}: unauthorized stage gate promotion")
verify(sum(r["official_mext_owner_total"] is not None for r in rows)==7,
       "Seven direct owner numeric totals expected")
verify(sum(r["official_mext_rendered"]=="—" for r in rows)==3,
       "Three MEXT printed dashes must remain nonnumeric")
verify(source["direct_complete_stage_cases"]==44 and source["held_complete_stage_cases"]==20,
       "C01 complete-stage source gate changed")
verify(all(r["new_independently_verified_direct_grade_source"] is False for r in rows),
       "Original national/private grade source falsely authenticated")
result={"schema":"c01_fy2017_2021_compulsory_owner_grade_publication_scope_qa_v1",
        "recorded_at_jst":now,"checks_total":checks,"errors":errors,"passed":not errors,
        "owner_year_cases":len(rows),"new_original_owner_grade_cases":0,
        "mext_whole_nine_grade_direct_totals":7,"mext_dash_cases":3,
        "stage_source_direct":"44/64","stage_source_hold":20,
        "analysis_status":"HOLD_NONATTENDANCE_RATE_TRENDS_CAUSAL"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2017–2021 compulsory owner-grade primary publication boundary","",
       f"Recorded (JST): {now}",f"Checks: {checks}; errors: {len(errors)}; {'PASS' if not errors else 'FAIL'}",
       "", "The older e-Stat reported table 102 shows all/public grade counts; the six municipality originals also contain only all/public.", 
       "The 2022 separate national/private grade tables cannot be projected backward.", 
       "MEXT yearly table 1 is whole-school owner total only. Three private cells are printed dashes, not numeric zero.",
       "", "| FY | Owner | Direct whole-school MEXT total | Original independent stage split | Status |",
       "|---|---|---:|---|---|"]
for row in rows:
    value=row["official_mext_owner_total"]
    lines.append(f'| {row["year"]} | {row["owner"]} | {value if value is not None else "—"} | No | HOLD |')
lines.extend(["","## Source links"])
for u in source["primary_public_sources"]:lines.append(f'- {u["year"]}: {u["url"]}')
lines.extend(["","Independent complete stage sources remain **44/64**; **20 HOLD**.",
              "No rate, cross-year comparison, or causal analysis authorized.",
              "Negative original-source findings are limited to audited categories and workbooks, not all conceivable records."])
if errors:lines.extend(["","## Errors",*[f"- {e}" for e in errors]])
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps(result,ensure_ascii=False))
if errors:raise SystemExit(1)
