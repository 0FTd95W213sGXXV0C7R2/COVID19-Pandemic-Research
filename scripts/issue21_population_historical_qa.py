#!/usr/bin/env python3
"""Compare 12 saved API pages to e-Stat's independently published revised Table 10."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

AUDIT = Path("data/audits")
BOOK = Path("data/raw/a05/estat/000032166848_fileKind0.xlsx")
OUTPUT = AUDIT / "ISSUE21_R2_A05_2_HISTORICAL_TABLE10_QA.json"
COORDINATES = AUDIT / "ISSUE21_R2_A05_2_HISTORICAL_TABLE10_CELLS.jsonl"


def run():
    sheet = load_workbook(BOOK, read_only=True, data_only=True).active
    assert sheet.title == "第10表"
    assert [sheet.cell(4, col).value for col in (1, 3, 4, 6, 8, 9, 27)] == [
        "時間軸コード", "人口区分", "都道府県コード", "性別", "単位", "総数", "85歳以上"]
    sex_codes = {"男女計": "000", "男": "001", "女": "002"}
    original = {}
    for idx, row in enumerate(sheet.values, 1):
        date, detail, population, area, label, sex, metric, unit, *values = row
        if population != "総人口" or metric != "人口" or unit != "千人" or not isinstance(date, int):
            continue
        assert str(date)[4:] == "001010"
        for age, value in enumerate(values[:19]):
            key = str(date)[:4], area, sex_codes[sex], ("04018" if age == 18 else f"{1000 + age:05d}")
            assert key not in original
            original[key] = value, f"{get_column_letter(age+9)}{idx}"
    pages = sorted(AUDIT.glob("R24[789]_A05_2_[0-9]*.json"))
    assert len(pages) == 12
    all_keys = set()
    differences = []
    receipts = []
    with COORDINATES.open("w") as f:
        for path in pages:
            d = json.loads(path.read_text())
            v = d["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
            p = d["provenance"]
            assert len(v) == 114 and p["parameters"]["statsDataId"] == "0004021109"
            receipts.append(dict(path=str(path), coordinates=len(v), historical_http_sha256_reported=p["apiResponseSha256"],
                                 historical_http_sha256_independently_verified=False,
                                 wrapper_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            for n, r in enumerate(v, 1):
                assert r["@cat02"] == "001" and r["@unit"] == "千人"
                key = r["@time"], r["@area"], r["@cat01"], r["@cat03"]
                assert key not in all_keys
                all_keys.add(key)
                official, cell = original[key]
                row = dict(key=key, table10_cell=cell, table10_value=official,
                           saved_page=str(path), saved_value_index=n, saved_value=r["$"])
                if str(official) != r["$"]:
                    differences.append(row)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    expected = {(str(y), f"{a:02d}000", sex, ("04018" if age == 18 else f"{1000+age:05d}"))
                for y in range(2017, 2021) for a in range(3, 9) for sex in sex_codes.values() for age in range(19)}
    assert all_keys == expected
    result = dict(recorded_at_jst=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
                  command="python scripts/issue21_population_historical_qa.py",
                  original=str(BOOK), original_url="https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032166848&fileKind=0",
                  original_sha256=hashlib.sha256(BOOK.read_bytes()).hexdigest(),
                  compared=len(expected), coordinates=str(COORDINATES), differences=differences,
                  source_http_sha_unverified=12, receipts=receipts, decision="HOLD")
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print("compared", len(expected), "different", len(differences), "historical HTTP SHA unverified", 12)


if __name__ == "__main__":
    run()
