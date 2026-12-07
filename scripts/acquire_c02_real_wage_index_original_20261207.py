#!/usr/bin/env python3
"""Acquire and byte-verify an official e-Stat real-wage-index CSV; research adoption HOLD."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

JST = timezone(timedelta(hours=9))
URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032189777&fileKind=1"
EXPECTED_SHA256 = "6b3c6cf3dc54df118b56e67766a3511dbad0cfdc9d3735559d4f6af84ae5e5cd"
EXPECTED_BYTES = 16653823
RAW = Path("data/raw/c02/recovery/20261207/000032189777.csv")
OUTPUT = Path("data/curated/public_source_transcriptions/c02_maikin_real_wage_index_2017_2024_tl_t_0_20261207.csv")
AUDIT = Path("data/audits/C02_REAL_WAGE_INDEX_ORIGINAL_ACQUISITION_20261207.json")
METRIC = "実質賃金指数（現金給与総額）"
REQUIRED = {"種別", "年", "月", "産業分類", "規模", "就業形態", METRIC}
NUM = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)\Z")


def stamp() -> str:
    return datetime.now(JST).isoformat(timespec="seconds")


def write_audit(obj: dict) -> None:
    AUDIT.parent.mkdir(parents=True, exist_ok=True)
    AUDIT.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def get_source() -> tuple[bytes, dict]:
    failure = None
    for attempt in range(1, 4):
        try:
            request = Request(URL, headers={"User-Agent": "Covid19-Research-Original-Archive/1.0", "Accept": "text/csv,application/octet-stream,*/*"})
            with urlopen(request, timeout=45) as response:
                meta = {"url": URL, "final_url": response.url, "http_status": response.status, "content_type": response.headers.get("Content-Type", ""), "attempt": attempt}
                raw = response.read(25 * 1024 * 1024 + 1)
            if meta["http_status"] != 200 or len(raw) > 25 * 1024 * 1024 or not raw:
                raise ValueError("non-200, empty, or over-size response")
            if raw[:256].lower().lstrip().startswith((b"<!doctype", b"<html", b"<?xml")):
                raise ValueError("unexpected HTML/XML error payload")
            return raw, meta
        except Exception as exc:
            failure = repr(exc)
            if attempt < 3:
                time.sleep(2 * attempt)
    raise RuntimeError("Official-source acquisition failed: " + str(failure))


def main() -> int:
    audit = {
        "recorded_at_jst": stamp(),
        "target": "C02-12",
        "source": URL,
        "expected_bytes": EXPECTED_BYTES,
        "expected_sha256": EXPECTED_SHA256,
        "status": "FAILED_UNVERIFIED",
        "formal_adoption": "HOLD",
        "statistical_analysis": "STOPPED",
    }
    try:
        raw, meta = get_source()
        digest = hashlib.sha256(raw).hexdigest()
        audit.update(source_response=meta, bytes=len(raw), sha256=digest)
        if len(raw) != EXPECTED_BYTES or digest != EXPECTED_SHA256:
            raise ValueError("Source revision differs from previously audited archive; do not overwrite or silently rebase")
        text = raw.decode("cp932", errors="strict")
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            raise ValueError("Unexpected CSV header (missing selected metric or classification fields)")
        values = {}
        row_count = 0
        for line_no, row in enumerate(reader, 2):
            row_count += 1
            if None in row:
                raise ValueError("CSV row width mismatch at line " + str(line_no))
            year_text = (row["年"] or "").strip()
            if year_text not in {str(y) for y in range(2017, 2025)}:
                continue
            if (row["産業分類"] or "").strip() != "TL" or (row["規模"] or "").strip() != "T" or (row["就業形態"] or "").strip() != "0":
                continue
            if (row["種別"] or "").strip() != "指数":
                continue
            period = (row["月"] or "").strip()
            if period != "CY" and not re.fullmatch(r"0[1-9]|1[0-2]", period):
                continue
            value = (row[METRIC] or "").strip()
            if not NUM.fullmatch(value):
                raise ValueError("Missing or nonnumeric index observation for " + year_text + "-" + period)
            key = (int(year_text), period)
            if key in values:
                raise ValueError("Duplicate published index observation for " + repr(key))
            values[key] = {"year": int(year_text), "month_code": period, "real_wage_index": value, "original_csv_line": line_no}
        expected_keys = {(y, m) for y in range(2017, 2025) for m in ["CY"] + [f"{i:02d}" for i in range(1, 13)]}
        missing = sorted(expected_keys - set(values))
        excess = sorted(set(values) - expected_keys)
        audit.update(all_source_rows=row_count, target_index_rows=len(values), expected_index_rows=len(expected_keys), missing_keys=missing, unexpected_keys=excess)
        if missing or excess or len(values) != 104:
            raise ValueError("2017-2024 target index does not have exactly 8 annual and 96 monthly cells")
        if abs(float(values[(2020, "CY")]["real_wage_index"]) - 100.0) > 0.2:
            raise ValueError("Published 2020 annual index is not consistent with 2020=100; inspect base revision")
        if RAW.exists() and hashlib.sha256(RAW.read_bytes()).hexdigest() != digest:
            raise ValueError("Different existing raw original: refuse overwrite")
        RAW.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        RAW.write_bytes(raw)
        with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["calendar_year", "month_code", "frequency", "source_kind", "industry", "establishment_size", "employment_form", "metric", "value", "unit", "original_csv_line", "official_url", "original_sha256", "retrieved_at_jst"])
            writer.writeheader()
            for (year, period), item in sorted(values.items()):
                writer.writerow({"calendar_year": year, "month_code": period, "frequency": "annual" if period == "CY" else "monthly", "source_kind": "指数", "industry": "TL", "establishment_size": "T", "employment_form": "0", "metric": METRIC, "value": item["real_wage_index"], "unit": "index_2020_100", "original_csv_line": item["original_csv_line"], "official_url": URL, "original_sha256": digest, "retrieved_at_jst": audit["recorded_at_jst"]})
        audit.update(status="SOURCE_ORIGINAL_AND_104_TARGET_INDEX_CELLS_VERIFIED__FORMAL_ADOPTION_HOLD", raw_path=str(RAW), extract_path=str(OUTPUT), frequency={"monthly": 96, "annual": 8}, definitions={"target_metric": METRIC, "source_kind": "指数", "industry": "TL (調査産業計)", "size": "T (5人以上)", "employment": "0 (就業形態計)", "reference_2020_annual_index": values[(2020, "CY")]["real_wage_index"]}, gates=["Publication vintage is SHA-pinned; alternative revisions require independent audit", "Employment and index bases must be checked for cross-release comparability", "No population inference or causal model run", "No automatic research-register promotion"])
    except Exception as exc:
        audit.update(status="FAILED_CLOSED__NO_ADOPTION", error=repr(exc))
        write_audit(audit)
        print(json.dumps({"status": audit["status"], "error": repr(exc)}, ensure_ascii=False))
        return 1
    write_audit(audit)
    print(json.dumps({"status": audit["status"], "rows": len(values), "sha256": audit["sha256"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
