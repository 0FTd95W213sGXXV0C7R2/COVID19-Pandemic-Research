#!/usr/bin/env python3
"""A04 2023/2024 hospital-report June-end bed-category and transition audit.

Checks archived original CSV bytes against the preserved source registry and
longitudinal ledger; does not estimate temporal changes, fill any missing cell,
or establish causal measurement invariance.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from unicodedata import normalize

ROOT = Path(__file__).resolve().parents[2]
ANNUAL = ROOT / "data/metadata/a04/annual_longitudinal_source_pair_gate_2017_2024_20261202.json"
REGISTRY = ROOT / "data/processed/mhlw/hospital_report_prefecture/annual_v1/source_registry.csv"
TYPE_HEADERS = ("全病床", "精神病床", "感染症病床", "結核病床", "療養病床", "一般病床")
REGIONS = (
    "北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 "
    "新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 "
    "和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 "
    "大分 宮崎 鹿児島 沖縄"
).split()


def normalized(v: str) -> str:
    return "".join(normalize("NFKC", v).split())


def int_cell(v: str) -> int | None:
    return int(v) if v.isascii() and v.isdecimal() else None


def demand(ok: bool, why: str) -> None:
    if not ok:
        raise AssertionError(why)


def main() -> None:
    with ANNUAL.open(encoding="utf-8") as handle:
        ledger = json.load(handle)
    with REGISTRY.open(encoding="utf-8", newline="") as handle:
        source_registry = {(int(r["year"]), int(r["table"])): r for r in csv.DictReader(handle)}
    entries = {(r["year"], r["variable_id"]): r for r in ledger["year_variable_source_gate"]}
    checked = {"national_category_sum": 0, "prefecture_category_sum": 0,
               "prefecture_category_sum_non_numeric_hold": 0,
               "longterm_prefecture_numeric": 0,
               "nursingcare_2023_numeric_prefectures": 0,
               "nursingcare_2023_original_nonnumeric_prefectures": 0,
               "national_nursingcare_within_longterm": 0,
               "original_csv_sha256_checked": 0,
               "recorded_ledger_indicator_checks": 0}
    evidence = {}
    for year in (2023, 2024):
        path = ROOT / f"data/raw/mhlw/hospital_report_prefecture/annual/{year}/T13_{year}.csv"
        reg = source_registry[year, 13]
        demand(path.relative_to(ROOT).as_posix() == reg["path"], f"{year}: source path")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        demand(digest == reg["sha256"], f"{year}: original source SHA-256 mismatch")
        checked["original_csv_sha256_checked"] += 1
        with path.open(encoding=reg["encoding"] or "cp932", newline="") as handle:
            rows = list(csv.reader(handle))
        demand(len(rows) >= 51, f"{year}: insufficient 47-prefecture rows")
        header, national, pref = rows[2], rows[3], rows[4:51]
        demand(tuple(normalized(x) for x in header[1:7]) == TYPE_HEADERS,
               f"{year}: legal bed category header changed")
        demand(normalized(national[0]) == "全国", f"{year}: national row")
        demand(len(pref) == 47, f"{year}: prefecture rows")
        demand(all(normalized(row[0]) == REGIONS[i] for i, row in enumerate(pref)),
               f"{year}: prefecture row names and order")
        demand(len(header) == (8 if year == 2023 else 7),
               f"{year}: nursingcare relisted structural field existence")
        demand(all(len(row) >= (8 if year == 2023 else 7) for row in [national, *pref]),
               f"{year}: non-uniform source row width")
        long_id = entries[year, "hospital_beds_longterm_june"]
        total_id = entries[year, "hospital_beds_total_june"]
        care_id = entries[year, "hospital_beds_nursingcare_relisted_june"]
        demand(long_id["source_file_id"] == reg["source_file_id"], f"{year}: longterm source ID")
        demand(long_id["source_registered_sha256"] == digest, f"{year}: ledger source checksum")
        demand(long_id["reference_date"] == f"{year}-06-30", f"{year}: June-end reference date")
        demand(long_id["original_column"] == 6 and total_id["original_column"] == 2,
               f"{year}: legal bed total or longterm shifted")
        demand(int(national[5]) == int(long_id["original_national_value"]),
               f"{year}: longterm national ledger mismatch")
        demand(int(national[1]) == int(total_id["original_national_value"]),
               f"{year}: all-bed national ledger mismatch")
        checked["recorded_ledger_indicator_checks"] += 2
        all_rows = [national, *pref]
        for ridx, row in enumerate(all_rows):
            region = "全国" if ridx == 0 else REGIONS[ridx - 1]
            total, longterm = int_cell(row[1]), int_cell(row[5])
            demand(total is not None and longterm is not None,
                   f"{year}: all-bed/longterm must remain numeric at {region}")
            if ridx:
                checked["longterm_prefecture_numeric"] += 1
            component_numbers = [int_cell(x) for x in row[2:7]]
            if all(num is not None for num in component_numbers):
                demand(total == sum(component_numbers),
                       f"{year}: five non-relisted bed types don't equal all-beds at {region}")
                name = "national_category_sum" if ridx == 0 else "prefecture_category_sum"
                checked[name] += 1
            else:
                demand(ridx != 0, f"{year}: national component missing")
                checked["prefecture_category_sum_non_numeric_hold"] += 1
                # Never replace a nonnumeric symbol with zero.
            if year == 2023:
                subset = int_cell(row[7])
                if subset is None:
                    demand(ridx > 0, "2023: nursingcare national absent")
                    checked["nursingcare_2023_original_nonnumeric_prefectures"] += 1
                else:
                    demand(0 <= subset <= longterm,
                           f"2023: nursingcare relisted is not inside longterm at {region}")
                    if ridx == 0:
                        checked["national_nursingcare_within_longterm"] += 1
                    else:
                        checked["nursingcare_2023_numeric_prefectures"] += 1
        if year == 2023:
            demand(normalized(header[7]) == "介護療養病床(再掲)",
                   "2023: nursingcare must be a relisted field")
            demand(care_id["original_column"] == 8 and
                   care_id["source_status"] == "SOURCE_NONNUMERIC_HOLD",
                   "2023: nursingcare partial numeric status changed")
            demand(int(national[7]) == int(care_id["original_national_value"]),
                   "2023: nursingcare national original value changed")
        else:
            demand(care_id["original_column"] is None and
                   care_id["source_status"] == "STRUCTURALLY_NOT_APPLICABLE",
                   "2024: nursingcare is no longer separately reported")
            demand(all(len(row) == 7 for row in [national, *pref]),
                   "2024: care field must be physically absent, not zero / empty")
        evidence[year] = {
            "source_path": path.relative_to(ROOT).as_posix(),
            "source_id": reg["source_file_id"],
            "sha256": digest,
            "observation_date": f"{year}-06-30",
            "national_all_beds": int(national[1]),
            "national_longterm_beds": int(national[5]),
            "national_nursingcare_relisted": int(national[7]) if year == 2023 else None,
            "nursingcare_col_is_structurally_absent": year == 2024,
        }

    demand(checked["longterm_prefecture_numeric"] == 94, "2 years x 47 regions")
    demand(checked["national_category_sum"] == 2, "national five-category totals")
    demand(checked["nursingcare_2023_numeric_prefectures"] == 40,
           "2023 seven original nonnumeric care-bed prefecture symbols")
    demand(checked["nursingcare_2023_original_nonnumeric_prefectures"] == 7,
           "2023 original nonnumeric care-bed prefecture count")
    print(json.dumps({
        "gate": "SOURCE_DEFINITION_AND_ACCOUNTING_PASS__TRANSITION_INTERPRETATION_HOLD",
        "years": evidence,
        "qa": checked,
        "legal_bed_type_longterm_persists_in_2024": True,
        "nursingcare_relisted_2024": "STRUCTURAL_NOT_APPLICABLE",
        "2023_nursingcare_prefecture_nonnumeric_imputed": False,
        "medical_facilities_october_values_not_merged": True,
        "compositional_invariance_proven": False,
        "causal_inference_permitted": False,
        "original_sources_modified": False
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
