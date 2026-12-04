#!/usr/bin/env python3
"""Reproduce H04 FY2017–FY2024 temporary-care-column distinctions.

Read ONLY the pinned original 48-workbook/349-sheet GitHub Actions audit ZIP.
The source value 0, source blank/null and structurally absent column are NEVER
interchanged. This is a source-integrity audit, not longitudinal analysis.

Usage:
    python scripts/h04_transitional_care_column_audit.py h04-source.zip \
        --output h04-transitional-care-evidence.json
"""
import argparse
import collections
import datetime
import hashlib
import json
import zipfile
from pathlib import Path

EXPECTED_ZIP_SHA256 = "c000caba91b217b1dbd59c70edff56621a098927809eada7c42e5cfe39a7eb02"
EXPECTED_YEARS = set(range(2017, 2025))
SHEET_NAMES = {"05-1T①", "05-1T②", "05-1T③"}
DEGREE_HEADERS = ["要支援１", "要支援２", "要介護１", "要介護２", "要介護３", "要介護４", "要介護５"]


def normalize(value):
    return (str(value or "").replace("_x000D_", "")
            .replace("\r", "").replace("\n", "").replace(" ", "").replace("　", ""))


def numeric(value):
    return type(value) in (int, float)


def audit(archive):
    sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    if sha != EXPECTED_ZIP_SHA256:
        raise ValueError("Unrecognized source ZIP hash: " + sha)
    with zipfile.ZipFile(archive) as z:
        data = json.loads(z.read("all_sheets.json"))

    counts = collections.defaultdict(collections.Counter)
    evidence = []
    found_sheets = set()
    totals_checked = 0
    original_workbooks = data["workbooks"]
    if len(original_workbooks) != 48 or sum(len(w["sheets"]) for w in original_workbooks) != 349:
        raise ValueError("Original workbook/sheet matrix changed")

    for wb in original_workbooks:
        if wb["source"]["table"] != "05-1T":
            continue
        year = int(wb["source"]["year"])
        if year not in EXPECTED_YEARS:
            raise ValueError(("unexpected year", year))
        for sheet in wb["sheets"]:
            name = sheet["name"]
            if name not in SHEET_NAMES:
                raise ValueError(("unexpected sheet", year, name))
            if (year, name) in found_sheets:
                raise ValueError(("duplicate sheet", year, name))
            found_sheets.add((year, name))
            raw = sheet["rawRows"]
            header = raw[4]
            nationwide_idxs = [i for i, row in enumerate(raw) if row and row[0] == "全国計"]
            if len(nationwide_idxs) != 1:
                raise ValueError(("national row not unique", year, name))
            k = nationwide_idxs[0]
            region_rows = raw[k - 47:k + 1]
            if len(region_rows) != 48 or region_rows[0][0] != "北海道" or region_rows[-2][0] != "沖縄県":
                raise ValueError(("invalid region sequence", year, name))

            temp_cols = [i for i, x in enumerate(header) if "経過的要介護" in normalize(x)]
            if year == 2024:
                if temp_cols:
                    raise ValueError(("unexpected temporary-care column in 2024", name))
                degree_cols, total_col = [1, 2, 3, 4, 5, 6, 7], 8
                expected_state = "ABSENT_COLUMN"
            else:
                if temp_cols != [3]:
                    raise ValueError(("missing/moved temporary-care column", year, name, temp_cols))
                degree_cols, total_col = [1, 2, 4, 5, 6, 7, 8], 9
                expected_state = "SOURCE_NULL" if year == 2022 else "SOURCE_NUMERIC_ZERO"

            header_list = [normalize(header[i]) for i in degree_cols]
            if header_list != DEGREE_HEADERS or normalize(header[total_col]) != "合計":
                raise ValueError(("care degree headers changed", year, name, header_list))

            observed = collections.Counter()
            for row in region_rows:
                region = row[0]
                if year == 2024:
                    state, original_value = "ABSENT_COLUMN", None
                elif row[3] is None:
                    state, original_value = "SOURCE_NULL", None
                elif numeric(row[3]) and row[3] == 0:
                    state, original_value = "SOURCE_NUMERIC_ZERO", 0
                else:
                    state, original_value = "OTHER_SOURCE_VALUE", row[3]
                if state != expected_state:
                    raise ValueError(("unexpected source state", year, name, region, state))
                observed[state] += 1
                values = [row[i] for i in degree_cols]
                total = row[total_col]
                if not all(numeric(x) for x in values + [total]):
                    raise ValueError(("missing addends", year, name, region))
                degree_sum = sum(values)
                if degree_sum != total:
                    raise ValueError(("degree sum mismatch", year, name, region, degree_sum, total))
                totals_checked += 1
                evidence.append({
                    "year": year, "sheet": name, "region": region,
                    "temporaryCareColumn": "D" if temp_cols else None,
                    "originalValue": original_value,
                    "sourceState": state, "sumOfSevenNumericCareDegrees": degree_sum,
                    "reportedTotal": total, "residual": 0, "status": "HOLD"
                })
            if observed != {expected_state: 48}:
                raise ValueError(("invalid state counts", year, name, observed))
            counts[year].update(observed)

    expected_matrix = {(y, name) for y in EXPECTED_YEARS for name in SHEET_NAMES}
    if found_sheets != expected_matrix or totals_checked != 1152 or len(evidence) != 1152:
        raise ValueError(("incomplete matrix", len(found_sheets), totals_checked))

    expected_by_year = {
        y: ({"SOURCE_NULL": 144} if y == 2022 else
            {"ABSENT_COLUMN": 144} if y == 2024 else
            {"SOURCE_NUMERIC_ZERO": 144})
        for y in sorted(EXPECTED_YEARS)
    }
    summary = {str(y): dict(counts[y]) for y in sorted(counts)}
    if summary != {str(y): expected_by_year[y] for y in expected_by_year}:
        raise ValueError(("unexpected counts", summary))

    return {
        "recordedAtJST": datetime.datetime.now(
            datetime.timezone(datetime.timedelta(hours=9))
        ).isoformat(timespec="milliseconds"),
        "sourceArtifactId": 15830982869, "sourceZipSha256": sha,
        "status": "HOLD", "years": sorted(EXPECTED_YEARS),
        "sourceStateCountsByYear": summary,
        "totalValidatedCareDegreeSums": totals_checked,
        "totalCareDegreeSumMismatches": 0,
        "allOriginalCellsPreserved": True,
        "zeroImputationPerformed": False,
        "statisticalAnalysisPerformed": False,
        "warnings": [
            "Original numeric zero means a reported zero, not equivalent to a missing value",
            "2022 source null is not automatically a measured zero or not applicable",
            "2024 absence of a column is a schema condition, not a zero observation",
            "Post-2022 reporting forms show a struck-out temporary-care field, but the contemporaneous FY2022 instructions are not yet verified",
            "A historic government-affiliated report mentions retrospective corrections that can populate this classification",
            "Reported annual cumulative recipients must not be assumed to be annual unique persons"
        ],
        "rows": evidence
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--output", type=Path, default=Path("h04-transitional-care-evidence.json"))
    args = p.parse_args()
    result = audit(args.archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    print(json.dumps({
        "recordedAtJST": result["recordedAtJST"],
        "sourceStateCountsByYear": result["sourceStateCountsByYear"],
        "totalValidatedCareDegreeSums": result["totalValidatedCareDegreeSums"]
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
