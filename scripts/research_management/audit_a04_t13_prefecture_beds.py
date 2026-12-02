#!/usr/bin/env python3
"""Re-audit MHLW hospital-report prefectural Table 13, 2017–2024.

Source CSVs are already tracked under data/raw; no network calls, imputation,
statistical models, or modifications of source CSVs are performed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PREFECTURES = (
    "北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 "
    "新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 "
    "和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 "
    "大分 宮崎 鹿児島 沖縄"
).split()
VARIABLES = (
    ("hospital_beds_total_june", "全病床", 2),
    ("hospital_beds_psychiatric_june", "精神病床", 3),
    ("hospital_beds_infectious_june", "感染症病床", 4),
    ("hospital_beds_tuberculosis_june", "結核病床", 5),
    ("hospital_beds_longterm_june", "療養病床", 6),
    ("hospital_beds_general_june", "一般病床", 7),
    ("hospital_beds_nursingcare_relisted_june", "介護療養病床（再掲）", 8),
)
EXPECTED = {
    "variable_years": 56,
    "present_variable_years": 55,
    "numeric_variable_years": 52,
    "hold_variable_years": 3,
    "structural_absent_variable_years": 1,
    "numeric_cells": 2576,
    "non_numeric_cells": 9,
    "structural_absent_cells": 47,
    "component_sum_pass": 375,
    "component_sum_skipped": 1,
}

def read_csv(path: Path, encoding: str = "cp932") -> list[list[str]]:
    with path.open("r", encoding=encoding, newline="") as handle:
        return list(csv.reader(handle))

def norm(text: str) -> str:
    import unicodedata
    return "".join(unicodedata.normalize("NFKC", text).split())

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, default=None, help="Optional JSON output; otherwise stdout")
    parser.add_argument("--skip-hash-check", action="store_true",
                        help="Permit SHA-256 mismatch only when independently investigating changed raw files")
    args = parser.parse_args()
    root = args.repo_root.resolve()
    base = root / "data/processed/mhlw/hospital_report_prefecture/annual_v1"
    with (root / "data/metadata/a04/annual_hospital_report_2017_2024_definition_gate_20261202.json").open(encoding="utf-8") as handle:
        contract = json.load(handle)
    with (base / "source_registry.csv").open(encoding="utf-8", newline="") as handle:
        registry = {(int(r["year"]), int(r["table"])): r for r in csv.DictReader(handle)}
    with (base / "national_comparison.csv").open(encoding="utf-8", newline="") as handle:
        comp = {(int(r["year"]), int(r["table"]), int(r["column"])): r for r in csv.DictReader(handle)}

    totals = {k: 0 for k in EXPECTED}
    result = {
        "recorded_at_jst": datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Tokyo")).isoformat(),
        "analysis_authorized": False,
        "source_data_modified": False,
        "table": 13,
        "years": [],
        "raw_non_numeric_cells": [],
        "failures": [],
        "source_sha256_verification": "checked_against_existing_registry",
    }

    def fail(**details: object) -> None:
        result["failures"].append(details)

    for year in range(2017, 2025):
        relative = f"data/raw/mhlw/hospital_report_prefecture/annual/{year}/T13_{year}.csv"
        path = root / relative
        meta = registry[year, 13]
        raw_bytes = path.read_bytes()
        sha256 = hashlib.sha256(raw_bytes).hexdigest()
        if sha256 != meta["sha256"] and not args.skip_hash_check:
            fail(year=year, issue="SHA256_MISMATCH", actual=sha256, expected=meta["sha256"])
        rows = read_csv(path, meta.get("encoding") or "cp932")
        # CSV record 1: era, 2: heading, 3: column headers, 4: national, 5–51: prefectures.
        if len(rows) < 51:
            fail(year=year, issue="INSUFFICIENT_ROWS", actual=len(rows))
            continue
        header, national, pref = rows[2], rows[3], rows[4:51]
        expected_header = [""] + [name for variable_id, name, col in VARIABLES if year < 2024 or "nursingcare" not in variable_id]
        if len(pref) != 47 or any(norm(row[0]) != PREFECTURES[i] for i, row in enumerate(pref)):
            fail(year=year, issue="PREFECTURE_ORDER_OR_COUNT")
        if norm(national[0]) != "全国":
            fail(year=year, issue="NATIONAL_ROW_POSITION")
        if [norm(x) for x in header] != [norm(x) for x in expected_header]:
            fail(year=year, issue="HEADER_MISMATCH", header=header, expected=expected_header)
        yr = {
            "year": year, "source_path": relative, "source_file_id": meta["source_file_id"],
            "source_url": meta["source_url"], "source_sha256": meta["sha256"],
            "prefecture_rows": 47, "original_notes": meta.get("notes"),
            "columns": [], "component_sum_pass": 0, "component_sum_skipped": 0,
        }
        for ix, row in enumerate(pref):
            five = row[2:7]
            if all(v.isdecimal() and v.isascii() for v in [row[1], *five]):
                if sum(map(int, five)) != int(row[1]):
                    fail(year=year, prefecture=PREFECTURES[ix], issue="FIVE_BED_TYPES_NOT_SUM_TO_ALL")
                else:
                    totals["component_sum_pass"] += 1
                    yr["component_sum_pass"] += 1
            else:
                totals["component_sum_skipped"] += 1
                yr["component_sum_skipped"] += 1
        actual_year_contract = {x["variable_id"]: x for x in contract["candidate_year_variable_ledger"]
                                if x["year"] == year and x["table"] == 13}
        for variable, bed_type, col in VARIABLES:
            totals["variable_years"] += 1
            entry = actual_year_contract[variable]
            if year == 2024 and variable == "hospital_beds_nursingcare_relisted_june":
                totals["structural_absent_variable_years"] += 1
                totals["structural_absent_cells"] += 47
                if entry["source_column"] is not None or len(header) != 7:
                    fail(year=year, variable_id=variable, issue="ABSENT_2024_COLUMN_WAS_PRESENT")
                yr["columns"].append({"variable_id": variable, "source_column": None,
                                      "status": "STRUCTURALLY_ABSENT_NOT_ZERO"})
                continue
            totals["present_variable_years"] += 1
            if int(entry["source_column"]) != col:
                fail(year=year, variable_id=variable, issue="CONTRACT_COLUMN_MISMATCH")
            if norm(header[col - 1]) != norm(bed_type):
                fail(year=year, variable_id=variable, issue="SOURCE_HEADER_MISMATCH")
            row_items = [row[col - 1] for row in pref]
            numeric = [(i, x) for i, x in enumerate(row_items) if x.isascii() and x.isdecimal()]
            other = [(i, x) for i, x in enumerate(row_items) if not (x.isascii() and x.isdecimal())]
            totals["numeric_cells"] += len(numeric)
            totals["non_numeric_cells"] += len(other)
            ref = comp[year, 13, col]
            if other:
                totals["hold_variable_years"] += 1
                status = "HOLD_NON_NUMERIC"
                if ref["prefecture_sum_status"] != "non_numeric_component":
                    fail(year=year, variable_id=variable, issue="PREFECTURE_REFERENCE_STATUS_MISMATCH")
                for i, token in other:
                    result["raw_non_numeric_cells"].append({
                        "year": year, "variable_id": variable,
                        "prefecture": PREFECTURES[i], "raw_geography": pref[i][0],
                        "source_row": i + 5, "source_column": col, "raw_token": token,
                        "source_path": relative, "source_sha256": meta["sha256"],
                        "source_file_id": meta["source_file_id"],
                        "reason_status": "HOLD", "analysis_authorized": False,
                    })
            else:
                totals["numeric_variable_years"] += 1
                status = "SOURCE_CELL_AND_SUM_PASS_NO_ANALYSIS"
                pref_sum = sum(int(x) for _, x in numeric)
                if pref_sum != int(national[col - 1]) or ref["prefecture_sum_status"] != "match":
                    fail(year=year, variable_id=variable, issue="NATIONAL_SUM_OR_REFERENCE_MISMATCH")
            yr["columns"].append({
                "variable_id": variable, "source_column": col, "header": header[col - 1],
                "numeric_cells": len(numeric), "non_numeric_cells": len(other),
                "national_raw": national[col - 1], "status": status,
            })
        result["years"].append(yr)

    result["counts"] = totals
    for key, expected in EXPECTED.items():
        if totals[key] != expected:
            fail(issue="EXPECTED_COUNT_MISMATCH", item=key, expected=expected, actual=totals[key])
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        dest = args.output if args.output.is_absolute() else root / args.output
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0 if not result["failures"] else 1

if __name__ == "__main__":
    sys.exit(main())
