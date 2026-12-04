#!/usr/bin/env python3
"""Acquire and preserve official FY2023 regional-health statistics errata.

Public files only. Every source and byte digest is recorded. Extraction records all
workbook sheets and candidate corrections; it never silently resolves a HOLD gate.
"""
import csv
import gzip
import hashlib
import io
import json
import os
import sys
import traceback
from datetime import datetime, timezone, timedelta
from pathlib import Path
import requests

ROOT = Path("h02_errata_acquisition")
ROOT.mkdir(exist_ok=True)
JST = timezone(timedelta(hours=9))
ERRATA_ID = "000040413257"
TABLE18_ID = "000040261708"
URLS = [
    f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ERRATA_ID}&fileKind=0",
    f"https://www.e-stat.go.jp/stat-search/file-download?fileKind=0&statInfId={ERRATA_ID}",
]
TABLE_URL = f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={TABLE18_ID}&fileKind=1"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; H02-source-integrity-audit/1.0)",
    "Accept": "application/vnd.ms-excel,application/octet-stream,*/*",
    "Referer": "https://www.e-stat.go.jp/stat-search/files?stat_infid=000040413257",
}
log = {
    "recordedAtJST": datetime.now(JST).isoformat(),
    "source": "e-Stat official public download",
    "errataId": ERRATA_ID,
    "table18Id": TABLE18_ID,
    "status": "NOT_VERIFIED",
    "qualityState": "HOLD",
    "attempts": [],
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def is_excel(data):
    return data[:8] == bytes.fromhex("d0cf11e0a1b11ae1") or data[:4] == b"PK\x03\x04"

def fetch_binary(url, require_excel=False):
    session = requests.Session()
    response = session.get(url, headers=HEADERS, timeout=(12, 40), allow_redirects=True)
    data = response.content
    item = {
        "requestUrl": url, "finalUrl": response.url, "httpStatus": response.status_code,
        "contentType": response.headers.get("content-type"),
        "contentDisposition": response.headers.get("content-disposition"),
        "bytes": len(data), "sha256": digest(data),
        "signatureHex": data[:16].hex(),
    }
    log["attempts"].append(item)
    if response.status_code != 200:
        raise ValueError(f"HTTP status {response.status_code}")
    if len(data) < 100 or len(data) > 30000000:
        raise ValueError("Unexpected file size")
    if require_excel and not is_excel(data):
        raise ValueError("Not an XLS/XLSX binary (HTML or unexpected content?)")
    return data, item

def compact_value(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if value is None:
        return ""
    if isinstance(value, (int, float, bool, str)):
        return value
    return str(value)

def read_all_sheets(data):
    sheets = []
    if data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        import xlrd
        book = xlrd.open_workbook(file_contents=data, on_demand=True)
        for sheet in book.sheets():
            rows = [[compact_value(sheet.cell_value(r, c)) for c in range(sheet.ncols)]
                    for r in range(sheet.nrows)]
            sheets.append({"name": sheet.name, "nrows": sheet.nrows,
                           "ncols": sheet.ncols, "rows": rows})
    else:
        from openpyxl import load_workbook
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        for sheet in book.worksheets:
            rows = [[compact_value(v) for v in r] for r in sheet.iter_rows(values_only=True)]
            sheets.append({"name": sheet.title, "nrows": len(rows),
                           "ncols": max((len(r) for r in rows), default=0), "rows": rows})
        book.close()
    return sheets

def collect_targets(sheets):
    tokens = ("発達障害", "精神保健", "第18表", "第４６表", "第46表",
              "第47表", "第４７表", "53,072", "49,234", "5,312", "1,474")
    exact_numbers = {53072, 49234, 5312, 1474}
    selected = []
    for sh in sheets:
        for n, row in enumerate(sh["rows"], 1):
            matches = [i + 1 for i, val in enumerate(row)
                       if any(t in str(val) for t in tokens) or val in exact_numbers
                       if isinstance(val, (str, int, float))]
            if matches:
                selected.append({
                    "sheet": sh["name"], "row1": n, "matchedColumn1": matches,
                    "values": row[:100],
                })
    return selected

def main():
    last_error = None
    errata = None
    for url in URLS:
        try:
            errata, meta = fetch_binary(url, require_excel=True)
            log["errata"] = meta
            break
        except Exception as exc:
            last_error = str(exc)
            if log["attempts"]:
                log["attempts"][-1]["failureReason"] = str(exc)
            else:
                log["attempts"].append({"requestUrl": url, "failureReason": str(exc)})
    if errata is None:
        raise RuntimeError("Could not retrieve official Excel original: " + str(last_error))
    name = "official_2023_errata.xls" if errata.startswith(bytes.fromhex("d0cf11e0a1b11ae1")) else "official_2023_errata.xlsx"
    (ROOT / name).write_bytes(errata)
    sheets = read_all_sheets(errata)
    if not sheets:
        raise RuntimeError("Workbook did not expose any sheets")
    with gzip.open(ROOT / "workbook_all_sheets.json.gz", "wt", encoding="utf-8") as handle:
        json.dump({"source_sha256": digest(errata), "sheets": sheets}, handle, ensure_ascii=False)
    log["workbook"] = {
        "sheets": [{"name": sh["name"], "rows": sh["nrows"], "columns": sh["ncols"]}
                   for sh in sheets],
        "matches": collect_targets(sheets),
        "allSheetRowsArchived": True,
    }
    # Corrected table is a separate publication. Validate against existing known
    # CSV reference cells only if it is itself available, not via assumptions.
    try:
        csv_data, csv_meta = fetch_binary(TABLE_URL)
        text = csv_data.decode("cp932")
        matrix = list(csv.reader(io.StringIO(text)))
        national = matrix[7][6].strip()
        kyoto = matrix[33][6].strip()
        log["correctedTable18"] = {
            **csv_meta, "nationalR8C7": national, "kyotoR34C7": kyoto,
            "publishedExpectedValuesMatch": national == "49234" and kyoto == "1474",
        }
        (ROOT / "official_2023_table18_corrected.csv").write_bytes(csv_data)
    except Exception as exc:
        log["correctedTable18"] = {"error": str(exc), "status": "NOT_VERIFIED"}
    # Additional official 2023 municipal tables updated on 2026-02-17.
    # IDs originate in the e-Stat listing of 2023 regional-health
    # municipality tables 46 and 47 (CSV resources).
    municipal_specs = [
        ("shi0460", "000040261866", {"全国": 41776, "京都府": 1414}),
        ("shi0470", "000040261867", {"全国": 41776, "京都府": 1414, "八幡市": 935}),
    ]
    log["municipalTableChecks"] = []
    for table_code, stat_id, expected in municipal_specs:
        url = f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={stat_id}&fileKind=1"
        item = {"tableCode": table_code, "statInfId": stat_id, "url": url, "expected": expected}
        try:
            raw, meta = fetch_binary(url)
            table = list(csv.reader(io.StringIO(raw.decode("cp932"))))
            item["provenance"] = meta
            item["rowCount"] = len(table)
            found = {}
            for region, value in expected.items():
                candidates = []
                for row_no, row in enumerate(table, 1):
                    if region not in [str(v).replace("\u3000", " ").strip() for v in row]:
                        continue
                    cols = [col_no for col_no, cell in enumerate(row, 1)
                            if cell.replace(",", "").strip() == str(value)]
                    if cols:
                        candidates.append({"row1": row_no, "columns1": cols, "rowPreview": row[:12]})
                found[region] = candidates
            item["found"] = found
            item["expectedValuesSeenInMatchingRegionRows"] = all(len(found[k]) > 0 for k in expected)
            (ROOT / f"official_2023_{table_code}.csv").write_bytes(raw)
        except Exception as exc:
            item["error"] = str(exc)
            item["expectedValuesSeenInMatchingRegionRows"] = False
        log["municipalTableChecks"].append(item)

    log["status"] = "ERRATA_BINARY_AND_ALL_SHEETS_ARCHIVED"
    log["qualityState"] = "HOLD"
    return 0

if __name__ == "__main__":
    code = 1
    try:
        code = main()
    except Exception as exc:
        log["status"] = "FETCH_OR_PARSE_FAILED"
        log["error"] = str(exc)
        log["traceback"] = traceback.format_exc(limit=3)
    finally:
        (ROOT / "provenance.json").write_text(
            json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps({
            "status": log["status"], "recordedAtJST": log["recordedAtJST"],
            "attempts": log["attempts"], "sheets": log.get("workbook", {}).get("sheets"),
            "correctedTable18": log.get("correctedTable18"),
            "error": log.get("error"),
        }, ensure_ascii=False, indent=2))
    sys.exit(code)
