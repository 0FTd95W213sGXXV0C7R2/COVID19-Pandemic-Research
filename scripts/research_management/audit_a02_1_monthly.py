#!/usr/bin/env python3
"""Verify the national hospital outpatient visit series against saved official sources."""
import argparse
import csv
import io
import json
import unicodedata
from collections import Counter
from pathlib import Path

from acquisition_qa import AUDITS, ROOT, atomic_write, digest, parse_csv, write_json

CATEGORIES = {"100": "総数", "130": "精神科病院", "150": "一般病院"}
IDS = {2021: "0004019963", 2022: "0004024132", 2023: "0004029012", 2024: "0004045393"}
PRIOR = ROOT / "data/A02_OUTPATIENT_RAW_VALUES_20261205.json"
ARCHIVE = ROOT / "data/raw/estat/a02_1_r142"


def normalize(value):
    return unicodedata.normalize("NFKC", value).strip()


def archive_csv(spec):
    checkpoint = ARCHIVE / f"{digest(spec['url'].encode())}.json"
    record = json.loads(checkpoint.read_text())
    raw = (ARCHIVE / record["file"]).read_bytes()
    if digest(raw) != record["sha256"] or record["url"] != spec["url"]:
        raise ValueError(f"File integrity mismatch {spec['url']}")
    return [[normalize(v) for v in row] for row in parse_csv(raw)], record


def historical(year, source, annual):
    raw, manifest = archive_csv(source)
    other, other_manifest = archive_csv(annual)
    era = {2017: ("平成29年", "29"), 2018: ("平成30年", "30"),
           2019: ("令和元年", "令和元年"), 2020: ("令和2年", "2")}
    year_name, annual_label = era[year]
    header = ["", "総数", *(f"{m}月" for m in range(1, 13))]
    if raw.count(header) != 1 or raw[0][:4] != [year_name, "病院報告", "", "(単位:人)"]:
        raise ValueError(f"Unexpected monthly header {year}")
    if "外来患者延数,月・病院の種類別" not in raw[1][0]:
        raise ValueError(f"Unexpected monthly definition {year}")
    if other[0][:4] != [year_name, "病院報告", "各年間", "(単位:人)"]:
        raise ValueError(f"Unexpected annual header {year}")
    annual_header = ["総数", "精神科病院", "結核療養所", "一般病院"]
    if sum(row[1:5] == annual_header for row in other) != 1:
        raise ValueError(f"Unexpected annual category definitions {year}")
    header_index = next(i for i, row in enumerate(other) if row[1:5] == annual_header)
    annual_row, = [row for row in other[header_index + 1:]
                   if row and row[0] == annual_label and row[1].isdecimal()]
    expected_annual = dict(zip(CATEGORIES.values(), map(int, (annual_row[1], annual_row[2], annual_row[4])),
                               strict=True))
    body = raw[raw.index(header) + 1:]
    values = [(row[0], month, int(value)) for row in body
              for month, value in enumerate(row[1:])]
    catalog = AUDITS / f"A02_1_R142_CATALOG_{year}.json"
    jpsre_hash = json.loads(catalog.read_text())["jpsre"].get("originalSha256") if catalog.exists() else None
    if jpsre_hash and jpsre_hash != manifest["sha256"]:
        raise ValueError(f"JPSRE original hash mismatch {year}")
    return values, expected_annual, {
        "official_url": source["url"], "original": manifest, "comparison_original": other_manifest,
        "jpsre_hash_match": bool(jpsre_hash),
        "notes": [" ".join(filter(None, row)) for row in raw[2:raw.index(header)]],
    }


def api(year, prior):
    table_id = IDS[year]
    url = f"https://www.e-stat.go.jp/dbview?sid={table_id}"
    if year == 2024:
        rows = [row for row in prior["rows"] if row["id"] == table_id]
        evidence = {"repo_path": str(PRIOR.relative_to(ROOT)), "source_sha256": rows[0]["source_sha"]}
    else:
        path = AUDITS / f"A02_1_R142_JPSRE_{table_id}.json"
        response = json.loads(path.read_text())
        data = response["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]
        table = data["TABLE_INF"]
        if (not response["pageAudit"]["complete"] or table["@id"] != table_id
                or table["COLLECT_AREA"] != "全国" or table["SURVEY_DATE"] != f"{year}01-{year}12"
                or table["TITLE"]["$"] != "外来患者延数，月・病院の種類別"):
            raise ValueError(f"Unexpected API metadata {year}")
        rows = data["DATA_INF"]["VALUE"]
        evidence = {"repo_path": str(path.relative_to(ROOT)), "saved_wrapper_sha256": digest(path.read_bytes()),
                    "official_api_provenance": response["provenance"], "updated": table["UPDATED_DATE"],
                    "notes": data["DATA_INF"].get("NOTE")}
    times = {f"{year}000000": 0, **{f"{year}00{m:02}{m:02}": m for m in range(1, 13)}}
    values = []
    for row in rows:
        if (row["@tab"], row["@area"], row["@unit"]) != ("240", "00000", "人"):
            raise ValueError(f"Unexpected API cell dimensions {year}")
        values.append((CATEGORIES[row["@cat01"]], times[row["@time"]], int(row["$"])))
    reference = next(record for record in prior["checks"] if record["id"] ==
                     dict(zip(IDS, ("0004019978", "0004024166", "0004029026", "0004045407")))[year])
    evidence.update(official_url=url, comparison_id=reference["id"], comparison_prefectures=reference["prefectures"])
    return values, {"総数": reference["national"]}, evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--series", required=True, type=Path)
    args = parser.parse_args()
    specs = json.loads((AUDITS / "A02_1_R142_SOURCES.json").read_text())
    prior = json.loads(PRIOR.read_text())
    results = []
    series = []
    for year in range(2017, 2025):
        if year < 2021:
            monthly, annual = sorted((s for s in specs if s["year"] == year), key=lambda s: "series" in s)
            rows, reference, evidence = historical(year, monthly, annual)
        else:
            rows, reference, evidence = api(year, prior)
        keys = Counter((category, month) for category, month, _ in rows)
        expected = {(category, m) for category in (["総数"] if year == 2024 else CATEGORIES.values())
                    for m in range(13)}
        if set(keys) != expected or any(n != 1 for n in keys.values()) or any(value < 0 for _, _, value in rows):
            raise ValueError(f"Missing, extra, duplicate or negative observations {year}")
        grid = {(category, month): value for category, month, value in rows}
        for category in {c for c, _ in grid}:
            if sum(grid[category, m] for m in range(1, 13)) != grid[category, 0]:
                raise ValueError(f"Annual-monthly mismatch {year} {category}")
        if year != 2024 and any(grid["総数", m] != grid["精神科病院", m] + grid["一般病院", m]
                                for m in range(13)):
            raise ValueError(f"Hospital subtotals mismatch {year}")
        if any(grid[c, 0] != value for c, value in reference.items()):
            raise ValueError(f"Independent annual mismatch {year}")
        results.append({"year": year, "values": len(rows), "duplicate_keys": 0, "missing_keys": 0,
                        "independent_annual_matches": len(reference), **evidence})
        series.extend((year, month, category, value, "人", evidence["official_url"])
                      for category, month, value in sorted(rows))
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["year", "month_0_is_annual", "hospital_type", "outpatient_visits", "source_unit", "official_url"])
    writer.writerows(series)
    csv_bytes = stream.getvalue().encode()
    atomic_write(args.series, csv_bytes)
    write_json(args.report, {
        "id": "A02-1", "acquisition_qa": "HOLD", "formal_adoption": "HOLD",
        "scope": "病院報告の全国外来患者延数。受診の延べ数、暦年、単位は原典表記の人",
        "unresolved": ["実患者数の定義と原典", "2017～2018年の地域年次と2019～2020年G4監査の主台帳統合",
                       "全月次値の別公表系列による独立照合", "遡及訂正の全履歴"],
        "series_sha256": digest(csv_bytes), "observations": len(series), "years": results,
    })


if __name__ == "__main__":
    main()
