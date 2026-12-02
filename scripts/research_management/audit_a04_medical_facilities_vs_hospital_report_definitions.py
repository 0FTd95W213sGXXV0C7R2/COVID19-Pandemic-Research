#!/usr/bin/env python3
"""Independent A04 source-definition audit against the archived A05 e-Stat API originals.

Checks the 24 medical-facility survey source metadata/axes without joining
numbers from the hospital report or performing statistical analysis.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from collections import Counter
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
EXPECTED_TAB = {
    "T7": "病院数",
    "T14": "病院の病床数",
    "T24": "人口10万対一般診療所の病床数",
}
ARCHIVE_ANNUAL_SHA256 = "0b52d71d81f30e67d2232a06b9c7f0ad1c7be60f89de14cbbb731623b9d4171c"

def arr(x):
    return x if isinstance(x, list) else [x]

def normal(value):
    return "".join(normalize("NFKC", str(value)).split())

def label_type(label):
    if label == "2017_E39":
        return 2017, "T7"
    if label in {"T7", "T14", "T24"}:
        return 2020, label
    year, series = label.split("_", 1)
    if len(year) != 4 or not year.isdigit():
        raise ValueError(f"Unrecognized archive table name: {label}")
    return int(year), series

def check():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    root = args.repo_root.resolve()
    ledger = json.loads(
        (root / "data/metadata/a04/a04_medical_facilities_vs_hospital_report_source_definition_2017_2024_20261202.json")
        .read_text(encoding="utf-8")
    )
    existing = json.loads((root / "data/metadata/a05/audit.json").read_text(encoding="utf-8"))
    ledger_index = {(x["year"], x["series"]): x for x in ledger["year_source_series_definition_ledger"]}
    existing_index = {x["label"]: x for x in existing["tables"]}
    errors = []
    checked = {}
    archive_manifest_checks = 0
    archive_originals = {}
    annual_sha_verified = False
    for path in sorted((root / "data/raw/a05").rglob("*.zip")):
        if any(x in {"monthly", "population"} for x in path.relative_to(root / "data/raw/a05").parts[:-1]):
            continue
        with zipfile.ZipFile(path) as z:
            meta_files = [name for name in z.namelist() if "_getMetaInfo_" in name]
            if not meta_files:
                continue
            if z.testzip() is not None:
                errors.append({"archive": str(path.relative_to(root)), "problem": "CRC_ERROR"})
                continue
            if path.name == "estat-a05-annual-46355050132.zip":
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                annual_sha_verified = digest == ARCHIVE_ANNUAL_SHA256
                if not annual_sha_verified:
                    errors.append({"archive": path.name, "problem": "ZIP_SHA256_MISMATCH", "got": digest})
            manifest = json.loads(z.read("manifest.json"))
            archive_manifest_checks += 1
            for rec in manifest:
                if "file" in rec:
                    actual = hashlib.sha256(z.read(rec["file"])).hexdigest()
                    if actual != rec["sha256"]:
                        errors.append({"file": rec["file"], "problem": "MANIFEST_CONTENT_SHA256_MISMATCH"})
            for name in meta_files:
                label = name.split("_getMetaInfo_", 1)[0]
                if label in archive_originals:
                    errors.append({"label": label, "problem": "DUPLICATE_ORIGINAL_METADATA"})
                    continue
                archive_originals[label] = (path, json.loads(z.read(name))["GET_META_INFO"]["METADATA_INF"])

    for label, (path, meta) in archive_originals.items():
        try:
            year, series = label_type(label)
        except ValueError as exc:
            errors.append({"label": label, "problem": str(exc)})
            continue
        entry = ledger_index.get((year, series))
        if entry is None:
            errors.append({"label": label, "problem": "NOT_IN_CROSSWALK"})
            continue
        if label != entry["archived_source_label"]:
            errors.append({"label": label, "problem": "ARCHIVE_LABEL_MISMATCH"})
        table_info = meta["TABLE_INF"]
        if str(table_info["@id"]) != entry["archived_stats_data_id"]:
            errors.append({"label": label, "problem": "ORIGINAL_SOURCE_ID_MISMATCH"})
        if table_info["TITLE"]["$"] != entry["source_title"]:
            errors.append({"label": label, "problem": "ORIGINAL_TABLE_TITLE_MISMATCH"})
        if str(table_info.get("SURVEY_DATE", "")) != entry["survey_date_metadata"]:
            errors.append({"label": label, "problem": "SURVEY_DATE_METADATA_MISMATCH"})
        axes = {
            ax["@id"]: arr(ax["CLASS"])
            for ax in arr(meta["CLASS_INF"]["CLASS_OBJ"])
        }
        actual_tab_label = str(axes["tab"][0]["@name"])
        if normal(actual_tab_label) != normal(EXPECTED_TAB[series]) or actual_tab_label != entry["measure_label"]:
            errors.append({"label": label, "problem": "METRIC_OR_TAB_MISMATCH"})
        geographical_axes = [
            key for key, values in axes.items()
            if any(str(x.get("@code")) == "00100" and x.get("@name") == "全国" for x in values)
        ]
        if geographical_axes != [entry["source_region_axis"]]:
            errors.append({"label": label, "problem": "REGION_AXIS_MISMATCH"})
            continue
        geography = [
            d for d in axes[geographical_axes[0]]
            if str(d.get("@level")) == "2" and str(d.get("@parentCode")) == "00100"
        ]
        if [normal(d["@name"]) for d in geography] != PREFECTURES:
            errors.append({"label": label, "problem": "PREFECTURE_COUNT_OR_ORDER_MISMATCH"})
        for axis_info in entry["axes"]:
            name = axis_info["axis"]
            if len(axes[name]) != axis_info["n_classifications"]:
                errors.append({"label": label, "axis": name, "problem": "CATEGORY_COUNT_MISMATCH"})
            total_cat = next((x for x in axes[name] if x.get("@name") == "総数"), None)
            expected_code = axis_info["all_category_code"]
            if (str(total_cat["@code"]) if total_cat else None) != expected_code:
                errors.append({"label": label, "axis": name, "problem": "ALL_CATEGORY_ID_MISMATCH"})
        special = any("特定機能病院" in str(x.get("@name", "")) for values in axes.values() for x in values)
        if series == "T7" and special != entry["has_special_function_hospital_relisted_category"]:
            errors.append({"label": label, "problem": "SPECIAL_HOSPITAL_CATEGORY_MISMATCH"})
        original_audit = existing_index.get(label)
        if original_audit is None or not original_audit["structural_pass"]:
            errors.append({"label": label, "problem": "ORIGINAL_ARCHIVE_STRUCTURAL_QA_NOT_PASS"})
        checked[f"{year}_{series}"] = {
            "source_stats_data_id": table_info["@id"],
            "original_archive": str(path.relative_to(root)),
            "region_axis": geographical_axes[0],
            "direct_published_measure": actual_tab_label,
            "prefecture_count": len(geography),
            "structure_verified": True,
        }

    expected = {f"{year}_{kind}" for year in range(2017, 2025) for kind in ("T7", "T14", "T24")}
    if set(checked) != expected:
        errors.append({"problem": "NOT_ALL_24_EXPECTED_TABLES", "missing": sorted(expected - set(checked)),
                       "extra": sorted(set(checked) - expected)})
    if len(ledger_index) != 24 or len(existing_index) != 24:
        errors.append({"problem": "CROSSWALK_NOT_24_TABLES", "ledger": len(ledger_index), "original": len(existing_index)})
    if not annual_sha_verified:
        errors.append({"problem": "ANNUAL_ORIGINAL_ZIP_SHA_UNVERIFIED"})
    expected_report = {"source_tables": 24, "stat_data_ids_consistent_with_catalog": 24,
                       "prefecture_mappings_checked": 1128, "published_rates_not_absolute_beds": 8}
    for name, value in expected_report.items():
        if ledger["summary"].get(name) != value:
            errors.append({"problem": "LEDGER_SUMMARY_MISMATCH", "key": name})
    if ledger.get("authorized_statistical_analysis") is not False:
        errors.append({"problem": "STATISTICAL_ANALYSIS_MUST_REMAIN_HOLD"})

    report = {
        "recorded_at_jst": datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Tokyo")).isoformat(),
        "analysis_authorized": False,
        "raw_sources_modified": False,
        "original_archive_sha256_independently_recomputed": annual_sha_verified,
        "archive_manifest_files_sha256_checked": True,
        "archive_families_with_metadata_checked": archive_manifest_checks,
        "year_series_checked": len(checked),
        "prefecture_category_mappings_checked": len(checked) * 47,
        "metadata_source_checks": checked,
        "errors": errors,
        "all_checks_passed": len(errors) == 0,
    }
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        path = args.output if args.output.is_absolute() else root / args.output
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(output, encoding="utf-8")
    else:
        print(output)
    return 0 if not errors else 1

if __name__ == "__main__":
    raise SystemExit(check())
