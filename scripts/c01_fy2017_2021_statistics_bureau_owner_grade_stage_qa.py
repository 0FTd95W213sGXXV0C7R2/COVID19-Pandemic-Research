#!/usr/bin/env python3
"""C01: independently published school-only grade/owner cells; full-stage gate remains HOLD."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "data" / "metadata" / "c01"
SRC = META / "c01_fy2017_2021_statistics_bureau_grade_owner_source_audit_20261201.json"
COVERAGE = META / "c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json"
OUT = META / "c01_fy2017_2021_statistics_bureau_grade_owner_qa_20261201.json"
DOC = ROOT / "docs" / "C01_FY2017_2021_STATBUREAU_OWNER_GRADE_STAGE_SCOPE_QA_20261201.md"
NOW = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
raw = json.loads(SRC.read_text(encoding="utf-8"))
coverage = json.loads(COVERAGE.read_text(encoding="utf-8"))
failures = []
checks = 0


def verify(ok, msg):
    global checks
    checks += 1
    if not ok:
        failures.append(msg)


cases = raw["cases"]
summary = raw["check_result"]
owners = ("national", "private")
schools = ("elementary", "junior_high")
expected = {(y, s, o) for y in range(2017, 2022) for s in schools for o in owners}
indexed = {(r["fiscal_year"], r["school_type"], r["owner"]): r for r in cases}
enroll = {(r["year"], r["school_type"], r["school_ownership"]): r for r in coverage["owner_rows"]}
verify(len(cases) == 20 and set(indexed) == expected, "Expected 20 distinct national/private school-only cases")
verify(len(coverage["owner_rows"]) == 64, "Coverage source must contain 64 published enrollment cells")
verify(coverage["direct_independent_school_stage_source_cases"] == 44, "Prior stage source 44/64 changed")
verify(coverage["independent_school_stage_source_holds"] == 20, "Prior stage source 20 holds changed")
verify(len(raw["official_owner_additivity_checks"]) == 10, "Expected ten year-school ownership addition checks")
verify(raw["direct_published_grade_values"] == 90, "Expected 90 published grade-owner cells")
verify(summary["new_completed_full_stage_cases"] == 0, "Do not promote school-only values to full-stage source")
verify(raw["statistical_adoption"] == "HOLD_NO_NONATTENDANCE_RATE_OR_CAUSAL_ANALYSIS", "Analysis gate must remain held")
verify(raw["recorded_at_jst"].endswith("+09:00"), "Source register requires JST recording time")
verify(raw["source_publisher"].startswith("Statistics Bureau"), "Publisher was changed")
match_count = 0
for key in sorted(expected):
    year, school, owner = key
    row = indexed.get(key)
    if row is None:
        continue
    grade = row["official_published_school_only_grade_values"]
    expect_len = 6 if school == "elementary" else 3
    verify(len(grade) == expect_len and all(type(x) is int and x >= 0 for x in grade),
           f"Invalid grade length or values: {key}")
    verify(sum(grade) == row["official_school_only_owner_total"], f"Grade sum mismatch: {key}")
    verify(row["edition_year"] == year + 2, f"Unexpected Statistics of Japan edition: {key}")
    verify(row["source_url"] ==
           f"https://www.stat.go.jp/data/nihon/pdf/{str(year + 2)[2:]}nihon.pdf#page={row['pdf_page']}",
           f"Source URL/year mismatch: {key}")
    parent = enroll.get(key)
    verify(parent is not None, f"Missing C01 enrollment denominator: {key}")
    if parent is None:
        continue
    total = parent["published_C01_enrollment"]
    delta = total - row["official_school_only_owner_total"]
    same = (delta == 0)
    match_count += int(same)
    verify(total == row["c01_published_stage_owner_total"] and delta == row["c01_minus_school_only"]
           and same == row["exact_match_to_c01_stage"],
           f"Source-to-C01 comparison mismatch: {key}")
    verify(parent["original_school_stage_component_verified"] is False
           and parent["source_status"] == "HOLD_SOURCE_STAGE_UNVERIFIED"
           and row["c01_gate"] == "HOLD_SOURCE_STAGE_UNVERIFIED",
           f"Unproven direct-stage promotion: {key}")
    verify(row["source_evidence_class"] ==
           "GOVERNMENT_PUBLISHED_GRADE_OWNER_CELLS__NOT_INDEPENDENT_FULL_STAGE_SOURCE",
           f"Misrepresented primary grade publication as complete C01 source: {key}")

for row in raw["official_owner_additivity_checks"]:
    year, school = row["year"], row["school_type"]
    child = [indexed.get((year, school, o)) for o in owners]
    verify(all(child), f"Missing owner row for additivity {year}/{school}")
    if all(child):
        addition = row["official_public_owner_total"] + sum(r["official_school_only_owner_total"] for r in child)
        verify(addition == row["official_all_owner_total"] and row["official_owner_additivity"],
               f"Official all/public/national/private additivity failed {year}/{school}")
    verify(row["source_owner_grade_numeric_cells"] == (12 if school == "elementary" else 6),
           f"Unexpected grade-cell count {year}/{school}")

verify(match_count == 3 and summary["exact_school_only_vs_c01_stage_matches"] == 3,
       "Expected three equal private elementary school-only cases")
verify(len(cases) - match_count == 17 and summary["nonmatching_school_only_vs_c01_stage_cases"] == 17,
       "Expected seventeen mismatching source scope cases")
verify(sum(len(r["official_published_school_only_grade_values"]) for r in cases) == 90,
       "Grade-cell census must equal 90")
verify(set((r["fiscal_year"], r["school_type"], r["owner"]) for r in cases
           if r["exact_match_to_c01_stage"]) ==
       {(y, "elementary", "private") for y in (2017, 2018, 2019)},
       "Equal cases must not move into the directly verified school-stage status")
result = {
    "schema": "c01_fy2017_2021_statistics_bureau_owner_grade_stage_scope_qa_v1",
    "recorded_at_jst": NOW,
    "source_register": str(SRC.relative_to(ROOT)),
    "coverage_register": str(COVERAGE.relative_to(ROOT)),
    "checks_total": checks,
    "errors": failures,
    "passed": not failures,
    "source_grade_numeric_cells": 90,
    "source_direct_school_only_cases": 20,
    "national_private_school_only_c01_equal_cases": match_count,
    "school_only_c01_mismatching_cases": len(cases) - match_count,
    "full_stage_source_direct_before_and_after": 44,
    "full_stage_source_holds_before_and_after": 20,
    "analysis_status": "HOLD_NONATTENDANCE_RATE_CROSSYEAR_CAUSAL",
}
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
text = [
    "# C01: 2017–2021 national/private grade-owner publication reconciliation",
    "",
    f"Recorded: {NOW} (JST)",
    f"Integrity checks: {checks}; errors: {len(failures)}; status: {'PASS' if not failures else 'FAIL'}",
    "",
    "Source: Statistics Bureau of Japan, *Statistics of Japan* 2019–2023, table 25-4.",
    "Each PDF provides independently printed elementary/junior school-only national/private grades.",
    "The publication uses Ministry of Education School Basic Survey data; it is not a separate survey.",
    "",
    "| FY | School | Owner | School-only direct published | C01 stage denominator | C01 − school-only |",
    "|---|---|---|---:|---:|---:|",
]
for key in sorted(indexed):
    row = indexed[key]
    text.append(f"| {key[0]} | {key[1]} | {key[2]} | "
                f"{row['official_school_only_owner_total']:,} | {row['c01_published_stage_owner_total']:,} | "
                f"{row['c01_minus_school_only']:,} |")
text.extend([
    "",
    "## Source scope",
    "",
    "The 90 source cells are 2017–2021 × (6 elementary + 3 junior grades) × (national/private).",
    "All/public/national/private totals satisfy ten ownership-additivity comparisons.",
    "Seventeen of twenty school-only owner totals differ from C01 stage enrollment.",
    "Three equal cases (private elementary 2017–2019) remain unpromoted until all extra component zeros",
    "and the stage definition are directly authenticated; equality alone is insufficient.",
    "",
    "**C01 independent complete-stage coverage remains 44/64; 20 HOLD.**",
    "Do not infer national/private grade source cells from all−public residuals.",
    "No nonattendance rates, cross-year comparison or causal estimation are authorized.",
    "",
    "## Official source PDFs",
])
for y in range(2017, 2022):
    r = indexed[(y, "elementary", "national")]
    text.append(f"- FY{y}, Statistics of Japan {r['edition_year']}, printed page {r['printed_page']}: {r['source_url']}")
if failures:
    text.extend(["", "## Errors", *[f"- {e}" for e in failures]])
DOC.write_text("\n".join(text) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False))
if failures:
    raise SystemExit(1)
