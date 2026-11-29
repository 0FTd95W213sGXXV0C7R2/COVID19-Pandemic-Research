"""Normalize registered household survey originals; no statistical analysis."""
import argparse, csv, hashlib, json
from pathlib import Path
from datetime import datetime, timezone, timedelta

SOURCES = {
    "monthly_amount.csv": ("c4d51ad3b573cf2978779a8830c5acc135fae51ae6a6c5cb0ba8d0bc167624c9", 185, 321, 6, 2000),
    "items_2015_2019.csv": ("d1fbd2323bde5cadf1eafa05f67fbc0de821ca7d245737d340d54aa012e2dcd6", 703, 60, 8, 2015),
    "items_2020_2024.csv": ("e30788a139eef01640061ddceda5e413154ea6f70d5e68451e2fef72a73de1a5", 690, 60, 8, 2020),
}
XLS = {
    "adjusted_amount.xls": "8d4bcc3e07f72482f1a22ec64e9a2b0bb9ae74c2561de74dcf020a74f4f3b034",
    "adjusted_growth.xls": "52c860a42f7eff50f288de70a7ac636d3dc25205bd25ef0a9f60eb15e42a7865",
}
def verify(p, expected):
    if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Hash mismatch: {p}")
def main():
    import re
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    report = {"recorded_jst": datetime.now(timezone(timedelta(hours=9))).isoformat(), "csv": {}, "xls": {}}
    for name, (sha, count, months, offset, start) in SOURCES.items():
        src = a.source / name
        verify(src, sha)
        with src.open(encoding="cp932", newline="") as f:
            rows = list(csv.reader(f))
        data = rows[4:]
        if len(data) != count or len({r[0] for r in data}) != count:
            raise ValueError(name)
        for r in data:
            if len(r) != offset + months or any(not re.fullmatch(r"-?\d+(\.\d+)?", x) for x in r[offset:]):
                raise ValueError(f"Invalid row {name}: {r[0]}")
        with (a.output / (src.stem + "_normalized.csv")).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["month"] + ["source_row_" + r[0] for r in data])
            for i in range(months):
                w.writerow([f"{start+i//12}-{i%12+1:02d}"] + [r[offset+i] for r in data])
        with (a.output / (src.stem + "_dictionary.csv")).open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([rows[3][:offset]] + [r[:offset] for r in data])
        report["csv"][name] = {"series": count, "months": months, "cells": count*months, "sha256": sha}
    for name, sha in XLS.items():
        verify(a.source / name, sha)
    try:
        import xlrd
    except ImportError:
        report["xls"]["status"] = "blocked: install xlrd==2.0.2"
    else:
        for name in XLS:
            book = xlrd.open_workbook(str(a.source / name))
            sheets = []
            for i, sheet in enumerate(book.sheets()):
                dest = a.output / f"{Path(name).stem}_sheet_{i:02d}.csv"
                with dest.open("w", encoding="utf-8", newline="") as f:
                    csv.writer(f).writerows(sheet.row_values(j) for j in range(sheet.nrows))
                sheets.append({"name": sheet.name, "rows": sheet.nrows, "columns": sheet.ncols, "file": dest.name})
            report["xls"][name] = sheets
    report["status"] = "provisional; dates, units, semantic continuity and Excel cell types require review"
    (a.output / "normalization_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
if __name__ == "__main__":
    main()
