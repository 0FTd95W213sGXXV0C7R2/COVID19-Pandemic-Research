#!/usr/bin/env python3
"""A04 pre-analysis QA of published MHLW service-550 public facility lists.

Checks exact transcoded source hashes, scope and identifier stability CANDIDACY.
DOES NOT infer opening/closing events, bed transfers, or population totals.
Service-publication facility lists are NOT the ministry's 2024-04-01
administrative opening-status universe.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_MANIFEST = ROOT / "data/metadata/a04/a04_kaigo_open_data_550_source_acquisition_20261202.json"
OUTPUT = ROOT / "data/metadata/a04/a04_kaigo_550_facility_identifier_missingness_gate_20261202.json"
JST = timezone(timedelta(hours=9))
DATES = ("2023-06-30", "2024-06-30", "2024-12-31")
EXPECTED_NUM_ROWS = {"2023-06-30": 726, "2024-06-30": 812, "2024-12-31": 851}
EXPECTED_BLANK_CAPACITY = {"2023-06-30": 402, "2024-06-30": 405, "2024-12-31": 385}
CANONICAL_PREFECTURES = set(
    "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 "
    "埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 "
    "岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 "
    "鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 "
    "佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県"
    .split()
)


def insist(flag: bool, message: str) -> None:
    if not flag:
        raise AssertionError(message)


def digest(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def qa() -> dict:
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    insist(manifest.get("required_2024_june_source_download") == "PASS", "Acquisition gate must be PASS")
    entries = {x["observation_date_as_labeled"]: x for x in manifest["source_files"]}
    insist(set(entries) == set(DATES), "Exactly three original source dates required")
    identifiers_by_date: dict[str, set[str]] = {}
    checks = {}
    for date in DATES:
        metadata = entries[date]
        insist(metadata["download"] == "PASS", f"{date}: source acquisition must be PASS")
        path = ROOT / metadata["transcoded_path"]
        raw = path.read_bytes()
        insist(digest(raw) == metadata["transcoded_sha256"], f"{date}: source byte SHA mismatch")
        with path.open(encoding="utf-8", newline="") as fh:
            rdr = csv.DictReader(fh)
            headers = rdr.fieldnames or []
            insist(len(headers) == 24 and len(headers) == len(set(headers)),
                   f"{date}: 24 source columns without duplicate headers required")
            insist(headers == metadata["column_names_original"],
                   f"{date}: original 24-column schema changed")
            rows = list(rdr)
        insist(len(rows) == EXPECTED_NUM_ROWS[date] == metadata["rows_excluding_header"],
               f"{date}: row count unexpected")
        ids = [r["事業所番号"] for r in rows]
        pref = [r["都道府県名"] for r in rows]
        capacity = [r["定員"] for r in rows]
        insist(all(x.strip() for x in ids), f"{date}: missing facility ID")
        insist(len(set(ids)) == len(ids), f"{date}: duplicate facility ID")
        insist(set(pref) == CANONICAL_PREFECTURES, f"{date}: incomplete prefecture universe")
        insist(all(r["サービスの種類"] == "介護医療院" for r in rows),
               f"{date}: service 550 taxonomy unexpected")
        blank_capacity = sum(not v.strip() for v in capacity)
        insist(blank_capacity == EXPECTED_BLANK_CAPACITY[date],
               f"{date}: capacity missingness changed")
        insist(all(not v or v.isascii() and v.isdecimal() for v in capacity),
               f"{date}: unexpected nonnumeric capacity cell")
        ids_set = set(ids)
        identifiers_by_date[date] = ids_set
        checks[date] = {
            "source_csv_transcoded_path": metadata["transcoded_path"],
            "transcoded_csv_sha256": metadata["transcoded_sha256"],
            "rows": len(rows),
            "columns": len(headers),
            "service_label_unique": "介護医療院",
            "distinct_prefectures": len(set(pref)),
            "unique_nonblank_facility_ids": len(ids_set),
            "missing_facility_ids": 0,
            "duplicate_facility_ids": 0,
            "capacity_blank_cells": blank_capacity,
            "capacity_present_numeric_cells": len(rows) - blank_capacity,
            "capacity_total": "HOLD_NOT_CALCULATED_DUE_TO_SOURCE_MISSINGNESS",
            "facility_row_count_vs_admin_facility_count": "HOLD_DIFFERENT_COLLECTION_FRAME",
            "dates_reported_by_source": date,
        }
        print("FACILITY_QA_PASS", date, "rows", len(rows),
              "unique_ids", len(ids_set), "prefectures", len(set(pref)),
              "blank_capacity", blank_capacity)
    # Only ID presence in common is recorded as a linkage-availability diagnostic;
    # no classification of new/open/closed/migrated entities is permitted.
    key_presence = [
        {
            "dates": [left, right],
            "same_text_identifier_present_in_both": len(
                identifiers_by_date[left] & identifiers_by_date[right]),
            "interpretation": "POTENTIAL_LINK_KEY_MATCH_ONLY__NOT_OPENING_CLOSURE_OR_CONVERSION",
        }
        for left, right in (
            ("2023-06-30", "2024-06-30"),
            ("2024-06-30", "2024-12-31"),
        )
    ]
    return {
        "schema": "A04_KAIGO_SERVICE_550_IDENTIFIER_AND_MISSINGNESS_PREANALYSIS_GATE_V1",
        "recorded_at_jst": datetime.now(JST).isoformat(timespec="seconds"),
        "official_primary_registry": manifest["source_listing"],
        "source_manifest": str(SOURCE_MANIFEST.relative_to(ROOT)),
        "qa_status": "PASS_SOURCE_HASH_SCHEMA_IDS_PREFECTURES__HOLD_CAPACITY_AND_CONVERSION",
        "per_observation_date": checks,
        "identifier_presence_only": key_presence,
        "source_code_550": True,
        "id_not_assumed_to_identify_former_hospital": True,
        "id_not_assumed_immutable_after_reorganization": True,
        "no_event_history_in_source_data": True,
        "no_capacity_missingness_imputed": True,
        "no_national_capacity_total_calculated": True,
        "no_facility_opening_or_closure_counts_calculated": True,
        "no_bed_conversion_count_calculated": True,
        "no_stats_or_causal_analysis": True,
        "original_pdf_csv_not_modified": True,
    }


if __name__ == "__main__":
    result = qa()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print("GATE", result["qa_status"], "recorded_at_jst", result["recorded_at_jst"])
