#!/usr/bin/env python3
"""C01 exact 2022 national school-stage denominator source arithmetic audit.

Only source-original population count additions: NOT a time-series study,
rate calculation or imputation. Preserve unresolved high-school course scope.
"""
import csv,json,re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01";NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
p=M/"c01_fy2022_school_basic_stage_source_cells_preview_20261201.json"
src=json.loads(p.read_text(encoding="utf-8"))
w={x["table_number"]:x for x in src["workbooks"]}
expected={"102","181","185"}
if not expected.issubset(w):raise RuntimeError("Original 102,181,185 workbooks must all have verified cell-address previews")
def cell(table,sheet,coord):
    r=next((s for s in w[table]["sheets"] if s["name"]==sheet),None)
    if r is None:raise RuntimeError(f"Source sheet missing: {table}/{sheet}")
    v=next((x["raw_value"] for x in r["cells"] if x["cell"]==coord),None)
    if v is None or not re.fullmatch(r"-?\d+",v):
        raise RuntimeError(f"Original count cell missing or noninteger: {table}/{sheet}/{coord}: {v!r}")
    return int(v)
g1_6=[v for c in "FGHIJKLMNOPQ" for v in [cell("102","102(2-1)",c+"6")]]
g7_9=[v for c in "RSTUVW" for v in [cell("102","102(2-1)",c+"6")]]
early=sum(g1_6);late=sum(g7_9)
total_comp=cell("102","102(2-1)","C6")
secondary_early=cell("181","181(4-1)","C6")
secondary_later=cell("185","185(4-1)","C7")
if early+late!=total_comp:raise RuntimeError("Compulsory education grades 1-9 do not add to official total")
if secondary_early!=17759 or secondary_later!=15608:raise RuntimeError("Source stage counts differ from inspected government XLSX")
# Pointers to standalone school-category values from a distinct published compilation:
source_basic=json.loads((M/"c01_fy2017_2024_school_stage_course_scope_crosswalk_20261201.json").read_text(encoding="utf-8"))
b=source_basic["year2022_basic_school_types_census_counts"]
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(newline="",encoding="utf-8") as f:
    school=list(csv.DictReader(f))
with (M/"c01_fy2017_2024_high_school_enrollment_denominator_source_cells_20261201.csv").open(newline="",encoding="utf-8") as f:
    hs=list(csv.DictReader(f))
def school_total(category):
    matches=[x for x in school if x["fiscal_year"]=="2022" and x["school_type"]==category and x["school_ownership"]=="all"]
    if len(matches)!=1:raise RuntimeError("Absenteeism denominator source count missing for "+category)
    return int(matches[0]["enrolled_original_headcount"])
high=next(x for x in hs if x["fiscal_year"]=="2022" and x["school_ownership"]=="all")
cases=[
{"school":"elementary","components":[{"label":"standalone_elementary","source":"government school-basic 2022 published school-type compilation","value":b["standalone_elementary"],"source_cell":"school_type_scope.year2022_basic_school_types_census_counts.standalone_elementary","direct_e_stat_cell_rechecked":False},
{"label":"compulsory_school_grades_1_to_6","source":"original e-Stat table102 102(2-1) F6:Q6","value":early,"source_cells":["102(2-1)!"+x+"6" for x in "FGHIJKLMNOPQ"],"direct_e_stat_cell_rechecked":True}],
"published_absenteeism_denominator":school_total("elementary")},
{"school":"junior_high","components":[{"label":"standalone_junior_high","source":"government school-basic 2022 published school-type compilation","value":b["standalone_junior_high"],"direct_e_stat_cell_rechecked":False},
{"label":"compulsory_school_grades_7_to_9","source":"original e-Stat table102 102(2-1) R6:W6","value":late,"direct_e_stat_cell_rechecked":True},
{"label":"secondary_school_early_course","source":"original e-Stat table181 181(4-1)!C6","value":secondary_early,"direct_e_stat_cell_rechecked":True}],
"published_absenteeism_denominator":school_total("junior_high")},
{"school":"high_school","components":[{"label":"standalone_high_school_all_students","source":"government school-basic 2022 published school-type compilation (scope not reconciled to long-absence eligible programs)","value":b["standalone_high_school"],"direct_e_stat_cell_rechecked":False},
{"label":"secondary_school_later_course","source":"original e-Stat table185 185(4-1)!C7","value":secondary_later,"direct_e_stat_cell_rechecked":True}],
"published_absenteeism_denominator":int(high["enrolled_published_headcount"])}
]
for case in cases:
    case["sum_of_source_components"]=sum(q["value"] for q in case["components"])
    case["difference_source_sum_minus_absenteeism_denominator"]=case["sum_of_source_components"]-case["published_absenteeism_denominator"]
    case["source_cell_arithmetic_match"]=(case["difference_source_sum_minus_absenteeism_denominator"]==0)
    case["adoption"]="CONDITIONAL_NATIONAL_SOURCE_CELL_RECONCILIATION__STANDALONE_ESTAT_SOURCE_UNVERIFIED" if case["source_cell_arithmetic_match"] else "HOLD_SOURCE_SCHOOL_PROGRAMME_SCOPE_MISMATCH"
out={"schema":"c01_fy2022_school_stage_national_source_arithmetic_reconciliation_v1",
     "recorded_at_jst":NOW,"source_original_excel_tables":[102,181,185],
     "unmodified_original_xlsx_sha256":{x["table_number"]:x["sha256"] for x in src["workbooks"]},
     "compulsory_education_grades_1_to_6":early,
     "compulsory_education_grades_7_to_9":late,
     "compulsory_education_original_total":total_comp,
     "secondary_school_early_original_total":secondary_early,
     "secondary_school_later_original_total":secondary_later,
     "reconciliations":cases,
     "claims":"2022 national school-stage original-source arithmetic reconciliation only; no independent data modelling",
     "cross_year_analytic_status":"HOLD","subsector_owner_match":"NOT_YET_AUDITED",
     "high_school_programme_scope_match":"HOLD_PUBLISHED_STANDALONE_TOTAL_NOT_EQUIVALENT_TO_ABSENCE_DENOMINATOR"}
outpath=M/"c01_fy2022_school_basic_vs_absenteeism_national_stage_source_reconciliation_20261201.json"
outpath.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"compulsory_1_to_6":early,"compulsory_7_to_9":late,
"secondary_early":secondary_early,"secondary_later":secondary_later,
"cases":[{"school":c["school"],"sum":c["sum_of_source_components"],"published":c["published_absenteeism_denominator"],
"match":c["source_cell_arithmetic_match"],"difference":c["difference_source_sum_minus_absenteeism_denominator"]} for c in cases]},ensure_ascii=False))
if not all(c["source_cell_arithmetic_match"] for c in cases[:2]):
    raise SystemExit("Elementary/junior high source stage reconciliation failed")
