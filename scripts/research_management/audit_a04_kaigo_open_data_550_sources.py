#!/usr/bin/env python3
"""Source-preserving A04 acquisition QA for MHLW 介護サービス情報公表 open data 550.

Only source ingestion, archive checks, transcription to lossless UTF-8 CSV,
row/schema and ID quality checks; NO migration estimation or statistical analysis.

Official registry:
https://www.mhlw.go.jp/stf/kaigo-kouhyou_opendata.html
The ministry labels 2024-06-30 data exported on 2024-07-04, although the
linked ZIP filename embeds an earlier timestamp. Preserve both facts.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile, BadZipFile

ROOT = Path(__file__).resolve().parents[2]
PAGE = "https://www.mhlw.go.jp/stf/kaigo-kouhyou_opendata.html"
SOURCES = [
    {
        "label": "2024-06-30",
        "url": "https://www.mhlw.go.jp/content/12300000/jigyosho_550_all_20240701185442.zip",
        "format": "zip",
        "page_stated_export_date": "2024-07-04",
        "required": True,
    },
    {
        "label": "2023-06-30",
        "url": "https://www.mhlw.go.jp/content/12300000/jigyosho_550_all_20230703110858.zip",
        "format": "zip",
        "page_stated_export_date": "2023-07-03",
        "required": False,
    },
    {
        "label": "2024-12-31",
        "url": "https://www.mhlw.go.jp/content/12300000/jigyosho_550_all_20250106193106.csv",
        "format": "csv",
        "page_stated_export_date": "2025-01-06",
        "required": False,
    },
]
RAWROOT = ROOT / "data/raw/mhlw/care_information_publication_550"
METADIR = ROOT / "data/metadata/a04"
ARTIFACT = ROOT / "artifacts/a04_kaigo_open_data_550_20261202"
TOKYO = timezone(timedelta(hours=9))


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def acquire(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "COVID19-Pandemic-Research/1.0 academic-source-audit", "Accept": "application/zip,text/csv,application/octet-stream,*/*"})
    with urlopen(request, timeout=40) as response:
        content = response.read(16 * 1024 * 1024 + 1)
        if len(content) > 16 * 1024 * 1024:
            raise ValueError("Downloaded source exceeds 16MiB download safety limit")
        if not content:
            raise ValueError("Empty source file")
        return content


def decode_csv(raw: bytes) -> tuple[str, str, list[list[str]]]:
    errors = []
    for encoding in ("utf-8-sig", "cp932", "shift_jis"):
        try:
            text = raw.decode(encoding, errors="strict")
            parsed = list(csv.reader(io.StringIO(text, newline="")))
            if not parsed or not parsed[0] or len(parsed[0]) < 3:
                raise ValueError("Unexpected empty or very narrow CSV")
            max_columns = max(len(x) for x in parsed)
            if any(len(x) != max_columns for x in parsed):
                raise ValueError("Unbalanced CSV row width (preserve raw and block derived output)")
            return encoding, text, parsed
        except (UnicodeDecodeError, ValueError) as e:
            errors.append(str(e)[:180])
    raise ValueError("No lossless supported source CSV decoding: " + "; ".join(errors))


def archive_payload(blob: bytes, kind: str) -> tuple[bytes, dict]:
    if kind == "csv":
        return blob, {"container": "csv", "original_csv_sha256": sha256(blob)}
    if not blob.startswith(b"PK"):
        raise ValueError("ZIP source does not start with PK; possible denied access response")
    with ZipFile(io.BytesIO(blob)) as archive:
        files = [x for x in archive.infolist() if not x.is_dir()]
        names = [x.filename for x in files]
        candidates = [x for x in files if x.filename.lower().endswith(".csv")]
        if len(candidates) != 1:
            raise ValueError(f"Expected one CSV inside ZIP; found {len(candidates)}: {names!r}")
        if candidates[0].file_size > 16 * 1024 * 1024:
            raise ValueError("CSV uncompressed source exceeds safety limit")
        raw = archive.read(candidates[0])
    return raw, {
        "container": "zip",
        "archive_members": names,
        "selected_csv_member": candidates[0].filename,
        "original_csv_sha256": sha256(raw),
    }


def store_source(spec: dict) -> dict:
    label = spec["label"]
    report = {
        "observation_date_as_labeled": label,
        "service_code": "550",
        "source_url": spec["url"],
        "official_listing_page": PAGE,
        "web_page_export_date": spec["page_stated_export_date"],
        "required_for_current_target": spec["required"],
        "source_kind": spec["format"],
    }
    try:
        blob = acquire(spec["url"])
        raw, detail = archive_payload(blob, spec["format"])
        encoding, _, rows = decode_csv(raw)
        headers = rows[0]
        data = rows[1:]
        if len(data) == 0:
            raise ValueError("No CSV data rows")
        if any(not name.strip() for name in headers) or len(set(headers)) != len(headers):
            raise ValueError("Blank or duplicate headers")
        if any(not any(cell.strip() for cell in row) for row in data):
            raise ValueError("Empty data row")
        report.update(detail)
        report.update({
            "download": "PASS",
            "compressed_or_original_byte_length": len(blob),
            "source_sha256": sha256(blob),
            "source_csv_original_byte_length": len(raw),
            "source_csv_encoding": encoding,
            "rows_excluding_header": len(data),
            "columns": len(headers),
            "column_names_original": headers,
            "unique_facilities_not_estimated": True,
            "conversion_origin_not_inferred": True,
        })
        # Archive the actual downloaded bytes in the Actions artifact, not the repo.
        ARTIFACT.mkdir(parents=True, exist_ok=True)
        (ARTIFACT / (label + ("_original.zip" if spec["format"] == "zip" else "_original.csv"))).write_bytes(blob)
        # A decoded, valid row-for-row UTF-8 CSV is placed in the working tree.
        # It must be labeled as a transcoding, not original source bytes.
        target = RAWROOT / label / "550_care_medical_institute_transcoded_utf8.csv"
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerows(rows)
        written = target.read_bytes()
        report["transcoded_path"] = str(target.relative_to(ROOT))
        report["transcoded_sha256"] = sha256(written)
        report["transcode_preserves_csv_logical_cells"] = True
        # Only evaluate literal field names; don't guess how administrative IDs work.
        hints = [h for h in headers if "事業所番号" in h or "介護保険事業所番号" in h]
        report["possible_facility_identifier_columns"] = hints
        report["identifier_uniqueness_not_yet_assured"] = True
        report["bed_capacity_not_assumed_available"] = True
        print("SOURCE_PASS", label, "rows", len(data), "columns", len(headers),
              "encoding", encoding, "sha256", report["source_sha256"])
        print("HEADER_NAMES", label, json.dumps(headers, ensure_ascii=False))
        return report
    except (OSError, ValueError, BadZipFile, HTTPError, URLError, UnicodeError) as error:
        report["download"] = "FAIL"
        report["error"] = type(error).__name__ + ": " + str(error)[:700]
        print("SOURCE_FAIL", label, report["error"])
        return report


def main() -> int:
    now = datetime.now(TOKYO).isoformat(timespec="seconds")
    reports = [store_source(source) for source in SOURCES]
    required_ok = all(row["download"] == "PASS" for row in reports if row["required_for_current_target"])
    manifest = {
        "schema": "A04_MHLW_KAIGO_OPEN_DATA_550_V1",
        "recorded_at_jst": now,
        "source_listing": PAGE,
        "source_service_code": "550",
        "target_observation_date": "2024-06-30",
        "required_2024_june_source_download": "PASS" if required_ok else "FAIL",
        "facility_source_data_vs_old_nursingcare_hospital_conversions": "NO_AUTOMATIC_LINK",
        "cross_sectional_publication_only": True,
        "identifier_and_service_code_cannot_prove_prior_hospital_or_bed_transfer": True,
        "comparison_with_opening_status_2024_04_01": "HOLD_DIFFERENT_SOURCES_AND_DATES",
        "source_files": reports,
        "no_rates_or_differences_estimated": True,
        "no_data_imputation": True,
        "no_statistical_analysis": True,
        "downloaded_original_archives_stored_only_in_workflow_artifact": True,
    }
    METADIR.mkdir(parents=True, exist_ok=True)
    ARTIFACT.mkdir(parents=True, exist_ok=True)
    out = METADIR / "a04_kaigo_open_data_550_source_acquisition_20261202.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ARTIFACT / "qa_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("SOURCE_GATE", manifest["required_2024_june_source_download"])
    print("JST_RECORD", now)
    return 0 if required_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
