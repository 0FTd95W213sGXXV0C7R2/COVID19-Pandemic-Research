#!/usr/bin/env python3
"""A04 source-structure QA for care-medical-institute stocks and origin categories.

Re-verifies transcribed official-source tables. No changes, regressions, imputation,
patient-flow identification, or migration-flow estimates are performed.

Sources:
  2024-10-29 revised MHLW official opening-status report, PDF pp.1–2
  https://www.mhlw.go.jp/content/12300000/001297390.pdf
  MHLW 2023 meeting report, source slide PDF p.9 (March-31 history)
  https://www.mhlw.go.jp/content/12300000/001131789.pdf
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "data/raw/mhlw/care_medical_institute"
PREF_FILE = BASE / "opening_status_20241029_revised/prefecture_facilities_and_care_beds_202306_202404.csv"
ORIGIN_FILE = BASE / "opening_status_20241029_revised/origin_category_facilities_and_care_beds_202306_202404.csv"
HISTORY_FILE = BASE / "historical_march31_2019_2023_national_totals_from_2023_meeting_chart.csv"

DATES = ("2023-06-30", "2023-09-30", "2023-12-31", "2024-04-01")
NATIONAL_FACILITIES = dict(zip(DATES, (794, 802, 816, 926)))
NATIONAL_CARE_BEDS = dict(zip(DATES, (46848, 47326, 47934, 53183)))
TYPE_I_FACILITIES = dict(zip(DATES, (529, 534, 541, 600)))
TYPE_II_FACILITIES = dict(zip(DATES, (259, 263, 269, 319)))
TYPE_MIXED_FACILITIES = dict(zip(DATES, (6, 5, 6, 7)))
TYPE_I_BEDS = dict(zip(DATES, (34030, 34306, 34665, 37568)))
TYPE_II_BEDS = dict(zip(DATES, (12818, 13020, 13269, 15615)))
PREFECTURES = (
    "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 "
    "埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 "
    "岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 "
    "鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 "
    "佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県"
).split()
ORIGIN_CODES = (
    "nursingcare_hospital nursingcare_clinic dementia_psychiatric "
    "nursingcare_longterm_health_facility medical_longterm_ward_fee1or2 "
    "medical_longterm_transitional_fee medical_longterm_clinic "
    "other_hospital_clinic_beds other_beds new_establishment"
).split()
OPENING_SOURCE = "https://www.mhlw.go.jp/content/12300000/001297390.pdf"
HISTORICAL_SOURCE = "https://www.mhlw.go.jp/content/12300000/001131789.pdf"


def demand(test: bool, description: str) -> None:
    if not test:
        raise AssertionError(description)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def nonnegative_number(row: dict[str, str], field: str) -> int:
    text = row[field]
    demand(text.isascii() and text.isdecimal(), f"Non-numeric/negative: {field} = {text!r}")
    return int(text)


def verify() -> dict:
    demand(len(PREFECTURES) == 47 and len(set(PREFECTURES)) == 47, "47 canonical regions")
    pref = read_csv(PREF_FILE)
    origins = read_csv(ORIGIN_FILE)
    history = read_csv(HISTORY_FILE)
    demand(len(pref) == 47 * 4, "Prefecture data must contain 188 original observations")
    demand(len(origins) == 10 * 4, "Origin data must contain 40 original observations")
    demand(len(history) == 5, "History must contain 5 source-chart observations")

    pref_by_date = defaultdict(list)
    for r in pref:
        date, name = r["observation_date"], r["prefecture"]
        demand(date in DATES and name in PREFECTURES, "Unexpected prefecture/date")
        demand(r["source_url"] == OPENING_SOURCE and
               r["source_revision_published"] == "2024-10-29",
               "Revised MHLW source path / revision must stay exact")
        pref_by_date[date].append(r)

    origin_by_date = defaultdict(list)
    for r in origins:
        demand(r["observation_date"] in DATES, "Unexpected origin date")
        demand(r["origin_code"] in ORIGIN_CODES, "Unexpected origin code")
        demand(r["source_url"] == OPENING_SOURCE and
               r["source_revision_date"] == "2024-10-29",
               "Origin source must be MHLW 2024-10-29 revision")
        origin_by_date[r["observation_date"]].append(r)

    checks = {
        "prefecture_rows": len(pref),
        "origin_category_rows": len(origins),
        "history_rows": len(history),
        "prefecture_national_facilities_sum": 0,
        "prefecture_national_beds_sum": 0,
        "origin_bed_category_sum": 0,
        "origin_facility_multi_source_nonadditivity": 0,
        "facility_type_i_ii_mixed_source_sum": 0,
        "bed_type_i_ii_source_sum": 0,
        "historical_facility_types_sum": 0,
        "historical_care_bed_types_sum": 0,
    }
    audit_by_date = {}
    for date in DATES:
        p, o = pref_by_date[date], origin_by_date[date]
        demand(len(p) == 47 and {r["prefecture"] for r in p} == set(PREFECTURES),
               f"{date}: canonical 47 prefectures exactly once")
        demand(len(o) == 10 and {r["origin_code"] for r in o} == set(ORIGIN_CODES),
               f"{date}: canonical 10 origin categories exactly once")
        pf = sum(nonnegative_number(r, "care_medical_institute_facilities_count") for r in p)
        pb = sum(nonnegative_number(r, "care_medical_institute_care_beds_count") for r in p)
        of = sum(nonnegative_number(r, "origin_facilities_count_nonadditive") for r in o)
        ob = sum(nonnegative_number(r, "origin_care_beds_count") for r in o)
        demand(pf == NATIONAL_FACILITIES[date], f"{date}: prefecture facility national sum")
        checks["prefecture_national_facilities_sum"] += 1
        demand(pb == NATIONAL_CARE_BEDS[date], f"{date}: prefecture care-bed national sum")
        checks["prefecture_national_beds_sum"] += 1
        demand(ob == NATIONAL_CARE_BEDS[date], f"{date}: origin bed national sum")
        checks["origin_bed_category_sum"] += 1
        # Official MHLW footnote: multiple contributing establishments may converge.
        # Origin facility counts are NOT a partition of destination facilities.
        demand(of > pf, f"{date}: do not classify origin facility counts as additive")
        checks["origin_facility_multi_source_nonadditivity"] += 1
        demand(TYPE_I_FACILITIES[date] + TYPE_II_FACILITIES[date] +
               TYPE_MIXED_FACILITIES[date] == NATIONAL_FACILITIES[date],
               f"{date}: official I/II/mixed facility totals")
        checks["facility_type_i_ii_mixed_source_sum"] += 1
        demand(TYPE_I_BEDS[date] + TYPE_II_BEDS[date] == NATIONAL_CARE_BEDS[date],
               f"{date}: official I/II care-bed totals")
        checks["bed_type_i_ii_source_sum"] += 1
        nursing_hosp = next(r for r in o if r["origin_code"] == "nursingcare_hospital")
        nursing_clinic = next(r for r in o if r["origin_code"] == "nursingcare_clinic")
        audit_by_date[date] = {
            "facilities_national_published": NATIONAL_FACILITIES[date],
            "care_beds_national_published": NATIONAL_CARE_BEDS[date],
            "prefecture_facilities_sum": pf,
            "prefecture_care_beds_sum": pb,
            "origin_facility_category_sum_not_additive": of,
            "origin_care_bed_category_sum": ob,
            "origin_nursingcare_hospital_care_beds": nonnegative_number(
                nursing_hosp, "origin_care_beds_count"),
            "origin_nursingcare_clinic_care_beds": nonnegative_number(
                nursing_clinic, "origin_care_beds_count"),
        }

    historic_dates = ("2019-03-31", "2020-03-31", "2021-03-31",
                      "2022-03-31", "2023-03-31")
    expected_history = ((150, 10028), (343, 21738), (572, 35442),
                        (677, 41212), (764, 45220))
    demand([r["observation_date"] for r in history] == list(historic_dates),
           "Historical March 31 source dates")
    for i, row in enumerate(history):
        demand(row["source_pdf"] == HISTORICAL_SOURCE and
               row["source_pdf_page"] == "9", "Historic source lineage")
        facility_type_sum = (
            nonnegative_number(row, "type_i_only_facilities") +
            nonnegative_number(row, "type_ii_only_facilities") +
            nonnegative_number(row, "mixed_type_facilities"))
        bed_type_sum = (nonnegative_number(row, "type_i_care_beds") +
                        nonnegative_number(row, "type_ii_care_beds"))
        demand(facility_type_sum == expected_history[i][0] ==
               nonnegative_number(row, "national_total_facilities"),
               "Historic official facility total")
        checks["historical_facility_types_sum"] += 1
        demand(bed_type_sum == expected_history[i][1] ==
               nonnegative_number(row, "national_total_care_beds"),
               "Historic official care-bed total")
        checks["historical_care_bed_types_sum"] += 1

    return {
        "gate": "PASS_SOURCE_STOCKS_AND_ORIGIN_CLASSIFICATIONS__HOLD_INDIVIDUAL_CONVERSION_FLOW",
        "source": OPENING_SOURCE,
        "source_revision_date": "2024-10-29",
        "observation_dates": list(DATES),
        "independent_historical_source": HISTORICAL_SOURCE,
        "qa": checks,
        "national_source_values": audit_by_date,
        "no_origin_facility_total_calculated_as_unique_facilities": True,
        "origin_care_beds_are_a_stock_classified_by_origin_not_a_period_conversion_flow": True,
        "2023_and_2024_october_care_services_surveys_kept_separate": True,
        "2023_hospital_report_june_beds_not_combined_with_care_institute_care_beds": True,
        "no_missingness_imputed": True,
        "no_statistical_analysis": True,
        "patient_transition_not_identified": True,
        "original_data_unchanged": True,
    }


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
