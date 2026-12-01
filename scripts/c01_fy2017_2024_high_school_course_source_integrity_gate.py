#!/usr/bin/env python3
"""C01 source QA: 2017-2024 high-school full-time/part-time nonattendance counts.

Audits published cells and metadata only. No cross-year estimates, rates or
causal analysis. Source "***" is suppression, never silently converted to zero.
"""
import csv
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "data/metadata/c01"
DOC = ROOT / "docs"
STAMP = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")

def load_csv(name):
    with (META / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))

course = load_csv("c01_fy2017_2024_high_school_full_part_time_course_original_cells_20261201.csv")
source = load_csv("c01_fy2017_2024_high_school_enrollment_denominator_source_cells_20261201.csv")
originals = json.loads((META / "c01_mext_fy2017_2024_eight_official_reports_source_integrity_20261201.json").read_text(encoding="utf-8"))
scope = json.loads((META / "c01_fy2017_2024_school_stage_course_scope_crosswalk_20261201.json").read_text(encoding="utf-8"))
official = {int(d["fiscal_year"]): d for d in originals["documents"]}
index = {(int(r["fiscal_year"]),r["school_ownership"]):r for r in source}
rows = {(int(r["fiscal_year"]),r["school_ownership"]):r for r in course}
owners = ("national","public","private","all")
years = tuple(range(2017,2025))
errors = []
checks = Counter()

def check(ok, category, message):
    checks[category] += 1
    if not ok:
        errors.append(message)

check(len(course)==32, "structure", f"Expected 32 rows, received {len(course)}")
check(len(rows)==32, "structure", "Duplicate school/course ownership rows")
check(len(index)==32, "structure", "Master source count duplicated")
check(len(scope["annual_high_school_nonattendance_course_source_pages"])==8,
      "school_stage_scope", "Need all eight school/course records")
check(scope["raw_pdf_shas_of_new_school_basic_sources_verified"] is False,
      "school_stage_scope", "Must not claim new school-basic original PDF sha was verified")
check(scope["data_analysis_status"].startswith("HOLD"),
      "school_stage_scope", "School stage source correspondence cannot be automatically promoted")
check(set(x["scope"] for x in scope["school_type_scope"])==
      {"elementary","junior_high","high_school","special_support"},
      "school_stage_scope", "Missing or altered stage types")
official_year_2022 = {"standalone_elementary": 6151305, "standalone_junior_high": 3205220,
                      "compulsory_education_school_all_9grades": 67799,
                      "secondary_school_all_6grades": 33367, "standalone_high_school": 2956900}
for stage, n in official_year_2022.items():
    check(scope["year2022_basic_school_types_census_counts"].get(stage)==n,
          "school_stage_scope", f"FY2022 School Basic Survey standalone count changed: {stage}")
for x in scope["annual_high_school_nonattendance_course_source_pages"]:
    check((x["year"],x["page"],x["course_table"]) in {
          (2017,108,"6-3"),(2018,106,"6-3"),(2019,103,"6-3"),
          (2020,104,"5-4"),(2021,105,"5-4"),(2022,105,"5-4"),
          (2023,106,"5-4"),(2024,109,"5-4")},
          "school_stage_scope", f"Unexpected annual PDF page mapping: {x}")

for y in years:
    yr = [rows.get((y,o)) for o in owners]
    check(all(yr), "year_structure", f"{y}: four school ownership rows absent")
    if not all(yr):
        continue
    pageno = {2017:108, 2018:106, 2019:103, 2020:104, 2021:105, 2022:105, 2023:106, 2024:109}[y]
    for ownership in owners:
        r = rows[(y,ownership)]
        orig = official[y]
        full = int(r["full_time_nonattendance"])
        total = int(r["native_total_nonattendance"])
        suppressed = (y >= 2020 and ownership=="national")
        if suppressed:
            check(r["part_time_nonattendance"]=="" and r["part_time_cell_source_representation"]=="SUPPRESSED_AS_STARS",
                  "suppressed_cell_semantics", f"{y}/{ownership}: *** was treated as zero")
        else:
            check(r["part_time_nonattendance"]!="" and r["part_time_cell_source_representation"]=="NUMERIC",
                  "suppressed_cell_semantics", f"{y}/{ownership}: explicit part-time count missing")
            if r["part_time_nonattendance"]!="":
                check(full+int(r["part_time_nonattendance"])==total,
                      "full_part_additivity", f"{y}/{ownership}: full + part != published total")
        check(r["source_pdf_page_zero_based"]==str(pageno) and r["printed_page"]==str(pageno-3),
              "official_pdf_page", f"{y}/{ownership}: inaccurate PDF page")
        check(r["table_id"]==("6-3" if y<=2019 else "5-4"),
              "official_table", f"{y}/{ownership}: incorrect table ID")
        check(r["original_pdf_url"]==orig["official_url"] and r["source_original_sha256"]==orig["sha256"],
              "original_source_integrity", f"{y}/{ownership}: URL/SHA256 diverges from official archive")
        original_master = index.get((y,ownership))
        check(original_master is not None and int(original_master["nonattendance_published_headcount"])==total,
              "master_totals", f"{y}/{ownership}: prior official high-school total differs")
        check(r["study_adoption_status"].endswith("_HOLD") and
              r["correspondence_course_own_column"]=="NOT_REPORTED_IN_COURSE_TABLE",
              "research_gates", f"{y}/{ownership}: inappropriate scope adoption")
    for key in ("full_time_nonattendance","native_total_nonattendance"):
        s=sum(int(rows[(y,o)][key]) for o in owners[:3])
        check(s==int(rows[(y,"all")][key]),
              "owner_additivity", f"{y}: {key} ownership totals differ")
    # For 2020 onward the national part-time cell is redacted, but
    # the published overall part-time total equals public + private.
    s=sum(int(rows[(y,o)]["part_time_nonattendance"]) for o in ("public","private"))
    check(s==int(rows[(y,"all")]["part_time_nonattendance"]),
          "owner_additivity", f"{y}: part-time owner totals differ")
    check(rows[(y,"national")]["full_time_nonattendance"]==rows[(y,"national")]["native_total_nonattendance"],
          "national_source_total", f"{y}: published national school total diverges")
result = {
    "schema": "c01_2017_2024_high_school_course_original_count_gate_v1",
    "recorded_at_jst": STAMP,
    "course_rows": len(course),
    "school_stage_groups": len(scope["school_type_scope"]),
    "scope_alignment": scope["data_analysis_status"],
    "school_years": list(years),
    "official_pdf_sources": len(official),
    "checks_by_class": dict(checks),
    "checks_total": sum(checks.values()),
    "errors": errors,
    "passed": not errors,
    "not_sanctioned": "no_derived_rates_or_cross_year_statistical_analysis",
    "school_stage_scope": "published full-time+part-time nonattendance, not dropout survey correspondence course",
    "absence_definition_break": "2020–2022 30-day criterion differs from 2017–19 and 2023–24",
    "adoption": "SOURCE_COURSE_CELLS_VERIFIED__CROSS_YEAR_COMPARABILITY_HOLD"
}
destination = META / "c01_fy2017_2024_high_school_course_source_integrity_gate_20261201.json"
destination.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
report = DOC / "C01_FY2017_2024_HIGH_SCHOOL_COURSE_SOURCE_QA_GATE_20261201.md"
report.write_text("\n".join([
    "# C01 2017–2024年度高校全日制・定時制の原表照合ゲート",
    "", f"記録日時（日本時間）：{STAMP}", "",
    f"原PDFで確認した国公私立別セル：{len(course)}行。",
    f"年度：{len(years)}、品質検査：{sum(checks.values())}件。",
    f"判定：{'PASS' if not errors else 'FAIL'}（不一致 {len(errors)}件）。", "",
    "各年の6-3または5-4を出典とし、全日制・定時制・計の原公表人数を既存の高校不登校総数と照合。",
    "国立の定時制欄の***は原表の非数値表示を保ち、0と断定しない。",
    "国公私立別合計と、全日制/定時制の元表検証をするが、独自の欠席率や因果効果は計算しない。",
    "2020–2022年度の30日集計閾値の違いと通信制の調査項目間差異は継続HOLD。",
    "学校基本調査の別校種（義務教育学校・中等教育学校）の前後期課程の混同禁止を照合。", "",
    "エラー：", *([f"- {e}" for e in errors] if errors else ["- なし"]), "",
    f"JSON: `{destination.relative_to(ROOT)}`"
])+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":STAMP,"checks":result["checks_total"],"rows":result["course_rows"],"errors":errors},ensure_ascii=False))
if errors:
    raise SystemExit("C01 source-course integrity gate FAILED")
