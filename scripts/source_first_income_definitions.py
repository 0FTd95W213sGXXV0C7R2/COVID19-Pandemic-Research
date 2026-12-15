"""Verify official definition boundaries and attach non-spliceable comparison keys."""
import csv
import io
import json

from source_first_pipeline import sha

DEFINITION = "data/audits/R386_INCOME_DEFINITION_EVIDENCE.json"
CANDIDATE = "data/provisional/source_first/C05_4_DEFINITION_SEGMENTS.csv"
SOURCE = "data/processed/C05_4_INCOME_2017_2024_R172.csv"


def comparison_key(item, year, indicator, basis=None):
    if item == "C05-4":
        if indicator in {"004", "005", "006"}:
            return f"C05-4:{indicator}:disposable:{'pre-2018' if year < 2018 else '2018-onward'}"
        return f"C05-4:{indicator}:table1"
    if item == "C05-8" and basis in {"old", "new"}:
        geography = {1994: "excludes-Hyogo", 2015: "excludes-Kumamoto"}.get(year, "national")
        return f"C05-8:{indicator}:{basis}:{geography}"
    raise ValueError("unrecognized scope")


def segments_verified(read):
    record = json.loads(read(DEFINITION))
    for file in record["official_pdfs"]:
        if sha(read(file["path"])) != file["sha256"] or not file["checks"]:
            return False
        if any(not (check["poppler"] and check["mupdf"]) for check in file["checks"]):
            return False
    if len(record["official_pdfs"]) != 2:
        return False
    source = list(csv.DictReader(io.StringIO(read(SOURCE).decode("utf-8-sig"))))
    segmented = list(csv.DictReader(io.StringIO(read(CANDIDATE).decode("utf-8-sig"))))
    if len(source) != len(segmented) or len(source) != 72:
        return False
    for original, row in zip(source, segmented):
        if any(row.get(key) != value for key, value in original.items()):
            return False
        expected = comparison_key("C05-4", int(row["income_year"]), row["indicator_code"])
        if row["comparison_key"] != expected or row["cross_segment_policy"] != "PROHIBITED":
            return False
    # The source's 2018 break explicitly concerns disposable-income columns.
    raw = read("data/raw/source_first_trials/estat_000040473360.csv").decode("cp932")
    return "「可処分所得金額」は、平成30年から算出方法を変更している" in raw
