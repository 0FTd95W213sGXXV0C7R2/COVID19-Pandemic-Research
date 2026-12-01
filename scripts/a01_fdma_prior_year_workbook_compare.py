#!/usr/bin/env python3
"""Audit 2024/25 FDMA weekly PDFs' previous-year *difficulty* counts
against the preserved FDMA original workbook's 2023/24 current-year sheet.
This does NOT establish 2023 dispatch-denominator provenance or a valid rate.
"""
from __future__ import annotations
import csv
import hashlib
import json
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from build_fdma_weekly_long import get_weeks
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/raw/fdma/emergency_transport/coronavirus_data.xlsx"
MANIFEST=ROOT/"data/metadata/fdma/emergency_transport/manifest.json"
PROV=ROOT/"data/provisional/fdma"
META=ROOT/"data/metadata/a01"
DOCS=ROOT/"docs"
STEM="fdma_2024fy_previous_year_difficulty_workbook_reconciliation_20261201"
HEAD=["week_start","week_end","prefecture","fire_department","difficulty_current","difficulty_previous_week","difficulty_previous_year","dispatch_current","dispatch_previous_week","dispatch_previous_year","source_pdf_url","record_status"]
FIELDS=["week_start","matched_2023_week_start","row_number","prefecture_pdf","prefecture_workbook","department_name_pdf_unapproved","department_name_workbook","pdf_previous_year_difficulty","official_workbook_current_difficulty","workbook_cell","comparison_status"]
def jst():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def collect_pdf_text_csv():
    by_week=defaultdict(list)
    for path in sorted(PROV.glob("a01_*.csv")):
        with path.open(newline="",encoding="utf-8-sig") as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=HEAD:continue
            for row in reader:
                if "2024-04-08"<=row["week_start"]<="2025-03-24":
                    by_week[row["week_start"]].append(row)
    expected=[(date(2024,4,8)+timedelta(weeks=i)).isoformat() for i in range(51)]
    if sorted(by_week)!=expected or any(len(by_week[w])!=52 for w in expected):
        raise ValueError("Provisional PDF dataset must cover 51 weeks x 52 ordered departments exactly")
    return expected,by_week
def main():
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    original_sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    if original_sha!=manifest["source"]["sha256"]:
        raise ValueError("FDMA original XLSX SHA256 differs from original manifest")
    wb=load_workbook(SOURCE,data_only=False,read_only=False)
    ws=wb["搬送困難事案（今回）"]
    year_weeks={w["start"]:w["column"] for w in get_weeks(ws)}
    expected,rows=collect_pdf_text_csv()
    checked=[]
    count=Counter()
    for current in expected:
        prior_date=date.fromisoformat(current)-timedelta(days=364)
        if prior_date not in year_weeks:
            raise ValueError("Official workbook lacks prior year date "+str(prior_date))
        col=year_weeks[prior_date]
        for offset,pdf in enumerate(rows[current]):
            excel_row=offset+6
            original=ws.cell(excel_row,col).value
            prefecture=ws.cell(excel_row,2).value
            if prefecture in (None,""):
                rg=next((x for x in ws.merged_cells.ranges if x.min_col==2 and x.max_col==2 and x.min_row<=excel_row<=x.max_row),None)
                if rg is not None: prefecture=ws.cell(rg.min_row,2).value
            hq=ws.cell(excel_row,3).value
            if original is None:
                status="OFFICIAL_WORKBOOK_BLANK"
                original_text=""
            elif not isinstance(original,(int,float)) or isinstance(original,bool) or original<0 or int(original)!=original:
                status="WORKBOOK_INVALID_VALUE"
                original_text=str(original)
            elif pdf["prefecture"]!=str(prefecture):
                status="PREFECTURE_ALIGNMENT_MISMATCH"
                original_text=str(int(original))
            elif not pdf["difficulty_previous_year"].isdigit():
                status="PDF_TEXT_INVALID_NUMERIC"
                original_text=str(int(original))
            else:
                original_text=str(int(original))
                status="MATCH" if int(pdf["difficulty_previous_year"])==int(original) else "VALUE_DIFFERENCE_CANDIDATE"
            count[status]+=1
            checked.append({
                "week_start":current,"matched_2023_week_start":prior_date.isoformat(),
                "row_number":offset+1,"prefecture_pdf":pdf["prefecture"],
                "prefecture_workbook":str(prefecture or ""),
                "department_name_pdf_unapproved":pdf["fire_department"],
                "department_name_workbook":str(hq or ""),
                "pdf_previous_year_difficulty":pdf["difficulty_previous_year"],
                "official_workbook_current_difficulty":original_text,
                "workbook_cell":ws.cell(excel_row,col).coordinate,
                "comparison_status":status
            })
    if len(checked)!=2652: raise ValueError("Expected 2,652 checks")
    with (META/(STEM+".csv")).open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(checked)
    exceptions=[r for r in checked if r["comparison_status"]!="MATCH"]
    output={
      "schema":"a01_fdma_2024fy_prev_year_difficulty_source_reconciliation_v1",
      "recorded_at_jst":jst(),"source_workbook_sha256":original_sha,
      "matched_weeks":51,"rows_per_week":52,"comparisons":len(checked),
      "counts":dict(count),"exceptions":len(exceptions),
      "week_pair_offset_days":364,
      "compared_series":"2024/25 PDF difficulty_previous_year against official XLSX 搬送困難事案（今回） from 2023/24",
      "not_compared_series":"2024/25 PDF dispatch_previous_year: the official 4-sheet workbook contains no dispatch counts",
      "rate_computed":False,"formal_adoption":0,
      "limitations":"A matching 2023 difficulty count verifies numeric provenance for historical comparison; it does not verify historical dispatch count provenance, 2024 form continuity, interpretation as rate, initial-publication errata, or human visual approval."
    }
    (META/(STEM+".json")).write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    md=[
      "# A01：2024年度PDFの前年同期・搬送困難事案件数の原表出典照合","",
      "記録日時（日本時間）："+output["recorded_at_jst"],"",
      "2024/25の51週、52本部それぞれの「前年同期・搬送困難事案件数」を、消防庁公式2020～2025年Excel原本の「搬送困難事案（今回）」シートの364日前の当該本部数値と直接照合。",
      "Excel原本SHA256を既存の取得マニフェストで確認。Excelの行・都道府県・週見出しに対応するセル座標を全比較行で保存。",
      "",
      "## 結果",
      f"- 比較：{len(checked)}件、内訳：{json.dumps(dict(count),ensure_ascii=False)}",
      f"- 例外候補：{len(exceptions)}件。個別詳細は同名CSV。",
      "- **対象は搬送困難事案件数のみ**。Excelには救急出動件数が収録されていないため、PDF「前年同期・救急出動件数」の2023年度原本出典は今回確認していない。",
      "",
      "## 限界",
      "一致は前年同期の困難事案件数の数値的な原表紐付けのみを支持する。2024年様式変更前後の定義・観測対象や数値改訂履歴の完全な同質性を立証しない。",
      "2024年4月4日の通知にある別記様式のファイル本体も未取得であり、救急出動件数を分母として扱う判断を行わない。",
      "候補名の相違は未承認のOCR名称が含まれるため、名称文字列で無理に結合せず52本部の原本行順・都道府県を確認する。",
      "**正式採用0件、統計分析停止、human_visual_verified=false、review_decision=PENDING**。原表・暫定CSV・レビューキューを変更しない。",
      "",
      "一次資料：https://www.fdma.go.jp/disaster/coronavirus/items/coronavirus_data.xlsx",
      "照合対象PDFの出典URL：data/metadata/a01/fdma_2024fy_pdf_version_coverage_20261201.csv",
      ""];
    if exceptions:
        md.extend(["## 例外候補（先頭20件）"]+[f"- {r['week_start']} 行{r['row_number']} {r['comparison_status']}: PDF {r['pdf_previous_year_difficulty']}, Excel {r['official_workbook_current_difficulty']} {r['workbook_cell']}" for r in exceptions[:20]])
    (DOCS/"A01_FDMA_2024FY_PREVIOUS_YEAR_DIFFICULTY_WORKBOOK_RECONCILIATION_20261201.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    print(json.dumps({"recorded_at_jst":output["recorded_at_jst"],"counts":dict(count),"exceptions":len(exceptions)},ensure_ascii=False))
    if exceptions:raise SystemExit("Historical difficulty comparison has exceptions; review CSV")
if __name__=="__main__":main()
