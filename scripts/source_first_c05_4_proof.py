"""Recompute the complete C05-4 coordinate and literal comparison from pinned inputs."""
import csv
import io
import json
import re
from collections import Counter
from urllib.parse import urljoin, urlsplit

from source_first_pipeline import sha
from source_first_income_definitions import CANDIDATE, DEFINITION, segments_verified
from source_first_scope import file_identity

SPEC = "data/requests/r383_c05_4_spec.json"
NORMALIZED = "data/processed/C05_4_INCOME_2017_2024_R172.csv"
CATALOG = "data/requests/r377_estat_catalog.json"
RECEIPT = "data/audits/R171_INCOME_CSV_VERIFIED.json"


def required_coordinates(item, spec):
    if item["id"] != spec["item"] or item["period"] != spec["period"] or item["granularity"] != spec["granularity"]:
        raise ValueError("research specification changed")
    start, end = map(int, re.fullmatch(r"(\d{4})～(\d{4})所得対象年", item["period"]).groups())
    count = int(re.fullmatch(r"全国・年次・(\d+)指標", item["granularity"])[1])
    expected_codes = {f"{idx:03}" for idx in range(1, count + 1)}
    if set(spec["indicator_headers"]) != expected_codes or spec["geography"] != "全国":
        raise ValueError("incomplete specification classification")
    return {(str(year), spec["geography"], code)
            for year in range(start, end + 1) for code in expected_codes}


def authenticate(url, detail, catalog, spec):
    from lxml import html
    if file_identity(url) != (spec["download_id"], "1"):
        return False
    matches = [entry for entry in catalog["response"]["matches"]
               if (entry["catalogId"], entry["resourceId"], entry["statInfId"], entry["releaseDate"])
               == (spec["catalog_id"], spec["resource_id"], spec["download_id"], spec["release_date"])
               and file_identity(entry["sourceURL"]) == file_identity(url)]
    page = html.fromstring(detail.decode("utf-8"))
    rows = page.xpath("//table[contains(@class,'stat-resource_table')]//tr")
    fields = {r[0].text_content().strip(): r[1].text_content().strip() for r in rows if len(r) >= 2}
    links = page.xpath("//a[@data-file_id=$resource]/@href", resource=spec["resource_id"])
    return (len(matches) == 1 and len(links) == 1
            and file_identity(urljoin("https://www.e-stat.go.jp/", links[0])) == file_identity(url)
            and fields.get("担当機関") == spec["publisher"]
            and fields.get("政府統計コード") == spec["statistics_code"]
            and "全国の世帯" in fields.get("調査の概要", ""))


def compare(required, original, candidate):
    counts = Counter({"match": 0, "mismatch": 0, "missing": 0, "extra": 0, "indeterminate": 0})
    cells = []
    for key in sorted(required | original.keys() | candidate.keys()):
        a, b = original.get(key, []), candidate.get(key, [])
        if key not in required:
            state = "extra"
        elif not a or not b:
            state = "missing"
        elif len(a) != 1 or len(b) != 1:
            state = "indeterminate"
        elif a[0] == b[0]:
            state = "match"
        else:
            state = "mismatch"
        counts[state] += 1
        cells.append({"key": key, "original": a, "normalized": b, "status": state})
    return dict(counts), cells


def build(item, job, detail_job, read):
    spec = json.loads(read(SPEC))
    required = required_coordinates(item, spec)
    raw = read(job["raw_path"])
    extracted = read(job["output"])
    official_detail = read(detail_job["raw_path"])
    catalog = read(CATALOG)
    normalized = read(NORMALIZED)
    receipt_raw = read(RECEIPT)
    provenance = json.loads(receipt_raw)["download"]["provenance"]
    if sha(raw) != job["source_sha256"] or sha(extracted) != job["output_sha256"] or sha(official_detail) != detail_job["source_sha256"]:
        raise ValueError("pinned proof inputs changed")
    table = list(csv.reader(io.StringIO(raw.decode("cp932"), newline=""), strict=True))
    # Single independent raw reader; compare with the already published candidate,
    # including literal text, physical coordinates, units and publication identity.
    observed, candidate = {}, {}
    permitted_years = {key[0] for key in required}
    headers = {}
    for code in spec["indicator_headers"]:
        column = int(code)
        headers[code] = [row[column] for row in table[13:18] if row[column]]
    for number, row in enumerate(table, 1):
        match = re.fullmatch(r"(\d{4})\(.+\)年", row[0]) if row else None
        if not match or match[1] not in permitted_years:
            continue
        for index, raw_value in enumerate(row[1:], 1):
            key = (match[1], spec["geography"], f"{index:03}")
            observed.setdefault(key, []).append(
                [raw_value, number, index + 1, "人" if index in (8, 9) else "万円", spec["download_id"]]
            )
    for row in csv.DictReader(io.StringIO(normalized.decode("utf-8-sig"))):
        key = (row["income_year"], spec["geography"], row["indicator_code"])
        candidate.setdefault(key, []).append(
            [row["raw_value"], int(row["source_row"]), int(row["source_column"]), row["unit"], row["stat_inf_id"]]
        )
    counts, cells = compare(required, observed, candidate)
    csv_coords = {(row, col): value for records in observed.values()
                  for value, row, col, _, _ in records}
    linked = {(v["row"], v["column"]): v["raw_value"]
              for v in map(json.loads, extracted.splitlines())
              if (v["row"], v["column"]) in csv_coords}
    official = (detail_job["source_url"] == "https://www.e-stat.go.jp/stat-search/files?stat_infid=" + spec["download_id"]
                and authenticate(job["source_url"], official_detail, json.loads(catalog), spec))
    resolved = segments_verified(read)
    return {
        "required_count": len(required), "counts": counts, "cells": cells,
        "headers_match": headers == spec["indicator_headers"], "headers": headers,
        "official": official,
        "acquisition_receipt_verified": (provenance["sourceURL"] == job["source_url"]
                                         and provenance["originalFileSha256"] == sha(raw)
                                         and provenance["retrievedAtJST"] == job["acquired_at_jst"]),
 "extraction_matches": linked == csv_coords,
        "definition_boundary": spec["definition_boundary"], "definition_resolved": resolved, "cross_definition_splice": "PROHIBITED",
        "input_sha256": {SPEC: sha(read(SPEC)), job["raw_path"]: sha(raw), job["output"]: sha(extracted),
                         detail_job["raw_path"]: sha(official_detail), CATALOG: sha(catalog), NORMALIZED: sha(normalized), RECEIPT: sha(receipt_raw), DEFINITION: sha(read(DEFINITION)), CANDIDATE: sha(read(CANDIDATE))},
    }
