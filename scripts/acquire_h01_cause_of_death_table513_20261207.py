#!/usr/bin/env python3
"""Archive and profile the official 2024 vital-statistics upper volume table 5-13.
Do not equate the table's multi-vintage cause categories or automatic metrics with research evidence.
"""
import csv
import hashlib
import io
import json
import re
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))
STATINFID = "000040316506"
URL = f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={STATINFID}&fileKind=1"
RAW = Path(f"data/raw/mortality/h01/h01_mhlw_2024_table513_{STATINFID}_official.csv")
REPORT = Path("data/audits/H01_CAUSE_OF_DEATH_TABLE513_OFFICIAL_RAW_PROBE_20261207.json")
LIMIT = 30 * 1024 * 1024


def now():
    return datetime.now(JST).isoformat(timespec="seconds")


def save_report(obj):
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    report = {
        "recorded_at_jst": now(),
        "dataset": "人口動態統計 確定数 死亡 上巻 5-13 死因（死因簡単分類）別にみた性・年次別死亡数及び死亡率",
        "official_catalog": "https://www.e-stat.go.jp/stat-search/files?stat_infid=000040316506",
        "official_db": "https://www.e-stat.go.jp/dbview?sid=0003411657",
        "url": URL,
        "target": ["H01-2","H01-5","H01-6","H01-7"],
        "status": "FAILED_UNVERIFIED",
        "adoption": "HOLD",
        "analysis": "STOPPED",
    }
    try:
        request = urllib.request.Request(URL, headers={"User-Agent": "COVID19-Pandemic-Research-source-audit/1.0"})
        with urllib.request.urlopen(request, timeout=60) as response:
            report["http_status"] = response.status
            report["response_url"] = response.url
            report["content_type"] = response.headers.get("Content-Type", "")
            data = response.read(LIMIT + 1)
        if report["http_status"] != 200 or not data or len(data) > LIMIT:
            raise ValueError("HTTP/nonempty/size validation failed")
        if data.lstrip()[:150].lower().startswith((b"<html",b"<!doctype",b"<?xml")):
            raise ValueError("HTML/XML response was not a CSV")
        report["raw_bytes"] = len(data)
        report["raw_sha256"] = hashlib.sha256(data).hexdigest()
        report["raw_prefix_hex"] = data[:20].hex()
        candidates = []
        for enc in ("utf-8-sig","cp932","shift_jis"):
            try:
                decoded = data.decode(enc,"strict")
                candidates.append((enc,decoded))
                break
            except UnicodeError:
                continue
        if not candidates:
            raise ValueError("CSV cannot decode with utf8/cp932/shift_jis")
        encoding,decoded=candidates[0]
        report["decoded_encoding"] = encoding
        reader = csv.reader(io.StringIO(decoded,newline=""), strict=True)
        counts=Counter()
        sample=[]
        years=Counter()
        total=0
        for row in reader:
            total+=1
            counts[len(row)]+=1
            if len(sample)<22:
                sample.append(row[:24])
            for cell in row[:8]:
                if re.fullmatch(r"20(?:1[7-9]|2[0-4])",cell.strip()):
                    years[cell.strip()]+=1
        if total<5 or max(counts)<4:
            raise ValueError("Unexpected non-tabular official response")
        report.update(total_csv_rows=total, row_widths=dict(counts), first_rows=sample, year_occurrences_first8_fields=dict(years))
        # Store source bytes unchanged; do not assert year coverage or exact cause schema yet.
        RAW.parent.mkdir(parents=True, exist_ok=True)
        if RAW.exists() and hashlib.sha256(RAW.read_bytes()).hexdigest()!=report["raw_sha256"]:
            raise ValueError("Existing path has different official bytes; forbid replacement")
        RAW.write_bytes(data)
        report["raw_path"]=str(RAW)
        report["status"]="OFFICIAL_RAW_CSV_ARCHIVED_SCHEMA_UNVERIFIED"
        print(json.dumps({"status":report["status"],"rows":total,"widths":dict(counts),"years":dict(years),"preview":sample[:6]},ensure_ascii=False))
    except Exception as exc:
        report["status"]="FAILED_CLOSED"
        report["error"]=repr(exc)
        print(json.dumps({"status":report["status"],"error":report["error"]},ensure_ascii=False))
    save_report(report)
    return 0 if report["status"].startswith("OFFICIAL_RAW_") else 1


if __name__=="__main__":
    sys.exit(main())
