"""Compare the published Gini series with independent PDF text extraction."""
import csv
import json
import re
import subprocess
import unicodedata
from pathlib import Path

import pymupdf
from lxml import html

from source_first_pipeline import ROOT, dump, now, sha

PDF = "data/raw/research/r388/estat_000040391325.pdf"
CATALOG = "data/raw/research/r388/estat_000040391325_catalog.html"
SERIES = "data/processed/C05_9_GINI_OFFICIAL_2017_2021_2023_20261207.csv"
YEARS = {2017: "平成29年", 2021: "令和3年", 2023: "令和5年"}
COLUMNS = ("initial", "after_cash_benefits_social_insurance", "disposable", "redistributed")


def numeric_row(text, label):
    normalized = unicodedata.normalize("NFKC", text)
    rows = [line.strip() for line in normalized.splitlines() if line.strip().startswith(label)]
    if len(rows) != 1:
        raise ValueError(f"expected one table row for {label}")
    values = re.findall(r"\b0\.\d{4}\b", rows[0])
    if len(values) != 4:
        raise ValueError(f"expected four Gini coefficients for {label}")
    return values


def main():
    catalog = html.fromstring((ROOT / CATALOG).read_text())
    extract = lambda name: catalog.xpath("normalize-space(//tr[th[normalize-space()=$name]]/td[1])", name=name)
    if (extract("担当機関") != "厚生労働省"
            or len(catalog.xpath('//a[contains(@href,"statInfId=000040391325") and contains(@href,"fileKind=2")]')) != 1):
        raise ValueError("catalog publisher or direct PDF link mismatch")
    ledger = json.loads((ROOT / "data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json").read_bytes())
    requirement = next(item for item in ledger["items"] if item["id"] == "C05-9")
    if requirement["period"] != "2017・2021・2023調査年" or requirement["granularity"] != "全国・世帯単位及び等価所得世帯員単位・4所得定義":
        raise ValueError("research requirement changed")
    with (ROOT / SERIES).open(newline="") as file:
        rows = {(r["unit"], int(r["survey_year"])): r for r in csv.DictReader(file)}
    use = {"household": (10, "2"), "equivalised_person": (20, "9")}
    assert set(rows) == {(u, y) for u in use for y in YEARS}
    comparisons = []
    with pymupdf.open(ROOT / PDF) as pdf:
        for unit, (page, table) in use.items():
            poppler = subprocess.check_output(
                ["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(ROOT / PDF), "-"],
                timeout=20,
            ).decode()
            mupdf = pdf[page - 1].get_text(sort=True)
            for year, label in YEARS.items():
                a, b = numeric_row(poppler, label), numeric_row(mupdf, label)
                source = rows[unit, year]
                if source["table"] != table:
                    raise ValueError("source table differs")
                for k, left, right in zip(COLUMNS, a, b):
                    comparisons.append({"unit": unit, "survey_year": year, "page": page, "table": table,
                                        "column": k, "poppler": left, "mupdf": right,
                                        "normalized": source[k], "match": left == right == source[k]})
    return {"recorded_at_jst": now(), "source": PDF, "source_sha256": sha((ROOT / PDF).read_bytes()),
            "catalog": CATALOG, "catalog_sha256": sha((ROOT / CATALOG).read_bytes()),
            "normalized": SERIES, "normalized_sha256": sha((ROOT / SERIES).read_bytes()),
            "matches": sum(x["match"] for x in comparisons), "cells": comparisons,
            "scope": [requirement["period"], requirement["granularity"]],
            "source_url": "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040391325&fileKind=2",
            "catalog_url": "https://www.e-stat.go.jp/stat-search/files?stat_infid=000040391325",
            "technical": "PASS" if all(x["match"] for x in comparisons) else "HOLD", "analysis": "NOT_RUN"}


if __name__ == "__main__":
    dump(ROOT / "data/audits/R388_C05_9_OFFICIAL_PDF_PROOF.json", main())
