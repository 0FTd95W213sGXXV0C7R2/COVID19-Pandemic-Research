"""Check R145 e-Stat subsets and the preserved FDMA worksheet against saved coordinates."""
import argparse
import csv
import io
import json
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from acquisition_qa import AUDITS, ROOT, digest, write_json
from recompute_qa import evidence_bytes


def records(path):
    return list(csv.DictReader(io.StringIO(evidence_bytes(path).decode("utf-8-sig"))))


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Repeated observation {key}")
        result[key] = value
    return result


def api(name, count):
    path = AUDITS / f"R145_API_{name}.json"
    response = json.loads(path.read_text())
    data = response["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]
    rows = data["DATA_INF"]["VALUE"]
    if not response["pageAudit"]["complete"] or len(rows) != count:
        raise ValueError(f"Incomplete subset {name}")
    labels = {obj["@id"]: {c["@code"]: c["@name"] for c in (
        obj["CLASS"] if isinstance(obj["CLASS"], list) else [obj["CLASS"]]
    )} for obj in data["CLASS_INF"]["CLASS_OBJ"]}
    return rows, labels, str(path.relative_to(ROOT))


def result(saved, original):
    same = sum(saved[k] == original[k] for k in saved.keys() & original.keys())
    return {"saved": len(saved), "original": len(original), "match": same,
            "missing": len(saved.keys() - original.keys()), "extra": len(original.keys() - saved.keys()),
            "different": len(saved.keys() & original.keys()) - same}


def population():
    path = "data/metadata/a05/population_candidate.csv"
    annual = "data/metadata/a05/population_audit.json"
    saved = unique(((r["year"], r["area_code"]), int(r["population_thousands"])) for r in records(path))
    saved.update({(year, "00000"): info["national_thousands"] for year, info in
                  json.loads(evidence_bytes(annual))["annual"].items()})
    original, files = {}, [path, annual]
    for name in ("POPULATION_SUBSET", "POPULATION_2021_2024"):
        rows, labels, source = api(name, 192)
        files.append(source)
        if labels["cat01"]["001"] != "男女計" or labels["cat02"]["001"] != "総人口":
            raise ValueError("Unexpected population definition")
        keyed = unique(((labels["time"][r["@time"]][:4], r["@area"]), int(r["$"]))
                       for r in rows if r["@cat01"] == r["@cat02"] == "001" and r["@unit"] == "千人")
        if len(keyed) != 192 or original.keys() & keyed.keys():
            raise ValueError("Unexpected population coordinates")
        original.update(keyed)
    if {y for y, _ in original} != {str(y) for y in range(2017, 2025)}:
        raise ValueError("Unexpected population series years")
    return {**result(saved, original), "evidence_files": files,
            "scope": "全国及び47都道府県、男女計の総人口、2017〜2024年各年10月1日、千人",
            "vintage": "2017–2020 国勢調査基準による公式補間補正。2021–2024 公表時点の人口推計。人口分母の他指標への使用は別途審査。"}


def sport():
    path = "data/processed/C07_9_SPORT_PREFECTURE_SEX_2016_2021_20261208.csv"
    saved_rows = records(path)
    saved = unique(((r["year"], r["area_code_5"], r["sex_code"]), Decimal(r["sport_participation_pct"]))
                   for r in saved_rows if r["unit"] == "％")
    area_codes = {r["area_name"]: r["area_code_5"] for r in saved_rows if r["year"] == "2016"}
    original, files = {}, [path]
    for year, table in (("2016", "0003188460"), ("2021", "0003456409")):
        rows, labels, source = api(table, 144)
        files.append(source)
        keyed = unique(((year, r["@area"] if year == "2021" else
                        area_codes[labels["cat02"][r["@cat02"]].split("_", 1)[1]], r["@cat01"]),
                        Decimal(r["$"])) for r in rows if r["@unit"] == "％")
        if len(keyed) != 144:
            raise ValueError("Unexpected sports coordinates")
        original.update(keyed)
    return {**result(saved, original), "evidence_files": files,
            "scope": "社会生活基本調査の全国・47都道府県、男女計・男・女、2016・2021年スポーツ行動者率",
            "limit": "行動者率から文化・スポーツ参加機会全体を確定できない。"}


def fdma():
    path = "data/raw/fdma/emergency_transport/coronavirus_data.xlsx"
    manifest = "data/audits/fdma/emergency_transport/source_manifest.json"
    table = "data/metadata/a01/fdma_2024fy_previous_year_difficulty_workbook_reconciliation_20261201.csv"
    raw = evidence_bytes(path)
    if digest(raw) != json.loads(evidence_bytes(manifest))["sha256"]:
        raise ValueError("FDMA original hash differs")
    stored = records(table)
    saved = unique((r["workbook_cell"], int(r["pdf_previous_year_difficulty"])) for r in stored)
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        sheet = next(s for s in book if "搬送困難事案" in s.title and "今回" in s.title)
        original = {cell.coordinate: int(cell.value) for row in sheet for cell in row
                    if getattr(cell, "coordinate", None) in saved}
    finally:
        book.close()
    return {**result(saved, original), "evidence_files": [path, manifest, table],
            "scope": "2024年度公表PDF前年同期の52本部×51週を、保存済み2023年度XLSXと照合",
            "limit": "全期間の公表範囲及び様式変更前後の確認は残る。"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    out = {}
    for key, job in (("A05-1", population), ("C07-9", sport), ("A01-1", fdma)):
        try:
            out[key] = job()
        except (OSError, ValueError, KeyError, StopIteration) as exc:
            out[key] = {"status": "HOLD", "error": str(exc)}
    write_json(args.report, out)
