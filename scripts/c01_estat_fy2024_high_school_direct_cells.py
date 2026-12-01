#!/usr/bin/env python3
"""C01 e-Stat FY2024 high-school 5-1-1 source-cell reconciliation with row and column labels."""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
DOC=ROOT/"docs"
SRC=META/"c01_fy2024_high_school_estat51_original_xlsx_candidate_audit_20261201.json"
PDF=META/"c01_fy2024_high_school_absence_original_pdf_cell_audit_20261201.csv"
OUT=META/"c01_fy2024_high_school_estat51_direct_source_cell_reconciliation_20261201.json"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
audit=json.loads(SRC.read_text(encoding="utf-8"))
path=ROOT/audit["download"]["raw_path"]
if hashlib.sha256(path.read_bytes()).hexdigest()!=audit["download"]["sha256"]:
    raise RuntimeError("Original source SHA256 mismatch")
book=load_workbook(path,read_only=True,data_only=True)
sheets=book.worksheets
if len(sheets)!=1:
    raise RuntimeError(f"Expected one numeric workbook sheet, got {len(sheets)}")
sheet=sheets[0]
expected={}
with PDF.open(encoding="utf-8",newline="") as file:
    for r in csv.DictReader(file):
        if r["fiscal_year"]=="2024" and r["school_type"]=="high_school":
            expected[r["establishment"]]=r
assert set(expected)=={"national","public","private","all"}
fields={
 "enrolled":"在籍生徒数",
 "sickness":"病気",
 "economic":"経済的理由",
 "nonattendance":"不登校",
 "other":"その他",
 "long_term_total":"計",
}
# Obtain column locations by labels on the same physical header row; a single
# numeric equality in an unrelated worksheet is NEVER an eligible match.
headers={}
header_row=None
for row in sheet.iter_rows():
    values={str(c.value).strip():c.column for c in row if isinstance(c.value,str)}
    if all(name in values for name in fields.values()):
        if header_row is not None: raise RuntimeError("Ambiguous duplicate label header rows")
        header_row=row[0].row
        headers={field:{"column":values[name],"header_cell":sheet.cell(row[0].row,values[name]).coordinate,
                        "source_header":name} for field,name in fields.items()}
if header_row is None:
    raise RuntimeError("Could not locate complete header set on one line")
owner_labels={"national":"国立","public":"公立","private":"私立"}
owner_rows={}
for row in sheet.iter_rows(min_row=header_row+1):
    a=str(row[0].value or "").replace(" ","").replace("　","")
    b=str(row[1].value or "").replace(" ","").replace("　","") if len(row)>1 else ""
    c=str(row[2].value or "") if len(row)>2 else ""
    if "人数" not in b or "人" not in c:continue
    group=None
    for key,term in owner_labels.items():
        if a==term:
            group=key
            break
    if group is None and ("計" in a or "合計" in a):
        group="all"
    if group:
        if group in owner_rows:raise RuntimeError(f"Duplicate ownership headcount rows: {group}")
        owner_rows[group]={"row":row[0].row,"label":a,"count_label":b,"unit":c}
missing=set(expected)-set(owner_rows)
if missing:
    raise RuntimeError(f"Missing semantic ownership row labels: {sorted(missing)}; candidates: "+
                       str([[(str(x.value)[:15] if x.value is not None else "") for x in list(row)[:3]]
                            for row in sheet.iter_rows(min_row=header_row+1,max_col=3) if row[1].value=="人数"]))
result={"schema":"c01_estat_fy2024_high_school_5_1_1_semantic_source_cell_reconciliation_v1",
        "recorded_at_jst":NOW,"statInfId":audit["statInfId"],"official_download":audit["official_download"],
        "official_pdf":expected["all"]["source_pdf_url"],"original_sha256":audit["download"]["sha256"],
        "original_raw_path":str(path.relative_to(ROOT)), "sheet":sheet.title,
        "source_header_row":header_row,"source_columns":headers,"ownership_rows":owner_rows,
        "comparisons":[],"statistical_analysis":False}
mismatch=[]
for owner in ("national","public","private","all"):
    for field in fields:
        row=owner_rows[owner]["row"]
        col=headers[field]["column"]
        cell=sheet.cell(row,col)
        val=cell.value
        pdf_value=int(expected[owner][field])
        # Explicitly reject a fractional, percentage or textual formatted cell.
        if isinstance(val,bool) or not isinstance(val,(int,float)) or int(val)!=val:
            exact=False
        else:
            exact=int(val)==pdf_value
        if not exact: mismatch.append(f"{owner}.{field}: {cell.coordinate}={val!r}, PDF={pdf_value}")
        result["comparisons"].append({"ownership":owner,"field":field,"excel_cell":cell.coordinate,
                        "excel_value":val,"pdf_value":pdf_value,"header_cell":headers[field]["header_cell"],
                        "row_label":owner_rows[owner]["label"],"same_value":bool(exact)})
book.close()
result["verified_count"]=len(result["comparisons"])-len(mismatch)
result["expected_count"]=len(result["comparisons"])
result["mismatches"]=mismatch
result["pdf_excel_semantic_original_cells_match"]=not mismatch and len(result["comparisons"])==24
result["analysis_adoption"]="SOURCE_PDF_AND_ESTAT_CELLS_MATCH__HISTORICAL_VERSION_AND_DEFINITION_GATE_HOLD" if result["pdf_excel_semantic_original_cells_match"] else "HOLD_PDF_ESTAT_MISMATCH"
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
 "# C01：2024年度高校・e-Stat 5-1-1原Excelと文科省修正版PDFの直接セル照合",
 "", f"記録日時（日本時間）：{NOW}", "",
 f"- e-Stat元表：https://www.e-stat.go.jp/stat-search/files?stat_infid={audit['statInfId']}",
 f"- 文科省改訂PDF：{expected['all']['source_pdf_url']}",
 f"- Excel原本SHA256：`{audit['download']['sha256']}`",
 f"- 原Excelシート：`{sheet.title}`、見出し行：{header_row}",
 "", "| 設置者 | 行・人数 | 在籍 | 病気 | 経済的理由 | 不登校 | その他 | 理由別長期欠席総数 |",
 "|---|---|---|---|---|---|---|---|"]
for owner in ("national","public","private","all"):
    subset={x["field"]:x for x in result["comparisons"] if x["ownership"]==owner}
    report.append("| "+owner+" | "+str(owner_rows[owner]["row"])+"・"+owner_rows[owner]["label"]+" | "+" | ".join(
        f"`{subset[field]['excel_cell']}` {subset[field]['excel_value']:,}" if isinstance(subset[field]["excel_value"],(int,float))
        else str(subset[field]["excel_value"]) for field in fields)+" |")
report += [
 "", f"**直接照合：{result['verified_count']} / {result['expected_count']}セル一致**。",
 f"不一致：{len(mismatch)}件。",
 *[f"- {x}" for x in mismatch],
 "", "見出し行の6列と、設置者名・「人数」「（人）」の行を同時に確認して突合。単なる同値検索を直接照合とは扱わない。",
 "この表の値の整合性は、2017～2024年度の年度横断系列やその他のe-Stat表（表5-1-2等）の改訂一致を証明しない。",
 "分析の採用は保留。独自統計分析・行政照会なし。",
 f"JSON：`{OUT.relative_to(ROOT)}`"
]
(DOC/"C01_ESTAT_FY2024_HIGH_SCHOOL_PDF_EXCEL_DIRECT_CELL_RECONCILIATION_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"timestamp":NOW,"verified":result["verified_count"],"total":result["expected_count"],
                  "mismatches":mismatch},ensure_ascii=False))
if mismatch:raise SystemExit("e-Stat and PDF 2024 high-school 5-1-1 mismatch; see audit artifact")
