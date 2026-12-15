#!/usr/bin/env python3
"""DOT147: compare stored LFS published annual levels, not year-on-year rows."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

SPECS = {
    "2022": ("23d5b3fdd62ff05d3184ab7346e3daba38c11a44cfa3bc6c5b4bc359f378971d", {"industry": (12, "表Ⅰ－10", 2016, 2022), "region": (21, "表Ⅰ－19", 2013, 2022)}),
    "2024": ("608ccc1010f9b586cdee83a995db88e92ea8ded9d978ffd627be9f8d5d0eac07", {"industry": (12, "表Ⅰ－10", 2018, 2024), "region": (20, "表Ⅰ－18", 2014, 2024)}),
}
COLUMNS = {
    "industry": ["総数", "農業・林業", "非農林業", "建設業", "製造業", "情報通信業", "運輸業・郵便業", "卸売業・小売業", "金融業・保険業", "不動産業・物品賃貸業", "学術研究・専門技術サービス業", "宿泊業・飲食サービス業", "生活関連サービス業・娯楽業", "教育・学習支援業", "医療・福祉", "複合サービス事業", "その他サービス業", "公務"],
    "region": ["北海道", "東北", "南関東", "北関東・甲信", "北陸", "東海", "近畿", "中国", "四国", "九州", "沖縄"],
}
TABLE_LABELS = {"industry": "主な産業別休業者数の推移", "region": "地域別休業者数の推移"}

def read_levels(filename, edition):
    sha, specs = SPECS[edition]
    assert hashlib.sha256(Path(filename).read_bytes()).hexdigest() == sha
    out = {}
    for key, (page, number, first, last) in specs.items():
        txt = subprocess.check_output(["pdftotext", "-layout", "-f", str(page), "-l", str(page), filename, "-"], text=True)
        title = re.compile(re.escape(number) + r"\s+" + re.escape(TABLE_LABELS[key]))
        matches = list(title.finditer(txt))
        assert len(matches) == 1
        table = txt[matches[0].end():]
        assert "（万人）" in table
        data = {}
        for line in table.splitlines():
            m = re.fullmatch(r"\s*(?:[実数対前年増減]\s+)?(20\d\d)年?\s+((?:-?\d+\s*)+)", line)
            if not m:
                continue
            y = int(m[1])
            if y in data:
                break  # first occurrence of a year in the separate change block
            if y != first + len(data):
                raise ValueError(f"{edition}/{key}: unexpected year {y}")
            vs = m[2].split()
            assert len(vs) == len(COLUMNS[key])
            assert all(re.fullmatch(r"\d+", v) for v in vs)
            data[y] = vs
            if y == last:
                break
        assert list(data) == list(range(first, last + 1))
        out[key] = data
    return out

def main():
    assert len(sys.argv) == 3, "Usage: script source2022.pdf source2024.pdf"
    old, new = read_levels(sys.argv[1], "2022"), read_levels(sys.argv[2], "2024")
    out = {}
    for key, cols in COLUMNS.items():
        years = list(range(2018 if key == "industry" else 2017, 2023))
        comparison = [{"year": y, "column": c, "source_column": i+1, "2022": old[key][y][i], "2024": new[key][y][i], "match": old[key][y][i] == new[key][y][i]} for y in years for i,c in enumerate(cols)]
        scope = {str(y): {"edition": "2024" if y in new[key] else "2022", "raw": (new[key] if y in new[key] else old[key])[y]} for y in range(2017, 2025)}
        out[key] = {"columns": cols, "comparison": comparison, "scope": scope,
                    "compared": len(comparison), "matches": sum(i["match"] for i in comparison),
                    "unique_covered": sum(len(r["raw"]) for r in scope.values())}
    print(json.dumps(out, ensure_ascii=False))

if __name__ == "__main__":
    main()
