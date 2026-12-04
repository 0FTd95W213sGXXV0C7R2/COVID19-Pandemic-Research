#!/usr/bin/env python3
"""Reconcile H04's 594 historically excluded arithmetic checks.

Usage:
    python scripts/h04_reconcile_594_exclusions.py H04_all_sheet_audit_20261204.zip --output h04_594_reconciliation.json

Source ZIP: GitHub Actions run 47316973975, artifact 15830982869.
This is a schema-integrity audit, not statistical analysis.
"""
import argparse
import collections
import datetime
import hashlib
import json
import zipfile
from pathlib import Path

EXPECTED_SHA256 = "c000caba91b217b1dbd59c70edff56621a098927809eada7c42e5cfe39a7eb02"


def is_number(value):
    return type(value) in (int, float)


def normalized_heading(value):
    return (str(value or "").replace("_x000D_", "").replace("\r", "")
            .replace("\n", "").replace(" ", "").replace("　", ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, default=Path("h04_594_reconciliation.json"))
    args = parser.parse_args()

    sha256 = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    if sha256 != EXPECTED_SHA256:
        raise ValueError("Unverified source ZIP SHA256: " + sha256)

    with zipfile.ZipFile(args.archive) as zf:
        data = json.loads(zf.read("all_sheets.json"))

    columns, recovered, mappings = [], [], []
    counts = collections.Counter()
    sheet_count = 0
    years_seen = set()
    year_tables = set()
    for workbook in data["workbooks"]:
        year = int(workbook["source"]["year"])
        table = workbook["source"]["table"]
        if year not in range(2017, 2025):
            raise ValueError(("unexpected-year", year))
        years_seen.add(year)
        year_tables.add((year, table))
        for sheet in workbook["sheets"]:
            sheet_count += 1
            raw = sheet["rawRows"]
            indices = [i for i, row in enumerate(raw) if row and str(row[0]).strip() == "全国計"]
            if len(indices) != 1:
                raise ValueError(("national-row-count", year, table, sheet["name"]))
            national_index = indices[0]
            nationwide = raw[national_index]
            regions = raw[national_index - 47:national_index]
            if len(regions) != 47 or regions[0][0] != "北海道" or regions[-1][0] != "沖縄県":
                raise ValueError(("prefecture-count", year, table, sheet["name"]))
            last_numeric = max(i for i, x in enumerate(nationwide) if i > 0 and is_number(x))
            for col in range(1, len(nationwide)):
                regional_values = [row[col] if col < len(row) else None for row in regions]
                value = nationwide[col]
                if is_number(value) and all(is_number(x) for x in regional_values):
                    continue
                all_empty = value is None and all(x is None for x in regional_values)
                if all_empty:
                    kind = "STRUCTURAL_TRAILING_BLANK" if col > last_numeric else "IN_TABLE_BLANK"
                else:
                    kind = "OTHER_NONNUMERIC_OR_PARTIAL"
                counts[kind] += 1
                columns.append({
                    "year": year, "table": table, "sheet": sheet["name"],
                    "excelColumnIndex1Based": col + 1,
                    "header": raw[4][col] if len(raw) > 4 and col < len(raw[4]) else None,
                    "valueNational": value, "class": kind,
                    "blankOrNonNumericRegionRows": sum(not is_number(x) for x in regional_values)
                })

            if table == "05-1T" and year in (2022, 2024):
                degree_indices = [1, 2, 4, 5, 6, 7, 8] if year == 2022 else [1, 2, 3, 4, 5, 6, 7]
                total_index = 9 if year == 2022 else 8
                headers = raw[4]
                expected_headers = ["要支援１", "要支援２", "要介護１", "要介護２",
                                    "要介護３", "要介護４", "要介護５"]
                actual_headers = [normalized_heading(headers[k]) for k in degree_indices]
                if actual_headers != expected_headers or normalized_heading(headers[total_index]) != "合計":
                    raise ValueError(("unexpected-care-degree-headers", year, sheet["name"], actual_headers))
                if year == 2022:
                    if normalized_heading(headers[3]) != "経過的要介護":
                        raise ValueError(("unexpected-temporary-care-header", sheet["name"]))
                    if any(row[3] is not None for row in regions + [nationwide]):
                        raise ValueError(("temporary-care-not-entirely-blank", sheet["name"]))
                for i, row in enumerate(regions + [nationwide]):
                    values = [row[k] for k in degree_indices]
                    total = row[total_index]
                    if not all(is_number(x) for x in values + [total]):
                        raise ValueError(("non-numeric-valid-degree", year, sheet["name"], row[0]))
                    subtotal = sum(values)
                    if subtotal != total:
                        raise ValueError(("degree-total-mismatch", year, sheet["name"], row[0], subtotal, total))
                    recovered.append({
                        "year": year, "sheet": sheet["name"], "region": row[0],
                        "rowIndex1Based": national_index - 46 + i,
                        "categoryIndices1Based": [k + 1 for k in degree_indices],
                        "totalColumnIndex1Based": total_index + 1,
                        "sum": int(subtotal), "total": int(total), "difference": 0,
                        "status": "HOLD"
                    })
                mappings.append({
                    "year": year, "sheet": sheet["name"], "degreeColumns": [k + 1 for k in degree_indices],
                    "degreeHeaders": [headers[k] for k in degree_indices], "totalColumn": total_index + 1
                })
    assertions = {
        "workbooks": len(data["workbooks"]), "sheets": sheet_count,
        "structuralTrailingBlankColumns": counts["STRUCTURAL_TRAILING_BLANK"],
        "internalBlankColumns": counts["IN_TABLE_BLANK"],
        "otherNonNumericColumns": counts["OTHER_NONNUMERIC_OR_PARTIAL"],
        "recoveredRowChecks": len(recovered)
    }
    expected = {
        "workbooks": 48, "sheets": 349, "structuralTrailingBlankColumns": 303,
        "internalBlankColumns": 3, "otherNonNumericColumns": 0,
        "recoveredRowChecks": 288
    }
    if assertions != expected:
        raise ValueError({"observed": assertions, "expected": expected})
    tables = {"02T", "04-1-1T", "04-1-2T", "04-1-3T", "05-1T", "07-1T"}
    expected_pairs = {(year, table) for year in range(2017, 2025) for table in tables}
    if years_seen != set(range(2017, 2025)) or year_tables != expected_pairs:
        raise ValueError(("incomplete-year-or-table-matrix", sorted(year_tables)))
    if len(mappings) != 6:
        raise ValueError(("wrong-number-of-home-care-sheets", len(mappings)))
    special_blanks = [x for x in columns if x["class"] == "IN_TABLE_BLANK"]
    if len(special_blanks) != 3 or any(
        x["year"] != 2022 or x["table"] != "05-1T" or
        x["excelColumnIndex1Based"] != 4 or
        normalized_heading(x["header"]) != "経過的要介護"
        for x in special_blanks
    ):
        raise ValueError(("unknown-in-table-blanks", special_blanks))

    output = {
        "recordedAtJST": datetime.datetime.now(
            datetime.timezone(datetime.timedelta(hours=9))
        ).isoformat(timespec="milliseconds"),
        "status": "HOLD", "sourceArchiveSha256": sha256, "counts": assertions,
        "nonNumericColumnChecks": columns, "recoveredDegreeRowChecks": recovered,
        "schemaMappings": mappings, "zeroImputationPerformed": False,
        "statisticalAnalysisPerformed": False,
        "limitations": [
            "2022 temporary-care category blanks must not be treated as numeric zero",
            "Structural trailing blank columns are not genuine missing cells",
            "Arithmetic consistency is not evidence of inter-year definition comparability",
            "This script checks actual year-specific care-degree headings and fails on unexpected schema changes"
        ]
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"recordedAtJST": output["recordedAtJST"], "counts": assertions,
                      "output": str(args.output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
