#!/usr/bin/env python3
"""A04 source-side destination table: assertion-only provenance QA (no estimation).

Source: https://www.mhlw.go.jp/content/12300000/001131789.pdf#page=13
Expected unresolved published total mismatch: +11 beds.
Do not correct source values or turn a documented hold into a statistical input.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_LEDGER = (
    Path(__file__).resolve().parents[2]
    / "data/metadata/a04/a04_care_ryoyo_source_side_destination_qa_20261202.json"
)


def audit(source: dict) -> dict:
    historical = source["source_side_historical"]
    assert historical["kind"] == "reported_actual_aggregate_transition_destinations"
    assert historical["reported_interval_end"] == "2023-03"
    assert len(historical["categories"]) == 7
    values = [entry["beds"] for entry in historical["categories"]]
    assert all(type(n) is int and n >= 0 for n in values)
    raw_total = historical["published_total_beds"]
    category_sum = sum(values)
    discrepancy = category_sum - raw_total
    expected = historical["independent_qa"]
    if (category_sum, raw_total, discrepancy) != (
        expected["sum_reported_categories_beds"],
        expected["published_total_beds"],
        expected["sum_minus_published_total_beds"],
    ):
        raise AssertionError("historical QA ledger arithmetic does not reproduce")
    if discrepancy != 11:
        raise AssertionError("published discrepancy changed: manually verify original PDF")
    assert expected["classification"] == "HOLD_TOTAL_CONFLICT_11"

    planned = source["migration_intent_survey"]
    assert planned["kind"] == "anticipated_destinations_NOT_REALIZED"
    assert planned["survey_observation_date"] == "2021-10-01"
    assert planned["planned_destination_date"] == "2024-04-01"
    assert planned["responding_facilities"] == 132
    assert planned["responding_beds"] == 4049
    assert len(planned["categories"]) == 5
    assert sum(row["beds"] for row in planned["categories"]) == 4049
    assert planned["independent_qa"]["count_discrepancy"] == 0
    assert any(row["label"] == "未定" and row["beds"] == 1097 for row in planned["categories"])

    gates = source["classification_gates"]
    assert gates["historical_category_total_reconciled"] == "HOLD_TOTAL_CONFLICT_11"
    assert gates["source_side_final_year_2023_04_to_2024_03"] == "HOLD_NOT_IDENTIFIED"
    assert gates["survey_as_2024_observed"] == "BLOCK"
    assert gates["2024_zero_imputation"] == "BLOCK_STRUCTURAL_NA"
    assert gates["statistical_modelling"] == "HOLD_NOT_AUTHORIZED"
    assert source["raw_data_modified"] is False
    assert source["missing_values_imputed"] is False
    assert source["statistical_analysis_performed"] is False

    return {
        "audit_integrity": "PASS_LEDGER_REPRODUCTION",
        "historical_source_table_aggregate": "HOLD_TOTAL_CONFLICT_11",
        "historical_reporting_end": "2023-03",
        "historical_published_total_beds": raw_total,
        "historical_category_sum_beds": category_sum,
        "historical_category_minus_total_beds": discrepancy,
        "plan_status": "PASS_PLAN_ONLY_NOT_REALIZED",
        "plan_survey_date": planned["survey_observation_date"],
        "plan_reported_target_date": planned["planned_destination_date"],
        "plan_sample_beds": planned["responding_beds"],
        "plan_undecided_beds": 1097,
        "final_year_actual_flow": "HOLD_NOT_IDENTIFIED",
        "modeling_allowed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    args = parser.parse_args()
    with args.ledger.open("r", encoding="utf-8") as file:
        record = json.load(file)
    result = audit(record)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, KeyError, ValueError) as exc:
        print(f"A04_QA_FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
