#!/usr/bin/env python3
"""Fail-closed archive and non-adoption audit of e-Stat monthly wages index."""
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import re
import urllib.request

SOURCE_URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032189777&fileKind=1"
STAT_INF_ID = "000032189777"
PRIOR_SHA256 = "6b3c6cf3dc54df118b56e67766a3511dbad0cfdc9d3735559d4f6af84ae5e5cd"
EXPECTED_METRIC = "実質賃金指数（現金給与総額）"
REQUIRED_COLUMNS = ("種別", "年", "月", "産業分類", "規模", "就業形態", EXPECTED_METRIC)
ROOT = pathlib.Path("data/raw/c02/recovery/20261207")
CURATED = pathlib.Path("data/curated/c02")
AUDIT = pathlib.Path("data/audits/C02_REAL_WAGE_INDEX_ORIGINAL_RUN21_20261207.json")
MAX_BYTES = 32 * 1024 * 1024


def now_jst():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat()


def save_report(report):
    AUDIT.parent.mkdir(parents=True, exist_ok=True)
    AUDIT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def acquire():
    req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "COVID19-Pandemic-Research/1.0 (official statistics archival audit)"})
    chunks = []
    total = 0
    with urllib.request.urlopen(req, timeout=90) as response:
        meta = {"http_status": response.status, "final_url": response.geturl(), "content_type": response.headers.get("Content-Type")}
        if response.status != 200:
            raise ValueError("HTTP response was not successful")
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_BYTES:
                raise ValueError("Official response exceeded 32MiB fail-closed cap")
            chunks.append(chunk)
        length = response.headers.get("Content-Length")
        if length and int(length) != total:
            raise ValueError("Truncated download compared to Content-Length")
    raw = b"".join(chunks)
    if not raw or raw[:1024].lstrip().lower().startswith((b"<html", b"<!doctype", b"<?xml")):
        raise ValueError("HTML/XML/empty payload is not a CSV original")
    meta.update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    return raw, meta


def validate_and_extract(raw, report):
    text = raw.decode("cp932", errors="strict")
    if "\x00" in text:
        raise ValueError("NUL found in decoded CSV")
    reader = csv.DictReader(io.StringIO(text), strict=True)
    headers = reader.fieldnames
    if not headers or len(headers) != len(set(headers)):
        raise ValueError("Missing or duplicated CSV columns")
    if not all(x in headers for x in REQUIRED_COLUMNS):
        raise ValueError("Required index header unavailable: " + repr(headers))
    report["header"] = headers
    observed = {}
    target_year_rows = 0
    for line, item in enumerate(reader, 2):
        if None in item or any(v is None for v in item.values()):
            raise ValueError("Inconsistent CSV width on source row " + str(line))
        if not item["年"].isdigit():
            continue
        year = int(item["年"])
        if year not in range(2017, 2025):
            continue
        target_year_rows += 1
        if (item["産業分類"].strip(), item["規模"].strip(), item["就業形態"].strip()) != ("TL", "T", "0"):
            continue
        if item["種別"].strip() != "指数":
            continue
        tok = item["月"].strip()
        if tok == "CY":
            frequency, period = "year", str(year)
        elif re.fullmatch(r"0[1-9]|1[0-2]", tok):
            frequency, period = "month", f"{year}-{tok}"
        else:
            continue
        value = item[EXPECTED_METRIC].strip()
        if value and not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", value):
            raise ValueError(f"Unexpected nonnumeric index at source row {line}: {value!r}")
        key = (frequency, period)
        if key in observed:
            raise ValueError("Duplicate index period: " + repr(key))
        observed[key] = {"year": year, "frequency": frequency, "period": period, "value": value,
                         "raw_source_row": line, "metric": EXPECTED_METRIC}
    expected = {("year", str(y)) for y in range(2017, 2025)}
    expected |= {("month", f"{y}-{m:02}") for y in range(2017, 2025) for m in range(1, 13)}
    missing = sorted(expected - set(observed))
    numeric = sum(bool(v["value"]) for v in observed.values())
    report.update(encoding="cp932", source_rows_in_2017_2024=target_year_rows,
                  target_rows=len(observed), target_numeric=numeric,
                  expected_periods=len(expected), missing_periods=missing,
                  unexpected_periods=sorted(set(observed) - expected),
                  target_selector={"industry": "TL", "size": "T", "employment": "0",
                                   "source_kind": "指数", "metric": EXPECTED_METRIC},
                  base_year="2020-average=100 in prior crosswalk; independent provenance review still required")
    if missing or len(observed) != len(expected):
        raise ValueError("Incomplete real-wage index coverage; do not certify")
    return [observed[k] for k in sorted(observed, key=lambda z: (z[1], z[0]))]


def main():
    report = {
        "recorded_at_jst": now_jst(), "statInfId": STAT_INF_ID, "publisher": "厚生労働省",
        "source_url": SOURCE_URL, "source_listing_url": "https://www.e-stat.go.jp/stat-search/files?stat_infid=000032189777",
        "attribution": "出典：厚生労働省「毎月勤労統計調査 全国調査」／e-Stat",
        "license_url": "https://www.e-stat.go.jp/terms-of-use",
        "prior_archived_sha256_20261128": PRIOR_SHA256,
        "formal_adoption": "HOLD", "statistical_analysis": "STOPPED",
        "status": "STARTED"
    }
    try:
        raw, info = acquire()
        report.update(info)
        rows = validate_and_extract(raw, report)
        same_vintage = info["sha256"] == PRIOR_SHA256
        report["same_byte_version_as_20261128"] = same_vintage
        ROOT.mkdir(parents=True, exist_ok=True)
        CURATED.mkdir(parents=True, exist_ok=True)
        # A changed upstream original is saved separately; never overwrite the old name.
        suffix = "" if same_vintage else "_" + info["sha256"][:12]
        original = ROOT / f"{STAT_INF_ID}{suffix}.csv"
        if original.exists() and hashlib.sha256(original.read_bytes()).hexdigest() != info["sha256"]:
            raise ValueError("Refusing to overwrite nonmatching retained raw original")
        if not original.exists():
            original.write_bytes(raw)
        report["original_path"] = str(original)
        filtered = CURATED / f"c02_real_wage_index_2017_2024_{info['sha256'][:12]}_run21.csv"
        with filtered.open("w", encoding="utf-8", newline="") as fp:
            writer = csv.DictWriter(fp, fieldnames=["year", "frequency", "period", "value",
                            "raw_source_row", "metric", "source_sha256", "source_statInfId"])
            writer.writeheader()
            for record in rows:
                writer.writerow({**record, "source_sha256": info["sha256"], "source_statInfId": STAT_INF_ID})
        report.update(filtered_path=str(filtered),
                      status="SAME_VINTAGE_104_PERIODS_SOURCE_CELLS_CONFIRMED" if same_vintage
                      else "NEW_VINTAGE_104_PERIODS_SOURCE_CELLS_CONFIRMED__RECONCILIATION_REQUIRED")
    except Exception as exc:
        report.update(status="FAILED__NOT_ADOPTED", error=repr(exc))
        save_report(report)
        raise
    save_report(report)
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("header", "missing_periods", "unexpected_periods")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
