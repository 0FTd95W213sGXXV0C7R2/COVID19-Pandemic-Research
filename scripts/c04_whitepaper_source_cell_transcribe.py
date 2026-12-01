#!/usr/bin/env python3
"""C04 transcribe historical factual annual counts with original Excel cell coordinates."""
import io,csv,json,hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
import requests

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c04";DOCS=ROOT/"docs"
M=json.loads((META/"c04_original_official_workbook_structural_audit_20261201.json").read_text(encoding="utf-8"))["files"]
KEYS=["whitepaper_2025_bankruptcy_b1_1_60","whitepaper_2025_closure_b1_1_62","government_monthly_202610"]
S=requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0 (Research provenance verification)"})
books={}
for key in KEYS:
    entry=M[key]
    response=S.get(entry["source"],timeout=40)
    response.raise_for_status()
    b=response.content
    sha=hashlib.sha256(b).hexdigest()
    if sha!=entry["sha256"] or len(b)!=entry["size_bytes"]:
        raise ValueError("Pinned source changed or invalid: "+key)
    books[key]=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
def rounded_integer(value):
    if isinstance(value,bool) or not isinstance(value,(int,float)):
        raise ValueError("Not a number: "+repr(value))
    n=round(value)
    if abs(value-n)>1e-6:raise ValueError("Not integral: "+repr(value))
    if n<0:raise ValueError("Negative count")
    return int(n)
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
bws=books[KEYS[0]].active
cws=books[KEYS[1]].active
assert str(bws["A3"].value).strip()=="年" and str(bws["A4"].value).strip()=="件数"
assert str(cws["A3"].value).strip()=="年" and str(cws["A4"].value).strip()=="合計"
assert bws.max_column==36 and cws.max_column==10
entries=[]
for year in range(2017,2025):
    bcol=year-1990+2
    ccol=year-2016+2
    b_label=str(bws.cell(3,bcol).value).strip()
    c_label=str(cws.cell(3,ccol).value).strip()
    if b_label!=str(year%100).zfill(2) or c_label!=str(year):
        raise ValueError("Year header mapping mismatch "+str(year)+" "+b_label+" "+c_label)
    for concept,worksheet,col,definition,provenance in [
      ("corporate_bankruptcy",bws,bcol,"TSR bankruptcies >=10M JPY liabilities; whitepaper figure 1-1-60",KEYS[0]),
      ("closure_dissolution",cws,ccol,"TDB cessation/dissolution distinct from insolvency; whitepaper figure 1-1-62",KEYS[1])
    ]:
        cell=worksheet.cell(4,col)
        entries.append({"year":year,"concept":concept,"count":rounded_integer(cell.value),
          "unit":"companies","region":"Japan","period_type":"calendar_year",
          "source":M[provenance]["source"],"source_sha256":M[provenance]["sha256"],
          "source_sheet":worksheet.title,"source_cell":cell.coordinate,
          "header_cell":worksheet.cell(3,col).coordinate,
          "definition":definition,"status":"PUBLISHED_NUMBER_TRANSCRIBED__NOT_CAUSAL_ADOPTED",
          "recorded_at_jst":at})
monthly_ws=books[KEYS[2]].worksheets[0]
preview_indices=list(range(1,17))+list(range(30,35))+list(range(60,65))+list(range(80,87))
preview=[]
for index in preview_indices:
    if index>monthly_ws.max_row:continue
    values=[monthly_ws.cell(index,c).value for c in range(1,12)]
    preview.append({"row":index,"cells":{monthly_ws.cell(index,c).coordinate:str(v)[:90] for c,v in enumerate(values,1) if v is not None}})
monthly_name=monthly_ws.title
monthly_nrows=monthly_ws.max_row
monthly_ncols=monthly_ws.max_column
for wb in books.values():wb.close()
if len(entries)!=16:raise ValueError("Expected 8 years x 2 counts")
counts={str(x["year"])+"-"+x["concept"]:x["count"] for x in entries}
if counts["2024-corporate_bankruptcy"]!=10006 or counts["2021-corporate_bankruptcy"]!=6030 or counts["2024-closure_dissolution"]!=69019:
    raise ValueError("Published narrative validation failed")
outcsv=META/"c04_2017_2024_annual_source_cell_transcriptions_20261201.csv"
fields=list(entries[0].keys())
with outcsv.open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(entries)
manifest={
 "schema":"c04_2017_2024_whitepaper_annual_original_cell_reconciliation_v1",
 "recorded_at_jst":at,"separate_series":2,"years":8,"transcribed_cells":16,
 "original_binary_hashes_matched":True,"source_originals_persisted_in_repo":False,
 "monthly_workbook_layout_probe":{"source":M[KEYS[2]]["source"],
       "sha256":M[KEYS[2]]["sha256"],"sheet":monthly_name,
       "rows":monthly_nrows,"columns":monthly_ncols,"selected_rows":preview},
 "annual_crosschecks":{"2024_TSR_bankruptcies":10006,"2021_TSR_bankruptcies":6030,"2024_TDB_closures":69019},
 "interpretation":"Original whitepaper annual counts transcribed with source coordinates. Bankruptcy and closures separate. 2017-2024 are calendar years. XLSX originals not redistributed pending third-party rights.",
 "status":"ANNUAL_RAW_FACTUAL_COUNTS_TRANSCRIBED__ADOPTION_GATE_PENDING",
 "statistical_analysis":False}
(META/"c04_2017_2024_annual_source_cell_transcriptions_20261201.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
"# C04：年次倒産・休廃業解散（2017～2024）原表の座標付き転記",
"",f"記録日時（日本時間）：{at}","",
"中小企業庁2025年版中小企業白書のExcel原表2件を再取得し、前回確認済みSHA256と一致。年ヘッダーと各公表件数のセル座標を確認した。",
"",
"- TSR倒産：第1-1-60図、2017～2024暦年8セル。負債1,000万円以上。",
"- 帝国データバンク休廃業・解散：第1-1-62図、2017～2024暦年8セル。",
"- 16セルの転記CSV：data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.csv",
"- 倒産と休廃業・解散は異なる母集団、単純に合算・率計算しない。",
"- 元のExcelファイルは第三者の権利が未確定のため公開GitHubへ再配布せず、公式URLとSHA256を保存。",
"",
"## 出典に記載された数字との一致",
"- 2024年企業倒産10,006件、2021年企業倒産6,030件、2024年休廃業・解散69,019件。",
"- 2017～2024は暦年であり、年度の系列へは変換しない。",
"",
"## 月次表",
"- 2026年10月版の中小企業庁「倒産の状況」ExcelもSHA256一致で再取得。見出しと各行の確認用部分プレビューをJSONに記録。",
"- 数値セルの本格的な月次対応はこのレイアウト確定後に行う。",
"",
"一次公表元：https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html",
"詳細：data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.json",
"行政への照会なし・統計分析なし。"]
(DOCS/"C04_2017_2024_ANNUAL_SOURCE_CELL_TRANSCRIPTION_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":at,"records":len(entries),"2024_bankruptcy":counts["2024-corporate_bankruptcy"],"monthly_layout_rows":len(preview)},ensure_ascii=False))
