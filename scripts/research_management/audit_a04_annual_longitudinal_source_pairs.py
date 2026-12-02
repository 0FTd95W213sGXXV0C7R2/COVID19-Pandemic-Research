#!/usr/bin/env python3
"""Independently verify the A04 2017-2024 hospital-report source-pair eligibility ledger.

This checks original CSV bytes, geography, 64 source-year cases and all 56
adjacent-year pair exclusions. It does not estimate missing values, compute
yearly changes, or approve an inferential analysis.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from unicodedata import normalize
from zoneinfo import ZoneInfo

PREFECTURES = (
    "北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 "
    "新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 "
    "和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 "
    "大分 宮崎 鹿児島 沖縄"
).split()
VARIABLES = [
    ("hospital_count_total_june", 5, 2),
    ("hospital_beds_total_june", 13, 2),
    ("hospital_beds_psychiatric_june", 13, 3),
    ("hospital_beds_infectious_june", 13, 4),
    ("hospital_beds_tuberculosis_june", 13, 5),
    ("hospital_beds_longterm_june", 13, 6),
    ("hospital_beds_general_june", 13, 7),
    ("hospital_beds_nursingcare_relisted_june", 13, 8),
]
EXPECTED = {
    "original_csv_annual_tables": 16,
    "year_variable_status_rows": 64,
    "source_numeric_pass": 60,
    "source_nonnumeric_hold": 3,
    "structural_nonexistence": 1,
    "observed_numeric_original_cells": 2952,
    "observed_nonnumeric_original_cells": 9,
    "structurally_absent_potential_prefecture_slots": 47,
    "consecutive_source_pairs": 56,
    "numeric_pairs": 2576,
    "unpairable_pairs": 56,
}

def norm(value: str) -> str:
    return "".join(normalize("NFKC", value).split())

def is_number(token: str | None) -> bool:
    return bool(token) and token.isascii() and token.isdecimal()

def read_csv(path: Path, encoding: str) -> list[list[str]]:
    with path.open(encoding=encoding, newline="") as fd:
        return list(csv.reader(fd))

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    root = args.repo_root.resolve()
    ledger_path = root / "data/metadata/a04/annual_longitudinal_source_pair_gate_2017_2024_20261202.json"
    with ledger_path.open(encoding="utf-8") as fd:
        ledger = json.load(fd)
    with (root / "data/processed/mhlw/hospital_report_prefecture/annual_v1/source_registry.csv").open(
        encoding="utf-8", newline=""
    ) as fd:
        reg = {(int(x["year"]), int(x["table"])): x for x in csv.DictReader(fd)}
    with (root / "data/processed/mhlw/hospital_report_prefecture/annual_v1/national_comparison.csv").open(
        encoding="utf-8", newline=""
    ) as fd:
        comp = {(int(x["year"]), int(x["table"]), int(x["column"])): x for x in csv.DictReader(fd)}
    annual_index = {(r["year"], r["variable_id"]): r for r in ledger["year_variable_source_gate"]}
    pair_index = {(r["variable_id"], r["from_year"]): r for r in ledger["adjacent_year_prefecture_pair_gate"]}
    problems: list[dict] = []
    counts = {key: 0 for key in EXPECTED}
    values: dict[tuple[int, str], list[str] | None] = {}

    def error(**kwargs: object) -> None:
        problems.append(kwargs)

    source: dict[tuple[int, int], dict] = {}
    for yr in range(2017, 2025):
        for table in (5, 13):
            rel = f"data/raw/mhlw/hospital_report_prefecture/annual/{yr}/T{table:02}_{yr}.csv"
            file = root / rel
            meta = reg[yr, table]
            digest = hashlib.sha256(file.read_bytes()).hexdigest()
            if digest != meta["sha256"]:
                error(year=yr, table=table, code="ORIGINAL_SHA256_MISMATCH",
                      registered=meta["sha256"], actual=digest)
            rows = read_csv(file, meta["encoding"] or "cp932")
            header_idx, national_idx, start_idx = (2, 5, 6) if table == 5 else (2, 3, 4)
            if len(rows) < start_idx + 47:
                error(year=yr, table=table, code="INSUFFICIENT_ROWS", found=len(rows))
                continue
            header, national, pref = rows[header_idx], rows[national_idx], rows[start_idx:start_idx + 47]
            if norm(national[0]) != "全国":
                error(year=yr, table=table, code="NATIONAL_POSITION", label=national[0])
            if any(norm(row[0]) != PREFECTURES[i] for i, row in enumerate(pref)):
                error(year=yr, table=table, code="PREFECTURE_NAME_ORDER")
            if table == 5 and norm(header[1]) != "総数":
                error(year=yr, table=table, code="HOSPITAL_COUNT_HEADER")
            if table == 13 and [norm(r) for r in header[1:7]] != [
                "全病床", "精神病床", "感染症病床", "結核病床", "療養病床", "一般病床"
            ]:
                error(year=yr, table=table, code="FIVE_BED_TYPE_HEADER")
            if table == 13 and ((yr == 2024 and len(header) != 7) or (yr < 2024 and len(header) != 8)):
                error(year=yr, table=table, code="CARE_BED_COLUMN_STRUCTURE")
            source[yr, table] = {"pref": pref, "national": national, "meta": meta, "path": rel}
            counts["original_csv_annual_tables"] += 1

    for yr in range(2017, 2025):
        for key, table, col in VARIABLES:
            counts["year_variable_status_rows"] += 1
            item = annual_index.get((yr, key))
            if item is None:
                error(year=yr, variable_id=key, code="MISSING_YEAR_ENTRY")
                continue
            src = source[yr, table]
            missing_category = yr == 2024 and key == "hospital_beds_nursingcare_relisted_june"
            if missing_category:
                counts["structural_nonexistence"] += 1
                counts["structurally_absent_potential_prefecture_slots"] += 47
                values[yr, key] = None
                if item["source_status"] != "STRUCTURALLY_NOT_APPLICABLE" or item["original_column"] is not None:
                    error(year=yr, variable_id=key, code="STRUCTURAL_ABSENCE_LABEL")
                continue
            observed = [row[col - 1] for row in src["pref"]]
            values[yr, key] = observed
            num = [t for t in observed if is_number(t)]
            bad = [(i, t) for i, t in enumerate(observed) if not is_number(t)]
            counts["observed_numeric_original_cells"] += len(num)
            counts["observed_nonnumeric_original_cells"] += len(bad)
            prior = comp[yr, table, col]
            expected_state = "SOURCE_NONNUMERIC_HOLD" if bad else "SOURCE_NUMERIC_PASS_NO_ANALYSIS"
            if bad:
                counts["source_nonnumeric_hold"] += 1
            else:
                counts["source_numeric_pass"] += 1
                if sum(int(x) for x in num) != int(src["national"][col - 1]):
                    error(year=yr, variable_id=key, code="NATIONAL_SUM_MISMATCH")
            if item["source_status"] != expected_state:
                error(year=yr, variable_id=key, code="ANNUAL_STATUS_MISMATCH")
            if item["source_registered_sha256"] != src["meta"]["sha256"]:
                error(year=yr, variable_id=key, code="LEDGER_SOURCE_SHA256_MISMATCH")
            if item["original_column"] != col:
                error(year=yr, variable_id=key, code="COLUMN_MISMATCH")
            if item["valid_numeric_prefectures"] != len(num):
                error(year=yr, variable_id=key, code="NUMERIC_COUNT_MISMATCH")
            if [(x["prefecture"], x["raw_value"]) for x in item["original_nonnumeric_prefectures"]] != [
                (PREFECTURES[i], t) for i, t in bad
            ]:
                error(year=yr, variable_id=key, code="NONNUMERIC_LOCATIONS_MISMATCH")
            prior_status = "non_numeric_component" if bad else "match"
            if prior["prefecture_sum_status"] != prior_status:
                error(year=yr, variable_id=key, code="PRIOR_REFERENCE_DISAGREEMENT")

    for key, table, col in VARIABLES:
        for y in range(2017, 2024):
            counts["consecutive_source_pairs"] += 1
            before, after = values.get((y, key)), values.get((y + 1, key))
            gaps = []
            for i, region in enumerate(PREFECTURES):
                first = before[i] if before is not None else None
                second = after[i] if after is not None else None
                if not (is_number(first) and is_number(second)):
                    gaps.append((region, first, second))
            counts["numeric_pairs"] += 47 - len(gaps)
            counts["unpairable_pairs"] += len(gaps)
            expected_pair = pair_index.get((key, y))
            if expected_pair is None:
                error(variable_id=key, year=y, code="MISSING_PAIR_ENTRY")
                continue
            if expected_pair["numeric_pair_prefectures"] != 47 - len(gaps):
                error(variable_id=key, year=y, code="PAIR_COUNT_MISMATCH")
            ledger_gaps = [(x["prefecture"], x["first_raw"], x["second_raw"])
                           for x in expected_pair["not_pairable"]]
            if ledger_gaps != gaps:
                error(variable_id=key, year=y, code="PAIR_EXCLUSION_DETAILS_MISMATCH")
            expected_status = ("STRUCTURAL_BREAK" if after is None else
                               "PARTIAL_SOURCE_CANDIDATE" if gaps else
                               "ALL_47_SOURCE_CANDIDATE")
            if expected_pair["source_pair_status"] != expected_status:
                error(variable_id=key, year=y, code="PAIR_STATUS_MISMATCH")
    for k, expected in EXPECTED.items():
        if counts[k] != expected or ledger["qa"].get(k) != expected:
            error(code="EXPECTED_GATE_TOTAL_MISMATCH", key=k, got=counts[k],
                  ledger=ledger["qa"].get(k), expected=expected)
    output = {
        "recorded_at_jst": datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Tokyo")).isoformat(),
        "input_ledger": str(ledger_path.relative_to(root)),
        "source_sha256_recomputed": True,
        "raw_sources_not_modified": True,
        "analysis_authorized": False,
        "counts": counts,
        "all_checks_passed": not problems,
        "failures": problems,
    }
    rendered = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        target = args.output if args.output.is_absolute() else root / args.output
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
