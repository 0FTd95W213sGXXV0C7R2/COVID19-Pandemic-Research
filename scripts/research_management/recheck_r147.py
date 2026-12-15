"""Coordinate checks for R147 cached spreadsheets, policy records and API responses."""
import argparse
import csv
import io
import json
from decimal import Decimal
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from openpyxl import load_workbook
import xlrd

from acquisition_qa import AUDITS, ROOT, digest, write_json
from recompute_qa import evidence_bytes


def records(path):
    return list(csv.DictReader(io.StringIO(evidence_bytes(path).decode("utf-8-sig"))))


def jsonfile(path):
    return json.loads(evidence_bytes(path))


def api(name):
    return jsonfile(f"data/audits/R147_API_{name}.json")


def api_rows(d):
    value = d["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    return value if isinstance(value, list) else [value]


def keys(rows):
    result = {}
    for row in rows:
        coords = tuple(sorted((k, v) for k, v in row.items() if k.startswith("@")))
        if coords in result:
            raise ValueError(f"Duplicate coordinate {coords}")
        result[coords] = row["$"]
    return result


def compare(expected, observed):
    a, b = keys(expected), keys(observed)
    common = a.keys() & b.keys()
    return {"compared": len(common), "matched": sum(a[k] == b[k] for k in common),
            "expected_only": len(a.keys() - b.keys()), "observed_only": len(b.keys() - a.keys())}


def api_check(name, prior):
    fresh = api(name)
    old = jsonfile(prior)
    pages = old if isinstance(old, list) else old.get("responses", [old])
    matches = compare([r for p in pages for r in api_rows(p)], api_rows(fresh))
    return {**matches, "page_audit": fresh["pageAudit"], "provenance": fresh["provenance"],
            "evidence_files": [prior, f"data/audits/R147_API_{name}.json"]}


def mortality():
    prior = "data/audits/H01_8_OFFICIAL_MORTALITY_API_20261207.json"
    checked = api_check("mortality_selected", prior)
    fresh = api("mortality_selected")
    table = fresh["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]
    rows = api_rows(fresh)
    age_codes = {c["@code"] for entry in table["CLASS_INF"]["CLASS_OBJ"] if entry["@id"] == "cat01"
                 for c in entry["CLASS"] if c["@name"] != "不詳"}
    expected = {(f"{year}000000", sex, age) for year in range(2017, 2025)
                for sex in ("00110", "00120") for age in age_codes}
    actual = {(r["@time"], r["@cat02"], r["@cat01"]) for r in rows
              if (r["@tab"], r["@cat03"], r["@unit"]) == ("10110", "Hi00", "人口10万対")}
    if len(age_codes) != 22 or actual != expected or len(rows) != len(expected):
        raise ValueError("Published mortality coordinate coverage differs")
    if not all(Decimal(r["$"]).is_finite() and Decimal(r["$"]) >= 0 for r in rows):
        raise ValueError("Missing or negative rate in published series")
    checked.update(published_age_categories=len(age_codes),
                   table_updated=table["TABLE_INF"]["UPDATED_DATE"],
                   scope="全国、2017–2024暦年、男女別、全死因、公表年齢区分21と総数、人口10万対")
    return checked


def age_population():
    path = "data/metadata/a05/age_population_candidate.csv"
    d = api("age_population")
    prior = [json.loads(r["raw_cell"]) for r in records(path) if r["source_id"] == "0004021109"]
    return {**compare(prior, api_rows(d)), "page_audit": d["pageAudit"], "provenance": d["provenance"],
            "selected": "三重県・2017–2020年・総人口・年齢×性別・千人",
            "evidence_files": [path, "data/audits/R147_API_age_population.json"]}


def activity():
    prior = "data/audits/H03_7_STEPS_API_20261208.json"
    previous = jsonfile(prior)["responses"]
    names = [f"steps_{year}" for year in range(2017, 2020)]
    pages = [api(name) for name in names]
    if not all(p["pageAudit"]["complete"] for p in pages):
        raise ValueError("Incomplete annual activity subset")
    checked = compare([r for p in previous for r in api_rows(p)], [r for p in pages for r in api_rows(p)])
    checked.update(provenance=[p["provenance"] for p in pages],
                   evidence_files=[prior, *(f"data/audits/R147_API_{n}.json" for n in names)])
    return checked


def absence():
    path = "data/provisional/employment/lfs_absence_reference_20230808_excerpt.csv"
    fresh = api("absence_total")
    if not fresh["pageAudit"]["complete"]:
        raise ValueError("Incomplete quarterly absence subset")
    actual = {}
    for row in api_rows(fresh):
        if (row["@tab"], row["@cat01"], row["@cat02"], row["@cat03"], row["@cat04"],
                row["@area"], row["@unit"]) != ("15", "0", "001", "00", "00", "00000", "万人"):
            raise ValueError("Wrong absence dimensions")
        time = row["@time"]
        q = f"{time[:4]}-Q{(int(time[6:8]) - 1) // 3 + 1}"
        actual[q] = row["$"]
    if set(actual) != {f"{y}-Q{q}" for y in range(2017, 2025) for q in range(1, 5)}:
        raise ValueError("Quarterly coverage incomplete")
    differences = [{"quarter": row["quarter"], "reference": row["absent_total"], "api": actual[row["quarter"]]}
                   for row in records(path) if row["absent_total"] != actual[row["quarter"]]]
    return {"compared": 9, "matched": 9-len(differences), "different_vintage": differences,
            "api_numeric_cells": len(actual), "provenance": fresh["provenance"],
            "evidence_files": [path, "data/audits/R147_API_absence_total.json"]}


def annual_proxy():
    path = "data/processed/P01_POPULATION_DENOMINATOR_ESTAT_2020_2022_20261208.csv"
    denominator = {r["calendar_year"]: r["population_persons"] for r in records(path) if r["area_code"] == "00000"}
    observed = {}
    paths = [path]
    for name in ("p01_pop2020", "p01_pop2022"):
        page = api(name)
        for row in api_rows(page):
            if (row["@cat01"], row["@cat02"], row["@cat03"], row["@area"], row["@unit"]) == (
                    "204", "000", "001", "00000", "人"):
                year = row["@time"][:4]
                observed[year] = row["$"]
        paths.append(f"data/audits/R147_API_{name}.json")
    if not denominator.keys() <= observed.keys():
        raise ValueError("Annual proxy source period missing")
    return {"compared": len(denominator), "matched": sum(observed[y] == v for y, v in denominator.items()),
            "evidence_files": paths}


def policy_intervals():
    table = "data/processed/P01_POLICY_EVENT_EVIDENCE_INTEGRATED_V7_20261208.csv"
    prior = "data/audits/P01_NOTICE_MATCH_R129_20261208.json"
    rows = records(table)
    mapping = {r["interval_id"]: r for r in rows}
    if len(mapping) != len(rows):
        raise ValueError("Duplicate policy interval")
    matches = 0
    audit = jsonfile(prior)
    for r in audit["records"]:
        saved = mapping[r["id"]]
        matches += ((saved["prefecture"], saved["start_date"], saved["normalized_announcement_value"]) ==
                    (r["prefecture"], r["start"], r["notice"]))
    return {"compared_notice_records": len(audit["records"]), "matched_notice_records": matches,
            "interval_counts": {k: sum(r["series"].startswith(k) for r in rows)
                                for k in ("emergency", "priority")},
            "release_boundaries": dict(sorted({k: sum(r["boundary_verification_status"] == k for r in rows)
                                               for k in {r["boundary_verification_status"] for r in rows}}.items())),
            "evidence_files": [table, prior]}


def workbook(item):
    if item == "C01-12":
        source = "data/raw/education/c01/estat_fy2024/mext_c01_fy2024_statInfId_000040366333.xlsx"
        table = "data/metadata/c01/c01_2024_national_school_absence_period_original_cells_20261201.csv"
        raw = evidence_bytes(source)
        rows = records(table)
        if any(r["source_sha256"] != digest(raw) for r in rows):
            raise ValueError("C01 original SHA-256 mismatch")
        book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            sheet = book.active
            pairs = [(r["original_count_cell"], r["nonattendance_count"]) for r in rows]
            pairs += [(coord, value) for r in rows for coord, value in zip(
                r["original_period_cells"].split("|"), r["original_period_counts"].split("|"), strict=True)]
            return {"cells": len(pairs), "matched": sum(Decimal(sheet[key].value) == Decimal(value)
                                                       for key, value in pairs),
                    "source_sha256": digest(raw), "evidence_files": [source, table]}
        finally:
            book.close()
    configs = {
        "C03-6": ("1360f378e391c31401dc591168d69b4cdd5d296d73b0a138cbf3936157b2f609.xlsx",
                  "data/processed/C03_6_WELFARE_XLSX_CELLS_20261207.csv"),
        "H04-9": ("9e8cff790f753175d6a7a53718309f3e2ef8cfa6aaf80a428a2c7c40741394d1.xls",
                  "data/processed/H04_9_XLS_CELLS_20261207.csv"),
    }
    name, table = configs[item]
    path = "data/raw/research/r147/" + name
    raw = evidence_bytes(path)
    if digest(raw) != name.rsplit(".", 1)[0]:
        raise ValueError("Archived workbook changed")
    if name.endswith(".xlsx"):
        book = load_workbook(io.BytesIO(raw), read_only=False, data_only=True)

        def read(r):
            return book[r["sheet"]].cell(int(r["row"]), int(r["column"])).value
    else:
        book = xlrd.open_workbook(file_contents=raw)

        def read(r):
            return book.sheet_by_name(r["sheet"]).cell_value(int(r["row"]) - 1, int(r["column"]) - 1)
    try:
        rows = records(table)
        numeric = matched = nonnumeric = 0
        coordinates = set()
        for row in rows:
            key = (row["sheet"], row["row"], row["column"])
            if key in coordinates:
                raise ValueError(f"Duplicate workbook cell {key}")
            coordinates.add(key)
            actual = read(row)
            if isinstance(actual, (int, float)):
                numeric += 1
                matched += Decimal(str(actual)) == Decimal(row["value"])
            else:
                nonnumeric += str(actual).strip() == row["value"].strip()
        return {"cells": len(rows), "numeric_cells": numeric, "matched": matched, "nonnumeric_matched": nonnumeric,
                "source_sha256": digest(raw), "evidence_files": [path, table]}
    finally:
        if hasattr(book, "close"):
            book.close()


def run():
    jobs = {
        "H01-8": mortality,
        "C05-4": lambda: api_check("income", "data/audits/C05_4_INCOME_API_20261207.json"),
        "H03-7": activity,
        "C02-4": absence,
        "A05-2": age_population,
        "P01-20": annual_proxy,
        "P01-6/P01-7": policy_intervals,
        **{k: lambda item=k: workbook(item) for k in ("C01-12", "C03-6", "H04-9")},
    }
    results = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        work = {item: pool.submit(job) for item, job in jobs.items()}
        for item, future in work.items():
            try:
                results[item] = future.result()
            except (OSError, ValueError, KeyError, ArithmeticError) as exc:
                results[item] = {"status": "HOLD", "error": str(exc)}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    write_json(args.report, run())
