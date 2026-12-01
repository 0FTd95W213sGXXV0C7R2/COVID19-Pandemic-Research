#!/usr/bin/env python3
"""Acquire 2024 official e-Stat high-school table 5-1 and audit value candidate cells.
Presence is *not* semantically verified identity: all ambiguous cells are held.
No policy-effect estimation or statistical analysis.
"""
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "data/metadata/c01"
RAW = ROOT / "data/raw/education/c01/estat_fy2024"
DOC = ROOT / "docs"
ID = "000040366367"
URL = f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ID}&fileKind=0"
PAGE = f"https://www.e-stat.go.jp/stat-search/files?stat_infid={ID}"
SOURCE_CSV = META / "c01_fy2024_high_school_absence_original_pdf_cell_audit_20261201.csv"
NAME = "mext_c01_fy2024_high_school_5_1_statInfId_000040366367.xlsx"
NOW = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
FIELDS = ["enrolled", "sickness", "economic", "nonattendance", "other", "long_term_total"]
TARGET = {field: None for field in FIELDS}
TARGET["enrolled"] = "在籍"
TARGET["sickness"] = "病気"
TARGET["economic"] = "経済的理由"
TARGET["nonattendance"] = "不登校"
TARGET["other"] = "その他"
TARGET["long_term_total"] = "長期欠席者数"
RAW.mkdir(parents=True, exist_ok=True)
META.mkdir(parents=True, exist_ok=True)

with SOURCE_CSV.open(encoding="utf-8", newline="") as fh:
    rows = list(csv.DictReader(fh))
expected = {}
for row in rows:
    if row["fiscal_year"] != "2024" or row["school_type"] != "high_school":
        continue
    expected[row["establishment"]] = {
        key: int(row[key]) for key in FIELDS
    }
if set(expected) != {"national", "public", "private", "all"}:
    raise ValueError(f"unexpected 2024 PDF rows: {list(expected)}")

result = {
    "schema": "c01_2024_high_school_estat_51_raw_bytes_and_numeric_candidate_audit_v1",
    "recorded_at_jst": NOW,
    "source_page": PAGE,
    "official_download": URL,
    "statInfId": ID,
    "official_pdf": rows[0]["source_pdf_url"],
    "source_csv": str(SOURCE_CSV.relative_to(ROOT)),
    "download": {"http_status": None, "raw_path": None, "bytes": None, "sha256": None, "error": None},
    "sheets": [],
    "comparisons": [],
    "method": "Match exact integers anywhere in original Excel cells, record candidate coordinates and multiplicity; do not infer table row/column identity from value alone",
    "cell_semantics_verified": False,
    "pdf_excel_equivalence_verified": False,
    "statistical_analysis": False,
    "analysis_adoption": "HOLD_PENDING_HEADER_AND_ROW_SEMANTIC_MAPPING_AND_VERSION_AUDIT"
}

try:
    ses = requests.Session()
    ses.headers.update({
        "User-Agent": "Mozilla/5.0 (research source-integrity audit; e-Stat official Excel)",
        "Accept": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*",
    })
    response = ses.get(URL, timeout=45)
    result["download"]["http_status"] = response.status_code
    response.raise_for_status()
    payload = response.content
    if not zipfile.is_zipfile(io.BytesIO(payload)):
        raise ValueError("Official response is not ZIP-based XLSX")
    workbook = load_workbook(io.BytesIO(payload), read_only=True, data_only=True)
    raw_path = RAW / NAME
    raw_path.write_bytes(payload)
    result["download"].update({
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "raw_path": str(raw_path.relative_to(ROOT))
    })
    target_nums = {v for rr in expected.values() for v in rr.values()}
    found = defaultdict(list)
    for sheet in workbook.worksheets:
        counts = 0
        previews = []
        for row_index, row in enumerate(sheet.iter_rows(values_only=True), 1):
            if row_index <= 20:
                pieces = []
                for col_index, val in enumerate(row[:24], 1):
                    if val is not None:
                        pieces.append({"cell": f"{get_column_letter(col_index)}{row_index}", "value": str(val)[:100]})
                if pieces:
                    previews.append(pieces)
            for col_index, val in enumerate(row, 1):
                if isinstance(val, bool):
                    continue
                if isinstance(val, (int, float)) and int(val) == val:
                    n = int(val)
                elif isinstance(val, str):
                    vv = val.strip().replace(",", "").replace("，", "")
                    if not re.fullmatch(r"[0-9]+", vv):
                        continue
                    n = int(vv)
                else:
                    continue
                counts += 1
                if n in target_nums:
                    if len(found[n]) < 40:
                        found[n].append({"sheet": sheet.title, "cell": f"{get_column_letter(col_index)}{row_index}"})
        result["sheets"].append({"name": sheet.title, "rows": sheet.max_row, "columns": sheet.max_column,
                                "numeric_like_cells": counts, "first_20_rows_nonempty_preview": previews})
    workbook.close()
    for ownership, fields in expected.items():
        for field, pdf_value in fields.items():
            occurrences = found[pdf_value]
            result["comparisons"].append({
                "ownership": ownership, "field": field, "pdf_value": pdf_value,
                "excel_candidate_cells": occurrences,
                "candidate_count_capped_at_40": len(occurrences),
                "value_present": bool(occurrences),
                "direct_source_cell_reconciled": False,
                "status": "VALUE_CANDIDATE_FOUND_SEMANTICS_UNVERIFIED" if occurrences else "VALUE_NOT_FOUND__HOLD"
            })
    result["candidate_values_present"] = sum(x["value_present"] for x in result["comparisons"])
    result["candidate_expected_cells"] = len(result["comparisons"])
except Exception as exc:
    result["download"]["error"] = f"{type(exc).__name__}: {exc}"[:400]

dest = META / "c01_fy2024_high_school_estat51_original_xlsx_candidate_audit_20261201.json"
dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
report = [
    "# C01 2024年度高校 5-1 e-Stat原Excel取得・候補セル監査",
    "", "記録日時（日本時間）：" + NOW, "",
    f"出典：[e-Stat公式表5-1]({PAGE})、統計ID {ID}。",
    f"元PDF：{result['official_pdf']}",
    "", f"取得HTTP：{result['download']['http_status']}、バイト数：{result['download']['bytes']}、SHA256：{result['download']['sha256']}",
    f"元ファイル：{result['download']['raw_path'] or '未取得'}",
    f"取得エラー：{result['download']['error'] or 'なし'}",
    "", "## 候補値の出現確認（PDFとExcelが同じセルを意味することを証明しない）",
    f"- 出現候補のあったPDF値：{result.get('candidate_values_present', 0)} / {result.get('candidate_expected_cells', 24)} セル",
    "- 検出した数値が別の行・列・表や見出しに属する可能性がある。候補値の一致を原セル一致・公表版一致と報告しない。",
    "- 原セルの意味論的対応（設置者の行、項目列、単位、結合セル）と2026-01-16訂正PDFとの版照合を後続作業とする。",
    "", "## 保存物と制限",
    "- JSONの比較エントリは各候補のワークシート名・セル座標・多重出現を保持する。",
    "- ソースxlsxは政府公開統計表として取得。再配布等の利用条件の独立監査は未実施。統計分析・政策効果評価は未実施。",
    "- 外部への行政照会なし。独自統計分析なし。"
]
(DOC / "C01_ESTAT_FY2024_HIGH_SCHOOL_XLSX_CANDIDATE_AUDIT_20261201.md").write_text("\n".join(report) + "\n", encoding="utf-8")
print(json.dumps({"at_jst": NOW, "original_id": ID, "http": result["download"]["http_status"],
                  "bytes": result["download"]["bytes"], "candidate": result.get("candidate_values_present", 0),
                  "error": result["download"]["error"]}, ensure_ascii=False))
if result["download"]["raw_path"] is None:
    raise SystemExit("Official 2024 high-school XLSX download failed; audit record saved for diagnosis.")
