#!/usr/bin/env python3
"""Compare embedded text-layer cells in archived FDMA PDFs with provisional CSV.
NOT an independent visual / image verification; never modify the source CSV.
"""
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import fitz

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/fdma/weekly_pdf_2024fy"
PROVISIONAL = ROOT / "data/provisional/fdma"
OUTPUT = ROOT / "data/metadata/a01/fdma_2024fy_digital_text_cell_audit_20261130.json"
ISSUES = ROOT / "data/metadata/a01/fdma_2024fy_digital_text_cell_issues_20261130.csv"
COLUMNS = ["difficulty_current", "difficulty_previous_week", "difficulty_previous_year",
           "dispatch_current", "dispatch_previous_week", "dispatch_previous_year"]
HEAD = ["week_start", "week_end", "prefecture", "fire_department",
        *COLUMNS, "source_pdf_url", "record_status"]
CENTERS = [[138, 165, 192, 266, 293, 320],
           [528, 555, 582, 656, 683, 710]]
NUM = re.compile(r"\d[\d,]*\Z")
NORMALIZED = ROOT / "data/metadata/a01/fdma_2024fy_text_layer_name_reconciliation_20261130.csv"
NAME_SUMMARY = ROOT / "data/metadata/a01/fdma_2024fy_text_layer_name_reconciliation_20261130.json"
NAME_FIELDS = ["week_start", "row_number", "prefecture", "original_csv_name",
               "pdf_digital_text_name", "normalized_name", "method", "visual_verified",
               "source_pdf_sha256", "source_csv"]

def now():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")

def csv_weeks():
    weeks = defaultdict(list)
    for file in sorted(PROVISIONAL.glob("a01_*.csv")):
        with file.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != HEAD:
                continue
            for row in reader:
                week = row["week_start"]
                if "2024-04-08" <= week <= "2025-03-24":
                    row["_file"] = file.relative_to(ROOT).as_posix()
                    weeks[week].append(row)
    expected = [(date(2024, 4, 8) + timedelta(weeks=i)).isoformat()
                for i in range(51)]
    if sorted(weeks) != expected:
        raise ValueError("Expected 51 consecutive Monday weeks")
    if any(len(rows) != 52 for rows in weeks.values()):
        raise ValueError("Expected exactly 52 rows per week")
    return weeks

def parse_pdf_page(page):
    if abs(page.rect.width - 780) > 3:
        raise ValueError("Unexpected first-page geometry: width")
    words = page.get_text("words")
    records = []
    for side, centers in enumerate(CENTERS):
        columns = []
        for center in centers:
            matches = sorted(
                (float(y), (float(x) + float(x1)) / 2, text)
                for x, y, x1, y1, text, *_ in words
                if 72 < y < 480 and NUM.fullmatch(text)
                and abs((x + x1) / 2 - center) < 10
            )
            if len(matches) != 26:
                raise ValueError(
                    f"Side {side}, numeric center {center}, "
                    f"{len(matches)} candidates rather than 26"
                )
            columns.append(matches)
        for row_number in range(26):
            cells = [c[row_number] for c in columns]
            if max(c[0] for c in cells) - min(c[0] for c in cells) > 2.6:
                raise ValueError(f"Misaligned digital cells: {side} {row_number}")
            y = cells[0][0]
            left, right = (45, 120) if side == 0 else (432, 512)
            name_tokens = sorted(
                (x, text) for x, wy, x1, y1, text, *_ in words
                if left <= x < right and abs(wy - y) < 7 and "消防" in text
            )
            name = "".join(word for x, word in name_tokens)
            if not name:
                raise ValueError(f"Missing PDF department name: {side} {row_number}")
            records.append({
                "name": name,
                "values": [int(cell[2].replace(",", "")) for cell in cells],
            })
    if len(records) != 52:
        raise ValueError("Not 52 extracted department rows")
    return records

def main():
    weeks = csv_weeks()
    issues = []
    per_week = []
    counts = Counter()
    variants = Counter()
    name_corrections = []
    for week, reference in sorted(weeks.items()):
        pdf = RAW / f"fdma_{week}.pdf"
        if not pdf.is_file():
            counts["unparsed_weeks"] += 1
            issues.append({"week_start": week, "row_number": "",
                           "field": "pdf_file", "expected": "exists",
                           "observed": "missing", "issue_type": "missing_pdf"})
            per_week.append({"week_start": week, "status": "unparsed",
                             "reason": "missing PDF"})
            continue
        try:
            binary = pdf.read_bytes()
            if not binary.startswith(b"%PDF-"):
                raise ValueError("PDF magic header missing")
            with fitz.open(stream=binary, filetype="pdf") as document:
                page_count = len(document)
                extracted = parse_pdf_page(document[0])
            current_issues = 0
            numeric_equal = 0
            for row_number, (actual, row) in enumerate(zip(extracted, reference), 1):
                if actual["name"] != row["fire_department"]:
                    name_corrections.append({
                        "week_start": week, "row_number": row_number,
                        "prefecture": row["prefecture"],
                        "original_csv_name": row["fire_department"],
                        "pdf_digital_text_name": actual["name"],
                        "normalized_name": actual["name"],
                        "method": "PDF_DIGITAL_TEXT_ROW_ALIGNED_CANDIDATE",
                        "visual_verified": "false",
                        "source_pdf_sha256": hashlib.sha256(binary).hexdigest(),
                        "source_csv": row["_file"],
                    })
                    counts["name_mismatches"] += 1
                    variants[(row["fire_department"], actual["name"])] += 1
                    current_issues += 1
                    issues.append({
                        "week_start": week, "row_number": row_number,
                        "field": "fire_department",
                        "expected": row["fire_department"], "observed": actual["name"],
                        "issue_type": "name_mismatch",
                    })
                else:
                    counts["names_identical"] += 1
                for field, observed in zip(COLUMNS, actual["values"]):
                    expected = int(row[field])
                    counts["numeric_compared"] += 1
                    if expected == observed:
                        counts["numeric_equal"] += 1
                        numeric_equal += 1
                    else:
                        counts["numeric_mismatches"] += 1
                        current_issues += 1
                        issues.append({
                            "week_start": week, "row_number": row_number,
                            "field": field, "expected": expected,
                            "observed": observed, "issue_type": "numeric_mismatch",
                        })
            counts["parsed_weeks"] += 1
            per_week.append({
                "week_start": week, "pdf_sha256": hashlib.sha256(binary).hexdigest(),
                "status": "parsed", "pdf_pages": page_count,
                "numeric_checked": 312, "numeric_equal": numeric_equal,
                "issues": current_issues,
            })
        except Exception as exc:
            counts["unparsed_weeks"] += 1
            message = str(exc)
            issues.append({
                "week_start": week, "row_number": "", "field": "pdf_parse",
                "expected": "52 rows x six numeric cells",
                "observed": message, "issue_type": "parse_failure",
            })
            per_week.append({"week_start": week, "status": "unparsed",
                             "reason": message})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "recorded_at_jst": now(),
        "scope": ("PyMuPDF extraction of existing PDF digital text layer against "
                  "previous PDF-text CSV; not PDF image visual verification"),
        "weeks_expected": 51, "csv_rows": sum(map(len, weeks.values())),
        "counts": dict(counts),
        "name_variants": [
            {"csv": a, "original_pdf": b, "rows": number}
            for (a, b), number in sorted(
                variants.items(), key=lambda pair: -pair[1])
        ],
        "per_week": per_week,
        "issues_csv": ISSUES.relative_to(ROOT).as_posix(),
        "adoption": "NOT_APPROVED; independent visual and revision audits pending",
    }
    OUTPUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    fields = ["week_start", "row_number", "field", "expected",
              "observed", "issue_type"]
    with ISSUES.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(issues)
    # Generate a reproducible name-only reconciliation, preserving all source CSVs.
    if counts.get("parsed_weeks", 0) == 51 and counts.get("numeric_mismatches", 0) == 0:
        if len(name_corrections) != counts.get("name_mismatches", 0):
            raise ValueError("Name reconciliation row count differs from source audit")
        if len({(x["week_start"], x["row_number"]) for x in name_corrections}) != len(name_corrections):
            raise ValueError("Duplicate week and row keys")
        with NORMALIZED.open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=NAME_FIELDS)
            writer.writeheader()
            writer.writerows(name_corrections)
        variants_by_pair = Counter(
            (x["original_csv_name"], x["normalized_name"]) for x in name_corrections
        )
        NAME_SUMMARY.write_text(json.dumps({
            "recorded_at_jst": now(),
            "source_audit": OUTPUT.relative_to(ROOT).as_posix(),
            "source_issues": ISSUES.relative_to(ROOT).as_posix(),
            "scope": "PDF digital text name reconciliation; NOT independent visual verification",
            "weeks_parsed": counts["parsed_weeks"],
            "rows_total": summary["csv_rows"],
            "numeric_checked": counts["numeric_compared"],
            "numeric_mismatches": counts.get("numeric_mismatches", 0),
            "names_identical": counts["names_identical"],
            "names_reconciled_from_pdf_digital_text": len(name_corrections),
            "name_variants": [
                {"original_csv": a, "pdf_digital_text": b, "rows": n}
                for (a, b), n in sorted(variants_by_pair.items(), key=lambda item: (-item[1], item[0]))
            ],
            "name_reconciliation_csv": NORMALIZED.relative_to(ROOT).as_posix(),
            "original_provisional_csv_unchanged": True,
            "adoption": "NOT_APPROVED; independent PDF image, revision and terms audits pending"
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"counts": dict(counts), "issues": len(issues),
                      "summary": str(OUTPUT), "examples": issues[:6]},
                     ensure_ascii=False))
    if counts["parsed_weeks"] != 51:
        sys.exit(2)

if __name__ == "__main__":
    main()
