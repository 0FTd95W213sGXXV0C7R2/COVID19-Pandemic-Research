#!/usr/bin/env python3
"""2024 nursing table 1: 384-cell source/candidate reconciliation and version gate.

Original 2024 e-Stat CSV and pre-existing correction audit are never modified.
2025 MHLW press and overview PDF contain original (pre-correction) figures.
Passing this audit never implies all 2024 nursing tables are final or comparable.
"""
from __future__ import annotations

import csv
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
META = ROOT / "data/metadata/a05"
SOURCE = ROOT / "data/raw/a05/workforce/nursing_totals/000040298297.csv"
CANDIDATE = META / "nursing_integrated_candidate.csv"
CELLS = META / "nursing2024_revision_cell_audit.json"
AUDIT = META / "nursing2024_revision_candidate_audit.json"
PROFESSIONS = ("保健師", "助産師", "看護師", "准看護師")
COLUMN_TO_MEASURE = {2: (0, "count"), 3: (1, "count"), 4: (2, "count"),
                     5: (3, "count"), 6: (0, "rate"), 7: (1, "rate"),
                     8: (2, "rate"), 9: (3, "rate")}
REGIONS = (
    "全国","北海道","青森県","岩手県","宮城県","秋田県","山形県","福島県",
    "茨城県","栃木県","群馬県","埼玉県","千葉県","東京都","神奈川県",
    "新潟県","富山県","石川県","福井県","山梨県","長野県","岐阜県",
    "静岡県","愛知県","三重県","滋賀県","京都府","大阪府","兵庫県",
    "奈良県","和歌山県","鳥取県","島根県","岡山県","広島県","山口県",
    "徳島県","香川県","愛媛県","高知県","福岡県","佐賀県","長崎県",
    "熊本県","大分県","宮崎県","鹿児島県","沖縄県"
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    require(len(rows) == 54, f"2024 source expected 54 rows, got {len(rows)}")
    require(len(REGIONS) == 48 and len(set(REGIONS)) == 48, "region schema")
    require("第１表" in rows[2][0], "wrong source table")
    require(tuple(rows[4][1:5]) == PROFESSIONS, "unexpected count columns")
    require(tuple(rows[4][5:9]) == PROFESSIONS, "unexpected rate columns")

    expected = {}
    for idx, region in enumerate(REGIONS):
        row = rows[6 + idx]
        require(len(row) == 9, f"source row width: {region}")
        require(row[0] == region, f"region order or name changed at {idx}: {row[0]}")
        for colnum, (prof_idx, metric) in COLUMN_TO_MEASURE.items():
            val = Decimal(row[colnum - 1])
            if metric == "count":
                require(val == val.to_integral_value(), f"nonintegral count: {region}")
            key = (f"{idx:02}", PROFESSIONS[prof_idx], metric)
            require(key not in expected, f"duplicate original key: {key}")
            expected[key] = val
    require(len(expected) == 384, "original table 48x8 mismatch")

    actual = {}
    with CANDIDATE.open(encoding="utf-8-sig", newline="") as handle:
        for line in csv.DictReader(handle):
            if line["year"] != "2024":
                continue
            key = (line["region_code"], line["profession"], line["measure"])
            require(key not in actual, f"duplicate candidate: {key}")
            require(line["source_id"] == "000040298297", f"source ID changed: {key}")
            require(line["source_path"] == SOURCE.relative_to(ROOT).as_posix(),
                    f"candidate points to other source: {key}")
            require(line["acceptance"] == "hold", f"unapproved acceptance flag: {key}")
            actual[key] = Decimal(line["value"])
    require(len(actual) == 384, f"2024 candidate expected 384 rows, got {len(actual)}")
    require(set(actual) == set(expected), "source / candidate region, profession or metric keys differ")
    errors = [(key, str(val), str(actual[key])) for key, val in expected.items()
              if val != actual[key]]
    require(not errors, f"source-candidate errors: {errors[:15]}")

    with CELLS.open(encoding="utf-8") as handle:
        correction = json.load(handle)
    with AUDIT.open(encoding="utf-8") as handle:
        candidate_audit = json.load(handle)
    require(correction["sheet"] == "R6_mr_KD0010", "wrong correction worksheet")
    require(correction["compared_cells"] == 384, "original notice workbook comparison changed")
    require(correction["csv_mismatches"] == [], "original notice CSV mismatch")
    require(len(correction["changes"]) == 8, "corrected cell change count not 8")
    require(candidate_audit["all_match"] is True, "previous candidate QA has mismatch")
    require(len(candidate_audit["checks"]) == 8, "previous candidate QA count")
    for change in correction["changes"]:
        region = change["region"]
        col = change["column"]
        require(region in REGIONS, f"unrecognized notice region: {region}")
        require(col in COLUMN_TO_MEASURE, f"unrecognized notice column: {col}")
        row_index = REGIONS.index(region)
        prof, metric = COLUMN_TO_MEASURE[col]
        key = (f"{row_index:02}", PROFESSIONS[prof], metric)
        require(Decimal(change["after"]) == expected[key],
                f"notice new value diverged from archived source CSV: {key}")
        require(Decimal(change["before"]) != Decimal(change["after"]),
                f"notice unchanged pair counted as revision: {key}")
        same = [item for item in candidate_audit["checks"]
                if item["region"] == region and item["column"] == col]
        require(len(same) == 1 and same[0]["match"] is True,
                f"prior candidate audit missing row: {key}")
        require(Decimal(same[0]["candidate"]) == actual[key],
                f"prior candidate audit no longer matches: {key}")
    published_before = {"保健師": Decimal("63536"), "看護師": Decimal("1363142")}
    for profession, old in published_before.items():
        change = [item for item in correction["changes"]
                  if item["region"] == "全国" and item["column"] ==
                  (2 if profession == "保健師" else 4)]
        require(len(change) == 1 and Decimal(change[0]["before"]) == old,
                f"original press release version not recognized: {profession}")

    print(json.dumps({
        "gate": "PASS_384_CELLS_WITH_VERSION_HOLD",
        "archived_csv_candidate_2024_cells": len(actual),
        "archived_csv_candidate_differences": len(errors),
        "prior_notice_compared_cells": correction["compared_cells"],
        "prior_notice_changed_cells_verified_against_archived_csv": len(correction["changes"]),
        "original_2025_mhlw_press_national_counts_version": "PRE_CORRECTION",
        "post_2026_09_28_full_table_revision_status": "HOLD_NOT_EXHAUSTIVELY_VERIFIED",
        "workplace_subclassification_2024": "HOLD_CROSS_YEAR_HARMONIZATION",
        "statistical_analysis_authorized": False,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
