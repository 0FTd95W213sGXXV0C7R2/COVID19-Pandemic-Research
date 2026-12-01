#!/usr/bin/env python3
"""C04: original 2025 White Paper monthly category table -> source-traceable count series.
No source workbook redistribution, no inference. Verify against original annual figures."""
import io,csv,json,hashlib
from datetime import datetime,date
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c04";D=ROOT/"docs"
sources=json.loads((M/"c04_original_official_workbook_structural_audit_20261201.json").read_text(encoding="utf-8"))["files"]
source=sources["whitepaper_2025_bankruptcy_breakdown_b1_1_61"]
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (compatible; ResearchSourceVerification/1.0)",
                        "Accept":"*/*","Referer":"https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html"})
resp=session.get(source["source"],timeout=40)
resp.raise_for_status()
b=resp.content
if hashlib.sha256(b).hexdigest()!=source["sha256"] or len(b)!=source["size_bytes"]:
    raise ValueError("Original whitepaper category workbook changed")
wb=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
ws=wb.active
if "第1-1-61図" not in str(ws["A1"].value) or ws.max_column!=37:
    raise ValueError("Unexpected White Paper original table")
labels=[str(ws.cell(row,1).value or "") for row in range(5,11)]
if len(labels)!=6 or any("人" not in label for label in labels):
    raise ValueError("Expected six official employee bands; got "+repr(labels))
def asint(v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or abs(v-round(v))>1e-8 or v<0:
        raise ValueError("Invalid category count "+repr(v))
    return int(round(v))
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
rows=[]
for col in range(2,38):
    d=ws.cell(4,col).value
    if isinstance(d,datetime):d=d.date()
    if not isinstance(d,date):raise ValueError("Header month date invalid "+repr(d))
    counts=[asint(ws.cell(row,col).value) for row in range(5,11)]
    source_coords=[ws.cell(row,col).coordinate for row in range(5,11)]
    records={"month":d.strftime("%Y-%m"),"national_bankruptcies":sum(counts),
      "unit":"companies","geography":"Japan","source":"Official 2025 White Paper Fig 1-1-61",
      "original_source_url":source["source"],"source_sha256":source["sha256"],
      "worksheet":ws.title,"date_header_cell":ws.cell(4,col).coordinate,
      "six_category_source_cells":"|".join(source_coords),
      "category_values_in_source_order":"|".join(str(v) for v in counts),
      "category_definitions_in_source_order":"|".join(labels),
      "derivation":"ARITHMETIC_SUM_OF_SIX_PUBLISHED_CATEGORY_COUNTS",
      "status":"MONTHLY_FACTS_RECONSTRUCTED__ANNUAL_CHECK_PENDING",
      "recorded_at_jst":at}
    rows.append(records)
wb.close()
expected_months=[f"{year}-{m:02d}" for year in range(2022,2025) for m in range(1,13)]
if [r["month"] for r in rows]!=expected_months:
    raise ValueError("Expected original whitepaper month axis 2022-01 to 2024-12")
annual=json.loads((M/"c04_2017_2024_annual_source_cell_transcriptions_20261201.json").read_text(encoding="utf-8"))
assert annual["annual_crosschecks"]["2024_TSR_bankruptcies"]==10006
expected_totals={2022:6428,2023:8690,2024:10006}
errors=[]
for year,value in expected_totals.items():
    observed=sum(row["national_bankruptcies"] for row in rows if row["month"].startswith(str(year)))
    if observed!=value:errors.append(f"{year} six-category monthly sum {observed} != published annual {value}")
for row in rows:row["status"]="MONTHLY_FACTS_RECONSTRUCTED__ANNUAL_VERIFIED" if not errors else "MONTHLY_FACTS_RECONSTRUCTED__ANNUAL_MISMATCH"
filename="c04_2022_2024_monthly_bankruptcy_original_cells_20261201"
with (M/(filename+".csv")).open("w",newline="",encoding="utf-8") as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
meta={
  "schema":"c04_2022_2024_whitepaper_six_band_monthly_source_reconciliation_v2",
  "recorded_at_jst":at,"source_url":source["source"],"source_sha256":source["sha256"],
  "month_count":len(rows),"yearwise_month_count":{str(y):sum(r["month"].startswith(str(y)) for r in rows) for y in expected_totals},
  "source_columns":36,"employee_size_categories":labels,
  "comparison_annual_counts":expected_totals,"all_annual_matches":not errors,
  "errors":errors,"raw_xlsx_redistributed":False,
  "method":"Explicit sum of six published employee-count categories per month; source cell coordinates and six numbers retained in CSV. Annual checksum only, NOT original source monthly total cell.",
  "source_fallback_reason":"Latest monthly bankruptcy.xlsx returned HTTP 403 on retry; primary White Paper original figure was separately fetched with pinned SHA256.",
  "statistical_analysis":False,"formal_adoption":"PENDING_SOURCE_AND_RIGHTS_GATE"
}
(M/(filename+".json")).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
 "# C04 2022～2024全国月次倒産件数：公式白書掲載の従業員規模別6分類から出典付き復元",
 "",f"記録日時（日本時間）：{at}","",
 "直接公表の中小企業庁月次Excel再アクセス時に403。代わりに2025年版中小企業白書の第1-1-61図（従業員規模別月次倒産件数）原ExcelをSHA256一致で取得。",
 "原Excelの2022-01～2024-12の36か月、各月従業員規模6分類の元セルを取得。各月6件を加算する原表整合性チェックを実施した。合計値は原Excelにある直接の月次総数セルではなく、**公表カテゴリー件数から機械的に復元した値**。",
 f"計36か月、2022・2023・2024の年次公表合計との不一致：{len(errors)}件。",
 "",
 "元の分類別6セル、月見出し・出典原URL・SHA256をCSVに保持。政府/著作者の独立した月次表の画像読取りとは異なる。",
 "数値CSV：data/metadata/c04/"+filename+".csv",
 "検証JSON：data/metadata/c04/"+filename+".json",
 "原資料：https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html",
 "",
 "注意：2022～2024のみ。2017～2021の月次系列が見つかったと主張しない。",
 "TSRの倒産とTDBの休廃業解散は別の系列。XLSX原本は第三者権利の確認前に公開GitHubへ再配布しない。推定・相関・回帰等の統計分析はしていない。"]
(D/"C04_2022_2024_MONTHLY_BANKRUPTCY_SOURCE_CELL_AUDIT_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"at":at,"months":len(rows),"annual_matches":not errors,"errors":errors},ensure_ascii=False))
if errors:raise SystemExit("Annual figures did not reconcile; inspect published category numbers")
