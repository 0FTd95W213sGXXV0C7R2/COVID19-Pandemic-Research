"""Verify mortality coordinates and shared e-Stat sales and poverty tables."""
import argparse
import csv
import io
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from acquisition_qa import AUDITS, ROOT, digest, write_json
from recompute_qa import evidence_bytes


def csv_records(path):
    return list(csv.DictReader(io.StringIO(evidence_bytes(path).decode("utf-8-sig"))))


def cell_map(rows, dimensions):
    result = {}
    for row in rows:
        key = tuple(row[k] for k in dimensions)
        if key in result:
            raise ValueError(f"Duplicate source key {key}")
        result[key] = row["$"]
    return result


def get_page(name, expected):
    path = AUDITS / f"R146_API_{name}.json"
    data = json.loads(path.read_text())
    rows = data["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    if not data["pageAudit"]["complete"] or len(rows) != expected:
        raise ValueError(f"Incomplete official page {name}")
    return rows, str(path.relative_to(ROOT)), data["provenance"]


def mortality():
    audit = "data/audits/H01_CAUSE_513_2017_2024_FULL_CELL_AUDIT_20261207.json"
    independent = "data/audits/H01_CAUSE_513_INDEPENDENT_3336_CELL_READBACK_20261207.json"
    receipt = "data/audits/H01_CAUSE_513_ORIGINAL_ACQUISITION_20261207.json"
    prior = json.loads(evidence_bytes(audit))
    raw = evidence_bytes(prior["original_path"])
    saved = evidence_bytes(prior["output_path"])
    if digest(raw) != prior["source_sha256"] or digest(saved) != prior["output_sha256"]:
        raise ValueError("Mortality original or ledger hash changed")
    source = list(csv.reader(io.StringIO(raw.decode("cp932"))))
    keys = set()
    counts = {"deaths": 0, "rate": 0, "deaths_marker": 0, "rate_marker": 0}
    for row in csv_records(prior["output_path"]):
        key = (row["calendar_year"], row["sex"], row["cause_code"])
        if key in keys:
            raise ValueError(f"Duplicate mortality coordinate {key}")
        keys.add(key)
        line = source[int(row["original_csv_line"]) - 1]
        for output, col, counter in (("deaths_source_literal", "original_death_column", "deaths"),
                                     ("rate_source_literal", "original_rate_column", "rate")):
            actual = line[int(row[col]) - 1].strip()
            if actual != row[output]:
                raise ValueError(f"Source mismatch {key} {counter}")
            kind = row["deaths_cell_status" if counter == "deaths" else "rate_cell_status"]
            counts[counter if kind == "PUBLISHED_NUMERIC" else counter + "_marker"] += 1
    if len(keys) != 3336 or set(y for y, _, _ in keys) != {str(y) for y in range(2017, 2025)}:
        raise ValueError("Mortality scope changed")
    return {**counts, "coordinate_rows": len(keys), "source_sha256": digest(raw),
            "recorded_at_jst": json.loads(evidence_bytes(receipt))["recorded_at_jst"],
            "evidence_files": [prior["original_path"], prior["output_path"], audit, independent, receipt]}


def sales():
    files = ["data/provisional/c04/c04_restaurant_sales_estat_20261207.csv"]
    total = 0
    summaries = []
    saved = csv_records(files[0])
    for table, expected, monthly in (("0004012600", 144, True), ("0004012604", 12, False)):
        rows, path, provenance = get_page(table, expected)
        files.append(path)
        actual = cell_map(rows, ("@time",))
        if any((r["@tab"], r["@area"], r["@cat01"], r["@unit"]) != ("001", "00000", "06020", "百万円")
               for r in rows):
            raise ValueError(f"Unexpected classification in {table}")
        prior = {}
        for r in saved:
            if r["statInfId"] == table:
                t = r["period"]
                key = (t[:4] + "00" + t[-2:] * 2 if monthly else t + "000000",)
                if key in prior or r["unit"] != "百万円" or r["areaCode"] != "00000" or r["code"] != "06020":
                    raise ValueError("Stored sales dimensions differ")
                prior[key] = r["value"]
        if actual != prior:
            raise ValueError(f"Sales comparison differs for {table}")
        total += len(actual)
        summaries.append({"id": table, "cells": expected, "provenance": provenance})
    return {"values": total, "tables": summaries, "evidence_files": files}


def poverty():
    original = "data/provisional/c05/c05_poverty_estat_0002042989_20261207.json"
    response = json.loads(evidence_bytes(original))["response"]
    fields = ("@tab", "@cat01", "@cat02", "@time")
    saved = cell_map(response["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"], fields)
    rows, path, provenance = get_page("0002042989", 126)
    current = cell_map(rows, fields)
    if current != saved:
        raise ValueError("Poverty source coordinates or literals differ")
    numeric = 0
    for value in current.values():
        try:
            numeric += Decimal(value).is_finite()
        except ArithmeticError:
            continue
    return {"values": numeric, "markers": len(current) - numeric, "provenance": provenance,
            "evidence_files": [original, path]}


def sentinel():
    report = "data/audits/E00_IDWR_YEAR_END_ACQUISITION_RECEIPT_20261207.json"
    saved_path = "data/curated/e00/idwr_covid19_weekly_2023_2024_provisional_20261207.csv"
    receipt = {str(r["year"]): r for r in json.loads(evidence_bytes(report))["records"]}
    originals, paths = {}, [report, saved_path]
    for year, r in receipt.items():
        path = f"data/raw/e00/idwr/20261207/{year}-52-teiten-tougai.csv"
        raw = evidence_bytes(path)
        if digest(raw) != r["sha256"]:
            raise ValueError(f"IDWR original hash differs for {year}")
        originals[year] = list(csv.reader(io.StringIO(raw.decode("cp932"))))
        paths.append(path)
    keys = set()
    for record in csv_records(saved_path):
        y = record["year"]
        key = (y, record["week"], record["region"])
        if key in keys:
            raise ValueError(f"Duplicate IDWR key {key}")
        keys.add(key)
        row = originals[y][int(record["source_row_1based"]) - 1]
        if row[0].strip() != record["region"]:
            raise ValueError(f"IDWR region mismatch {key}")
        for saved, coordinate in (("reported_cases", "source_count_col_1based"),
                                  ("reported_per_sentinel", "source_rate_col_1based")):
            if Decimal(row[int(record[coordinate]) - 1]) != Decimal(record[saved]):
                raise ValueError(f"IDWR original observation mismatch {key} {saved}")
    if len(keys) != 4128:
        raise ValueError("Unexpected IDWR scope")
    return {"values": len(keys) * 2, "weekly_region_keys": len(keys), "evidence_files": paths,
            "sources": [{k: record[k] for k in ("year", "url", "sha256", "recordedAtJST")}
                        for record in receipt.values()]}


def gmis():
    path = "data/metadata/mhlw/gmis_bed_candidate_cells.csv"
    manifest = "data/metadata/mhlw/gmis_all_snapshots_manifest.json"
    receipt = json.loads(evidence_bytes(manifest))
    originals, colmap = {}, {}
    for original in receipt["results"]:
        source = original["local_path"]
        payload = evidence_bytes(source)
        if digest(payload) != original["sha256"]:
            raise ValueError(f"GMIS original hash differs: {source}")
        rows = list(csv.reader(io.StringIO(payload.decode(original["encoding"]))))
        header = rows[original["header_line_1based"] - 1]
        originals[source] = rows
        colmap[source] = {key: header.index(name) for key, name in {
            "facility_code": "医療機関コード", "observation_date": "実績日", "secured": "確保病床数",
            "immediate": original["immediate_bed_column"], "inpatient": original["inpatient_column"],
        }.items()}
    totals, missing, keys = Counter(), Counter(), set()
    for record in csv_records(path):
        source = record["source_path"]
        row = originals[source][int(record["source_row"]) - 1]
        cols, indicator = colmap[source], record["indicator"]
        key = (source, record["source_row"], indicator)
        if key in keys:
            raise ValueError(f"GMIS duplicate original coordinate {key}")
        keys.add(key)
        for field in ("facility_code", "observation_date", indicator):
            expected = record["raw_value" if field == indicator else field]
            actual = row[cols[field]].strip() if len(row) > cols[field] else ""
            if expected != actual:
                raise ValueError(f"GMIS source mismatch {key} {field}")
        totals[indicator] += 1
        missing[indicator] += not record["raw_value"]
    if sum(totals.values()) != 348492 or len(originals) != 43:
        raise ValueError("Unexpected GMIS coverage")
    return {"slots": dict(totals), "missing": dict(missing), "original_count": len(originals),
            "evidence_files": [path, manifest], "acquisition_batch_jst": receipt["created_at_jst"],
            "official_urls": [r["url"] for r in receipt["official_pages"]]}


def recheck():
    results = {}
    for item, job in (("H01-2", mortality), ("C04-9", sales), ("C05-8", poverty), ("IDWR", sentinel), ("GMIS", gmis)):
        try:
            results[item] = job()
        except (OSError, ValueError, KeyError) as exc:
            results[item] = {"status": "HOLD", "error": str(exc)}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    write_json(args.report, recheck())
