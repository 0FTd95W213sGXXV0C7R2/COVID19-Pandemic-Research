#!/usr/bin/env python3
"""Download and hash one seven-week FDMA PDF batch. Does not accept CSV values."""
import argparse
import csv
import hashlib
import io
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PROVISIONAL = ROOT / "data/provisional/fdma"
HEADER = [
    "week_start", "week_end", "prefecture", "fire_department",
    "difficulty_current", "difficulty_previous_week", "difficulty_previous_year",
    "dispatch_current", "dispatch_previous_week", "dispatch_previous_year",
    "source_pdf_url", "record_status",
]
URL_RE = re.compile(
    r"https://www\.fdma\.go\.jp/disaster/coronavirus-situ/items/"
    r"r[67]/coronavirus_kekka_r[67]\d{4}\.pdf\Z"
)

def jst_now():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")

def collect():
    weeks = {}
    files = sorted(PROVISIONAL.glob("a01_*.csv"))
    for path in files:
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rd = csv.DictReader(fh)
            if rd.fieldnames != HEADER:
                # The 2024-04-01 old-form CSV has another schema.
                continue
            for row in rd:
                week = row["week_start"]
                if not ("2024-04-08" <= week <= "2025-03-24"):
                    continue
                if not URL_RE.fullmatch(row["source_pdf_url"]):
                    raise ValueError(f"unapproved or malformed source URL: {week}")
                entry = weeks.setdefault(week, {"urls": set(), "rows": 0, "departments": set()})
                entry["urls"].add(row["source_pdf_url"])
                entry["rows"] += 1
                department = (row["prefecture"], row["fire_department"])
                if department in entry["departments"]:
                    raise ValueError(f"duplicate department label in {week}: {department}")
                entry["departments"].add(department)
    if len(weeks) != 51:
        raise ValueError(f"expected 51 distinct weeks; found {len(weeks)}")
    starts = sorted(weeks)
    if starts != [
        (date(2024, 4, 8) + timedelta(days=7 * i)).isoformat() for i in range(51)
    ]:
        raise ValueError("unexpected week dates or missing consecutive week")
    for week, entry in weeks.items():
        if entry["rows"] != 52 or len(entry["urls"]) != 1:
            raise ValueError(f"{week}: expected exactly 52 rows, one official URL")
    return weeks

def download_one(week, url, output):
    target = output / f"fdma_{week}.pdf"
    last_error = None
    for trial in range(3):
        try:
            request = Request(
                url, headers={"User-Agent": "COVID19-Pandemic-Research-A01-source-audit/1.0"}
            )
            with urlopen(request, timeout=30) as res:
                final_url = res.geturl()
                if urlparse(final_url).netloc != "www.fdma.go.jp":
                    raise ValueError(f"unexpected redirect host: {final_url}")
                data = res.read(8_000_001)
                if len(data) > 8_000_000:
                    raise ValueError("PDF exceeds 8 MB audit cap")
                if len(data) < 1000 or not data.startswith(b"%PDF-"):
                    raise ValueError("response is not a plausible PDF binary")
                content_type = res.headers.get("Content-Type", "")
                etag = res.headers.get("ETag", "")
                last_modified = res.headers.get("Last-Modified", "")
                http_status = res.status
            pdf = PdfReader(io.BytesIO(data), strict=True)
            if len(pdf.pages) < 1:
                raise ValueError("empty PDF")
            first_page = pdf.pages[0].extract_text() or ""
            stripped = re.sub(r"\s+", "", first_page)
            year = int(week[:4]) - 2018
            mon = int(week[5:7])
            day = int(week[8:10])
            expected = f"R{year}.{mon}/{day}"
            if expected not in stripped:
                raise ValueError(f"PDF start-week header not independently confirmed: {expected}")
            target.write_bytes(data)
            return {
                "week_start": week,
                "week_end": (date.fromisoformat(week) + timedelta(days=6)).isoformat(),
                "source_url": url,
                "resolved_url": final_url,
                "downloaded_at_jst": jst_now(),
                "http_status": http_status,
                "content_type": content_type,
                "etag": etag,
                "last_modified": last_modified,
                "local_file": target.name,
                "size_bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "pdf_page_count": len(pdf.pages),
                "pdf_start_header": expected,
                "binary_and_header_status": "verified",
                "individual_csv_cell_audit": "not_performed",
                "adoption": "provisional",
            }
        except Exception as exc:
            last_error = str(exc)
            if trial < 2:
                time.sleep(2 ** trial)
    return {
        "week_start": week, "source_url": url,
        "binary_and_header_status": "failed", "error": last_error,
        "individual_csv_cell_audit": "not_performed",
        "adoption": "blocked",
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2024-04-08")
    ap.add_argument("--count", type=int, default=7)
    ap.add_argument("--out", default="artifacts/a01_fdma_pdf_raw")
    args = ap.parse_args()
    if not 1 <= args.count <= 7:
        raise SystemExit("count must be between 1 and 7")
    weeks = collect()
    all_dates = sorted(weeks)
    if args.start not in weeks:
        raise SystemExit(f"start not found: {args.start}")
    offset = all_dates.index(args.start)
    batch = all_dates[offset:offset + args.count]
    if len(batch) != args.count:
        raise SystemExit("requested batch extends past the available range")
    folder = Path(args.out).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    results = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(download_one, w, next(iter(weeks[w]["urls"])), folder): w
                   for w in batch}
        for future in as_completed(futures):
            results.append(future.result())
    results.sort(key=lambda x: x["week_start"])
    passed = sum(z["binary_and_header_status"] == "verified" for z in results)
    manifest = {
        "schema": "a01_fdma_pdf_binary_manifest_v1",
        "recorded_at_jst": jst_now(),
        "selection": {"start": args.start, "requested_count": args.count},
        "pass_count": passed,
        "failure_count": len(results) - passed,
        "scope": "original binary SHA256 + PDF header; not independent CSV-cell inspection",
        "records": results,
    }
    (folder / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "pass_count": passed, "failure_count": len(results) - passed,
        "manifest": str(folder / "manifest.json"),
        "week_statuses": [{k: v for k, v in z.items()
                           if k in ("week_start", "binary_and_header_status", "error")}
                          for z in results],
    }, ensure_ascii=False))
    if passed != args.count:
        raise SystemExit("one or more PDF binaries failed validation; no formal adoption")

if __name__ == "__main__":
    main()
