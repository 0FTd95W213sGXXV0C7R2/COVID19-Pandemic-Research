#!/usr/bin/env python3
"""C01 verify fully transcribed 2018/2019/2022 factor errata cell-pairs.

This script validates the curated transcription and original bytes, not
OCR, color-detection, or e-Stat source workbook parity.
"""
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "data/metadata/c01"
DOC = ROOT / "docs"
NAME = "c01_fy2018_2019_2022_factor_errata_all_highlighted_cell_pairs_20261201.csv"
TABLE = META / NAME
SAMPLE = META / "c01_fy2018_2019_2022_factor_errata_direction_verified_examples_20261201.csv"
INDEX = META / "c01_2017_2024_official_errata_pdf_register_20261201.json"
NOW = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
with TABLE.open(newline="", encoding="utf-8") as h:
    rows = list(csv.DictReader(h))
with SAMPLE.open(newline="", encoding="utf-8") as h:
    samples = list(csv.DictReader(h))
index = json.loads(INDEX.read_text(encoding="utf-8"))
origin = {z["original_url"]: z for z in index["entries"]}
expected_sizes = {
    2018: {"人": 16, "%": 12},
    2019: {"人": 16, "%": 8},
    2022: {"人": 8, "%": 0},
}
page_pairs = {2018: {(3, 5), (4, 6)}, 2019: {(2, 3)}, 2022: {(7, 8)}}
by_year = Counter()
errors = []
unique = set()
source_bytes_validated = set()

for i, r in enumerate(rows, 2):
    prefix = f"CSV line {i}"
    try:
        y = int(r["fiscal_year"])
        unit = r["cell_unit"]
        old = Decimal(r["value_before_wrong"])
        new = Decimal(r["value_after_correct"])
        delta = Decimal(r["delta_correct_minus_wrong"])
        correct_page = int(r["pdf_page_correct_0based"])
        wrong_page = int(r["pdf_page_wrong_0based"])
    except (ValueError, InvalidOperation, KeyError) as e:
        errors.append(f"{prefix}: malformed type: {e}")
        continue
    if y not in expected_sizes or unit not in ("人", "%"):
        errors.append(f"{prefix}: unexpected year/unit: {y}/{unit}")
        continue
    if new - old != delta:
        errors.append(f"{prefix}: wrong to correct delta is inverted or wrong")
    if unit == "人" and (old != old.to_integral_value() or new != new.to_integral_value()):
        errors.append(f"{prefix}: counts must be integral")
    if unit == "%" and ((old * 10 != (old * 10).to_integral_value()) or
                           (new * 10 != (new * 10).to_integral_value())):
        errors.append(f"{prefix}: percentages require <=1 digit after decimal")
    if (correct_page, wrong_page) not in page_pairs[y]:
        errors.append(f"{prefix}: wrong source PDF page direction")
    if y == 2018 and r["row_category"] == "主たるもの":
        errors.append(f"{prefix}: 2018 reason cross-tab cannot be classified as main factor")
    identifier = tuple(r[k] for k in (
        "fiscal_year", "population_label", "row_category",
        "column_category", "ratio_context", "cell_unit"))
    if identifier in unique:
        errors.append(f"{prefix}: duplicate axis cell")
    unique.add(identifier)
    by_year[(y, unit)] += 1
    url = r["source_pdf"]
    source = origin.get(url)
    if not source or r["source_sha256"] != source["sha256"]:
        errors.append(f"{prefix}: official URL/SHA registry mismatch")
        continue
    if url not in source_bytes_validated:
        raw = ROOT / source["raw_path"]
        if not raw.is_file():
            errors.append(f"{prefix}: archived original PDF is missing: {raw.relative_to(ROOT)}")
        else:
            actual = hashlib.sha256(raw.read_bytes()).hexdigest()
            if actual != source["sha256"]:
                errors.append(f"{prefix}: archived original PDF SHA mismatch")
            else:
                source_bytes_validated.add(url)

for y, group in expected_sizes.items():
    for unit, n in group.items():
        if by_year[(y, unit)] != n:
            errors.append(f"{y}/{unit}: expected {n} changes, found {by_year[(y, unit)]}")
if len(rows) != 60:
    errors.append(f"expected 60 rows, found {len(rows)}")
if len(samples) != 14:
    errors.append(f"expected 14 previously audited example pairs, found {len(samples)}")
for sample in samples:
    candidates = [r for r in rows
        if r["fiscal_year"] == sample["fiscal_year"]
        and r["population_label"] == sample["school_population"]
        and r["column_category"] == sample["factor"]
        and r["value_before_wrong"] == sample["erroneous_value"]
        and r["value_after_correct"] == sample["correct_value"]
        and r["cell_unit"] == "人"]
    if len(candidates) != 1:
        errors.append(f"sample mismatch: {sample['fiscal_year']}/{sample['school_population']}/"
                      f"{sample['factor']}: candidates={len(candidates)}")
    elif sample["fiscal_year"] == "2018" and candidates[0]["row_category"] != "計":
        errors.append("2018 samples must be cross-tab total row")
if len(source_bytes_validated) != 3:
    errors.append(f"3 original PDFs must validate, only {len(source_bytes_validated)} verified")
result = {
    "schema": "c01_factor_2018_2019_2022_errata_transcription_integrity_gate_v1",
    "recorded_at_jst": NOW,
    "row_count": len(rows),
    "expected_rows": 60,
    "year_unit_counts": {str(y): {unit: by_year[(y, unit)] for unit in ("人", "%")}
                         for y in expected_sizes},
    "original_pdfs_sha256_verified": len(source_bytes_validated),
    "previous_14_examples_consistent": not any("sample mismatch" in e for e in errors),
    "checks_passed": len(errors) == 0,
    "errors": errors,
    "limits": [
        "CSV source cells transcribed manually from the official PDF images",
        "No automatic image segmentation/OCR confirmation of yellow cells",
        "No official e-Stat workbook comparison completed for 2018/2019/2022",
        "Data use for policy analysis remains blocked",
    ],
}
out = META / "c01_fy2018_2019_2022_factor_errata_60_cell_integrity_gate_20261201.json"
out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
doc = DOC / "C01_FY2018_2019_2022_FACTOR_ERRATA_60_CELL_INTEGRITY_GATE_20261201.md"
doc.write_text("\n".join([
    "# C01 2018・2019・2022年度 表4-7正誤60セルの自動品質ゲート",
    "", f"記録日時（日本時間）：{NOW}",
    "", f"対象：`{TABLE.relative_to(ROOT)}`",
    f"元PDF原本のSHA256合致：{len(source_bytes_validated)}/3件",
    f"訂正セル数：{len(rows)}/60件",
    f"旧14セル標本との一致：{'確認' if result['previous_14_examples_consistent'] else '未一致'}",
    f"総合判定：{'PASS' if not errors else 'FAIL'}",
    "", "年度別内訳：",
    *[f"- {y}年度：人数{by_year[(y, '人')]}セル、割合{by_year[(y, '%')]}セル"
      for y in expected_sizes],
    "", "訂正前後値の計算、二重転記、正/誤PDFページ順、2018年度の交差表構造、14セル標本との対応、原PDFのSHAを検査。",
    "ただし**原画像の黄色セルを自動抽出する機能はない**。全セルの網羅性は原PDF画像との人的照合記録に基づく。",
    "e-Stat正式原Excelとの一対一突合は未完了。年度横断統計分析・行政照会は実施しない。",
    "", "エラー：", *([f"- {e}" for e in errors] if errors else ["- なし"]),
    "", f"JSON：`{out.relative_to(ROOT)}`"
]) + "\n", encoding="utf-8")
print(json.dumps({"recorded_at_jst": NOW, "rows": len(rows), "pdfs_verified": len(source_bytes_validated),
                  "errors": errors}, ensure_ascii=False))
if errors:
    raise SystemExit("Factor erratum transcription integrity validation failed")
