#!/usr/bin/env python3
"""R475: independent extraction of Japanese-population table-10 cells from five
already archived official e-Stat workbooks. Never interpolate or change QA.
"""
from __future__ import annotations
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from r457_a05_2_21432_official_xlsx_panel import (
    AGE, YEARS, RAW, ROOT, digest, int_or_marker, normalize_region,
    normalize_sex, population_ok, read_year, string
)

BASE = ROOT / "data/processed/R457_A05_2_47PREF_2017_2024_T10_ORIGINAL_21432.csv"
RECEIPT = ROOT / "data/audits/R457_A05_2_21432_DIRECT_XLSX_SOURCE_BRIDGE.json"
OUT = ROOT / "data/provisional/R475_A05_2_JAPANESE_47PREF_2017_2024_T10_21432.csv"
AUDIT = ROOT / "data/audits/R475_A05_2_JAPANESE_21432_DIRECT_XLSX_SOURCE_QA.json"
COLUMNS = ("year", "prefecture_code", "prefecture", "sex_code", "age_code",
           "raw_published_value", "unit", "population", "reference_date",
           "source_xlsx", "source_sheet", "source_cell", "source_sha256")

def jst():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")

def japanese_ok(value):
    val = string(value).replace(" ", "").replace("　", "")
    return val in ("002", "2", "日本人人口") or "日本人人口" in val

def run():
    receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
    assert digest(BASE) == receipt["source_first_panel_sha256"], "R457 total-population panel was modified"
    original = {}
    with BASE.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (int(row["year"]), row["prefecture_code"], row["sex_code"], row["age_code"])
            assert key not in original, ("duplicate R457 key", key)
            original[key] = row
    assert len(original) == 21432

    file_receipts = {p["source"]:p for p in receipt["official_archived_workbooks"]}
    expected_by_year = Counter()
    totals = {}
    japanese = {}
    actual_source_receipts = []
    categories = Counter()
    for pin in dict.fromkeys(YEARS.values()):
        path = RAW / f"{pin}_fileKind0.xlsx"
        relative = str(path.relative_to(ROOT))
        assert relative in file_receipts
        expected_sha = file_receipts[relative]["sha256"]
        actual_sha = digest(path)
        assert actual_sha == expected_sha, ("original SHA changed", relative)
        old = pin == YEARS[2017]
        offset = 0 if old else 7
        years = set(file_receipts[relative]["years"])
        wb = load_workbook(path, read_only=True, data_only=True)
        counts = Counter()
        for sheet in wb.worksheets:
            for row_num, cells in enumerate(sheet.iter_rows(values_only=True), start=1):
                if len(cells) < offset + 27:
                    continue
                timecode, date_label, pop, region_code, region_label, sex, group, unit = cells[offset:offset+8]
                area = normalize_region(region_code)
                if area is None:
                    continue
                sex_code = normalize_sex(sex)
                if sex_code is None:
                    continue
                if string(unit) not in ("千人", "千人単位"):
                    continue
                year = (read_year(timecode) or read_year(date_label)) if old else next(iter(years))
                if year not in years:
                    continue
                if population_ok(pop):
                    category = "TOTAL"
                elif japanese_ok(pop):
                    category = "JAPANESE"
                else:
                    raise ValueError(f"Unexpected nationality/population axis at {relative}:{sheet.title}:{row_num}: {pop!r}")
                categories[(year, category)] += 1
                counts[(year, category)] += 1
                for index, age_code in enumerate(AGE):
                    raw = int_or_marker(cells[offset+8+index])
                    if not re.fullmatch(r"-?\d+", raw):
                        raise ValueError(f"Non-numeric official cell {relative}:{sheet.title}:{row_num}, {age_code}={raw!r}")
                    key = (year, area, sex_code, age_code)
                    cell = f"{get_column_letter(offset+9+index)}{row_num}"
                    if category == "TOTAL":
                        assert key not in totals, ("duplicate total row", key)
                        totals[key] = (raw, relative, cell)
                    else:
                        assert key not in japanese, ("duplicate Japanese row", key)
                        japanese[key] = {
                            "year": str(year), "prefecture_code": area,
                            "prefecture": string(region_label),
                            "sex_code": sex_code, "age_code": age_code,
                            "raw_published_value": raw, "unit": "千人",
                            "population": "日本人人口", "reference_date": f"{year}-10-01",
                            "source_xlsx": relative, "source_sheet": sheet.title,
                            "source_cell": cell, "source_sha256": actual_sha
                        }
        wb.close()
        for year in years:
            assert counts[(year, "TOTAL")] == 141, (relative, year, "total", counts)
            assert counts[(year, "JAPANESE")] == 141, (relative, year, "Japanese", counts)
            expected_by_year[year] += 47 * 3 * 19
        actual_source_receipts.append({
            "path": relative, "sha256": actual_sha, "years": sorted(years),
            "total_rows": sum(v for (y, c), v in counts.items() if c == "TOTAL"),
            "japanese_rows": sum(v for (y, c), v in counts.items() if c == "JAPANESE")
        })
    assert set(totals) == set(original), ("total coordinate discrepancy", len(totals), len(original))
    assert set(japanese) == set(original), ("Japanese coordinate discrepancy", len(japanese), len(original))
    direct_total_matches = 0
    negative_population_deltas = []
    for key, row in original.items():
        pub, path, cell = totals[key]
        assert pub == row["raw_published_value"], ("total published original mismatch", key, pub, row["raw_published_value"])
        assert path == row["source_xlsx"] and cell == row["source_cell"], ("R457 provenance mismatch", key)
        direct_total_matches += 1
        jp = int(japanese[key]["raw_published_value"])
        total = int(pub)
        if jp > total:
            negative_population_deltas.append({"key": list(key), "total": total, "Japanese": jp})
    if negative_population_deltas:
        raise ValueError(f"Japanese population larger than total in original published thousand persons: {negative_population_deltas[:20]}")
    assert len(japanese) == 21432
    assert all(expected_by_year[y] == 2679 for y in range(2017, 2025))
    assert all(categories[(y, "TOTAL")] == 141 and categories[(y, "JAPANESE")] == 141 for y in range(2017, 2025))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(COLUMNS), lineterminator="\n")
        writer.writeheader()
        writer.writerows(japanese[k] for k in sorted(japanese))
    with OUT.open("r", encoding="utf-8", newline="") as f:
        reread = list(csv.DictReader(f))
    assert len(reread) == len(japanese)
    assert all(dict(row) == japanese[key] for row, key in zip(reread, sorted(japanese)))
    audit = {
        "audit_id":"R475", "item_id":"A05-2", "recorded_at_jst":jst(),
        "decision":"JAPANESE_PREFECTURAL_SOURCE_CELLS_EXTRACTED; RESEARCH_ITEM_HOLD",
        "method":"independent original XLSX read-only worksheet scan; R457 total panel source-coordinate and raw value cross-check",
        "source_receipts":actual_source_receipts,
        "original_total_panel":str(BASE.relative_to(ROOT)),
        "original_total_panel_sha256":digest(BASE),
        "new_japanese_panel":str(OUT.relative_to(ROOT)),
        "new_japanese_panel_sha256":digest(OUT),
        "new_japanese_cells":len(japanese), "direct_total_original_matches":direct_total_matches,
        "years":list(range(2017, 2025)), "areas":47, "sex_groups":3,
        "age_categories":19, "per_year_cells":dict(sorted(expected_by_year.items())),
        "all_original_publication_values_are_rounded_thousand_persons":True,
        "limitations":[
            "Japanese population is distinct from all-nationality total population; no substitution.",
            "Only 47 prefectures. National original not included in these five source scans.",
            "Does not validate directly published broad age Table11 Japanese source or census vintage transitions.",
            "Publication-year basis, revised historical editions and eligibility of research denominators remain HOLD.",
            "No interpolation, no foreign-nationality counts derived from differences, no policy or causal analysis."
        ], "formal_qa":"HOLD", "formal_adoption":"NOT_ADOPTED", "analysis":"NOT_RUN"
    }
    AUDIT.parent.mkdir(parents=True, exist_ok=True)
    AUDIT.write_text(json.dumps(audit, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"audit":"R475","Japanese_source_cells":len(japanese),"original_total_cell_matches":direct_total_matches,"JST":audit["recorded_at_jst"]},ensure_ascii=False))

if __name__ == "__main__":
    run()
