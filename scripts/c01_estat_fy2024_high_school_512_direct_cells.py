#!/usr/bin/env python3
"""Direct official FY2024 high-school 5-1-2 source cells; disallow percent columns."""
import csv,hashlib,json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
audit=json.loads((META/"c01_fy2024_high_school_estat512_original_xlsx_candidate_audit_20261201.json").read_text())
raw=ROOT/audit["raw_path"]
assert hashlib.sha256(raw.read_bytes()).hexdigest()==audit["sha256"]
with (META/"c01_fy2024_high_school_absence_original_pdf_cell_audit_20261201.csv").open(newline="",encoding="utf-8") as f:
    expected={r["establishment"]:r for r in csv.DictReader(f)}
assert set(expected)=={"national","public","private","all"}
wb=load_workbook(raw,read_only=True,data_only=True)
if len(wb.worksheets)!=1:raise RuntimeError("ambiguous workbook")
sh=wb.worksheets[0]
labels={"national":"国立","public":"公立","private":"私立","all":"計"}
owners={}
for row in range(7,sh.max_row+1):
    if sh.cell(row,2).value!="全・定合計":continue
    val=sh.cell(row,3).value
    for k,v in labels.items():
        if val==v:
            if k in owners:raise RuntimeError("duplicate 5-1-2 owner within '全・定合計'")
            owners[k]=row
if set(owners)!=set(labels):raise RuntimeError(f"Missing source owner rows: {owners}")
cols={"nonattendance_30_49":4,"nonattendance_50_89":6,"nonattendance_90plus_attendance_11plus":8,
      "nonattendance_90plus_attendance_1_10":10,"nonattendance_90plus_attendance_0":12,"nonattendance":14}
label_parts={"nonattendance_30_49":"30～49","nonattendance_50_89":"50～89",
             "nonattendance_90plus_attendance_11plus":"90日以上","nonattendance_90plus_attendance_1_10":"１～10",
             "nonattendance_90plus_attendance_0":"0日の者","nonattendance":"不登校生徒数"}
for field,col in cols.items():
    h=sh.cell(5,col).value
    u=sh.cell(6,col).value
    if label_parts[field] not in str(h) or u!="（人）":
        raise RuntimeError(f"Wrong column header/unit {field}: {h!r}, {u!r}")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
result={"schema":"c01_fy2024_high_school_estat512_direct_labeled_source_cells_v1",
        "recorded_at_jst":now,"statInfId":"000040366368",
        "source_page":audit["source_page"],"official_pdf":expected["all"]["source_pdf_url"],
        "source_sha256":audit["sha256"],"sheet":sh.title,"rows":owners,"column_indices":cols,
        "records":[],"errors":[],"statistical_analysis":False}
for owner in labels:
    row=owners[owner]
    for field,col in cols.items():
        cell=sh.cell(row,col)
        v=cell.value
        pdf=int(expected[owner][field])
        exact=not isinstance(v,bool) and isinstance(v,(int,float)) and int(v)==v and int(v)==pdf
        result["records"].append({"school_ownership":owner,"row_context":"全・定合計",
                                  "row_label":labels[owner],"field":field,
                                  "source_cell":cell.coordinate,"excel_value":v,"pdf_value":pdf,
                                  "match":bool(exact)})
        if not exact:result["errors"].append(f"{owner}/{field}={v!r}, expected {pdf}")
wb.close()
result["verified"]=len(result["records"])-len(result["errors"])
result["expected"]=len(result["records"])
result["source_cells_verified"]=result["verified"]==24 and not result["errors"]
result["adoption"]="SOURCE_PDF_ESTAT_5_1_2_MATCH__HISTORICAL_DEFINITIONS_PENDING" if result["source_cells_verified"] else "HOLD_MISMATCH"
p=META/"c01_fy2024_high_school_estat512_direct_pdf_excel_reconciliation_20261201.json"
p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2024年度 高校欠席期間別5区分：e-Stat 5-1-2と文科省PDFの直接照合","",
       "記録日時（日本時間）："+now,"",
       "e-Stat公式表："+audit["source_page"],"元Excel SHA256："+audit["sha256"],"",
       "「全・定合計」の国立・公立・私立・計の4行を選び、欠席期間別の人数列（D/F/H/J/L列）と不登校総数（N列）について、印刷見出し・（人）単位を照合。割合（％）列は比較しない。","",
       "| 区分 | 原Excel行 | 30～49日 | 50～89日 | 90日以上・出席11日以上 | 90日以上・出席1～10日 | 90日以上・出席0日 | 不登校計 |",
       "|---|---:|---:|---:|---:|---:|---:|---:|"]
for owner in labels:
    group=[x for x in result["records"] if x["school_ownership"]==owner]
    lines.append("| "+labels[owner]+" | "+str(owners[owner])+" | "+" | ".join(str(x["excel_value"]) for x in group)+" |")
lines+=["",f"直接照合：**{result['verified']}/{result['expected']}セル一致**。不一致：{result['errors']}。",
        "本体PDF改訂版との該当セルの整合のみ確認。過年度定義とその他のe-Stat表の改訂一致は別途監査。統計分析・行政照会なし。",
        "JSON：`"+str(p.relative_to(ROOT))+"`"]
(DOC/"C01_ESTAT_FY2024_HIGH_SCHOOL_512_DIRECT_CELL_RECONCILIATION_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded":now,"verified":result["verified"],"total":result["expected"],"errors":result["errors"]},ensure_ascii=False))
if result["errors"]:raise SystemExit("Direct 5-1-2 source cells not reconciled")
