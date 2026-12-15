"""Reconcile the three published national COVID-19 daily series."""
import csv
import io
import json
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
import subprocess

from acquisition_qa import JST, ROOT, acquisition_dates, digest, write_json

BASE = "MASTER_01_Epidemiology/data"
SAVED = {
    "E00-1": ("01_New_cases/national_new_cases_daily_20200116_20230508.csv", "New_cases"),
    "E00-7": ("03_Severe_cases/national_severe_cases_daily_20200509_20230508_with_7dMA.csv", "Severe_cases"),
    "E00-8": ("04_Deaths/national_deaths_daily_20200509_20230508_with_7dMA.csv", "Deaths_cumulative"),
}
ORIGINAL = ROOT / "data/raw/research/r143"
SOURCE_DOC = "https://www.mhlw.go.jp/stf/covid-19/open-data.html"


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def run():
    metadata = {r["file"]: r for r in json.loads((ORIGINAL / "manifest.json").read_text())}
    results = {}
    for item, (name, field) in SAVED.items():
        filename = f"{item}.csv"
        raw = (ORIGINAL / filename).read_bytes()
        bound = metadata[filename]
        if digest(raw) != bound["sha256"]:
            raise ValueError(f"Official original integrity mismatch for {item}")
        path = f"{BASE}/{name}"
        saved_bytes = subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT)
        official_rows = rows(raw)
        official = {acquisition_dates(row["Date"])[0]: row for row in official_rows}
        stored = rows(saved_bytes)
        keys = [row["Date"] for row in stored]
        start = datetime.fromisoformat(keys[0])
        if (len(official) != len(official_rows) or
                keys != [(start + timedelta(days=i)).date().isoformat() for i in range(len(keys))]):
            raise ValueError(f"Duplicate official dates or non-contiguous saved dates for {item}")
        matches = sum(int(row[field]) == int(official[row["Date"]]["ALL"]) for row in stored)
        key_set = set(keys)
        extra = {day: row["ALL"] for day, row in official.items() if day not in key_set}
        result = {
            "original_path": str((ORIGINAL / filename).relative_to(ROOT)),
            "official_url": bound["url"], "official_sha256": bound["sha256"],
            "official_reacquired_at_jst": bound["recorded_at_jst"], "definition_source": SOURCE_DOC,
            "saved_path": path, "saved_sha256": digest(saved_bytes),
            "period": [keys[0], keys[-1]], "cells_compared": len(keys), "cells_matched": matches,
            "official_dates_outside_saved_scope": extra,
        }
        if matches != len(keys):
            raise ValueError(f"Official value mismatch for {item}")
        if item == "E00-1":
            if extra or len(keys) != 1209:
                raise ValueError("Published national case coverage changed")
            checks = sum(int(row["ALL"]) == sum(int(v.strip()) for k, v in row.items()
                         if k not in {"Date", "ALL"}) for row in official_rows)
            if checks != len(keys):
                raise ValueError("Official national cases do not reconcile to prefectures")
            result.update(national_prefecture_sum_matches=checks,
                          initial_acquisition_documented_jst="2026-11-17T17:31:19+09:00",
                          initial_acquisition_evidence=f"{BASE}/01_New_cases/README.md",
                          definition="厚労省全国ALL、報告日ベースの日次新規陽性報告数。人。",
                          independent_series="全国公表CSVの全日と照合。2020-05-08の速報との差は定義資料に記録。",
                          decision="PASS")
        elif item == "E00-7":
            result.update(decision="HOLD", unresolved=[
                "2020-05-09以前の補助資料は人工呼吸器・ICU等の異なる定義と観測点を含む",
                "2023-05-09公表末日の採用可否と地域欠測の扱い",
            ])
        else:
            values = [int(official[day]["ALL"]) for day in keys]
            increments = [None, *(b - a for a, b in zip(values, values[1:]))]
            if stored[0]["Deaths_reported_increment"]:
                raise ValueError("First mortality increment must be missing")
            increment_matches = sum(int(row["Deaths_reported_increment"]) == value
                                    for row, value in zip(stored[1:], increments[1:], strict=True))
            if increment_matches != len(keys) - 1:
                raise ValueError("Official-derived death increment mismatch")
            averages = 0
            average_cases = 0
            for i, row in enumerate(stored):
                saved_average = row["Deaths_reported_increment_7dMA"]
                if i < 7:
                    if saved_average:
                        raise ValueError("Seven-day average before valid window")
                    continue
                expected = Decimal(sum(increments[i - 6:i + 1])) / 7
                average_cases += 1
                averages += abs(Decimal(saved_average) - expected) <= Decimal("0.005")
            if averages != average_cases:
                raise ValueError("Mismatch in death seven-day average")
            result.update(increment_cells_matched=increment_matches, average_cells_matched=averages,
                          first_increment_state="NOT_APPLICABLE_NO_PREVIOUS_VALUE_IN_SERIES",
                          decision="HOLD", unresolved=[
                              "補助系列の公表日と報告日の連結・定義照合",
                              "2023-05-09の地域欠損と累積全国値の減少",
                          ])
        results[item] = result
    return {"recorded_at_jst": datetime.now(JST).isoformat(), "items": results, "formal_adoption": "HOLD"}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    write_json(args.report, run())
