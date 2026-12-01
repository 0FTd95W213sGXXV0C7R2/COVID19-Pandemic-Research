#!/usr/bin/env python3
"""C04: verify/preserve official published monthly 2022-24 factual count cells."""
import io,csv,json,hashlib,re,unicodedata
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c04";D=ROOT/"docs"
sources=json.loads((M/"c04_original_official_workbook_structural_audit_20261201.json").read_text(encoding="utf-8"))["files"]
month=sources["government_monthly_202610"]
resp=requests.get(month["source"],timeout=40,headers={"User-Agent":"Mozilla/5.0 (historical source audit)"})
resp.raise_for_status()
b=resp.content
if hashlib.sha256(b).hexdigest()!=month["sha256"] or len(b)!=month["size_bytes"]:
    raise ValueError("Source drift in 2026-10 official monthly XLSX")
wb=load_workbook(io.BytesIO(b),data_only=True,read_only=True)
ws=wb.worksheets[0]
if ws["A5"].value!="年次" or "実" not in str(ws["C5"].value):
    raise ValueError("Monthly source header changed")
def norm(x):return unicodedata.normalize("NFKC",str(x)).strip() if x is not None else ""
def positive_int(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or int(x)!=x or x<0:raise ValueError("Nonintegral number "+repr(x))
    return int(x)
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
records=[];year=None;source_seen={}
for rowidx in range(16,ws.max_row+1):
    a=norm(ws.cell(rowidx,1).value);q=norm(ws.cell(rowidx,2).value)
    y=re.fullmatch(r"(\d{4})年",a)
    if y:year=int(y.group(1))
    m=re.fullmatch(r"(\d{1,2})月",q)
    if not m or year is None:continue
    mm=int(m.group(1))
    if not 1<=mm<=12:raise ValueError("Bad month")
    key=f"{year:04d}-{mm:02d}"
    if key in source_seen:raise ValueError("Duplicate month "+key)
    source_seen[key]=rowidx
    if not 2022<=year<=2024:continue
    n=positive_int(ws.cell(rowidx,3).value)
    small=positive_int(ws.cell(rowidx,5).value)
    if small>n:raise ValueError("Small enterprise count exceeds national")
    records.append({"month":key,"national_bankruptcies":n,"sme_bankruptcies":small,
           "unit":"companies","geography":"Japan","original_source_url":month["source"],
           "source_sha256":month["sha256"],"worksheet":ws.title,
           "national_cell":ws.cell(rowidx,3).coordinate,
           "sme_cell":ws.cell(rowidx,5).coordinate,
           "source_month_cell":ws.cell(rowidx,2).coordinate,
           "source_year_carried_from":str(year),
           "status":"SOURCE_CELL_TRANSCRIBED__SEMANTIC_ADOPTION_PENDING",
           "recorded_at_jst":at})
wb.close()
years={2022:6428,2023:8690,2024:10006}
errors=[]
for year,expected in years.items():
    subset=[r for r in records if r["month"].startswith(str(year))]
    observed_months=sorted(r["month"] for r in subset)
    wanted=[f"{year}-{m:02d}" for m in range(1,13)]
    if observed_months!=wanted:errors.append(f"Date coverage discrepancy {year}: {observed_months}")
    # This sum is a source-consistency checksum, not a research statistical analysis.
    if sum(r["national_bankruptcies"] for r in subset)!=expected:
        errors.append(f"Annual source total mismatch for {year}")
if len(records)!=36:errors.append(f"Expected 36 months, got {len(records)}")
annual_src=json.loads((M/"c04_2017_2024_annual_source_cell_transcriptions_20261201.json").read_text(encoding="utf-8"))
if annual_src["annual_crosschecks"]["2024_TSR_bankruptcies"]!=10006:raise ValueError("Old annual crosscheck not found")
outcsv=M/"c04_2022_2024_monthly_bankruptcy_original_cells_20261201.csv"
header=list(records[0]) if records else []
if records:
    with outcsv.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=header);writer.writeheader();writer.writerows(records)
summary={
    "schema":"c04_2022_2024_monthly_direct_source_cell_v1",
    "recorded_at_jst":at,"source":month["source"],"source_sha256":month["sha256"],
    "months":len(records),"yearwise_months":{str(y):sum(r["month"].startswith(str(y)) for r in records) for y in years},
    "source_months_observed":len(source_seen),"source_first_month":min(source_seen),"source_last_month":max(source_seen),
    "annual_official_checks":years,"year_sum_match":not errors,"errors":errors,
    "annual_source":"data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.csv",
    "license_gate":"Published individual factual numbers transcribed; no original TSR-sourced Excel redistributed",
    "statistical_analysis":False,"formal_adoption":"PENDING"}
(M/"c04_2022_2024_monthly_bankruptcy_original_cells_20261201.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
 "# C04 2022～2024全国月次企業倒産原表転記",
 "",f"記録日時（日本時間）：{at}","",
 f"出典：{month['source']}",
 "毎月公表の中小企業庁公式Excel（検証済み2026年10月版）を再取得し、初回SHA256と一致することを確認。",
 "シートの年月ヘッダー、倒産件数（国全体）C列、中小企業件数E列を原表セル座標付きで転記。",
 f"対象月数：{len(records)}。異常：{len(errors)}。",
 "2022・2023・2024年の12か月分の件数合計を同じ原表の年間値と照合。年度・暦年を混同しない。",
 "",
 "データ：data/metadata/c04/c04_2022_2024_monthly_bankruptcy_original_cells_20261201.csv",
 "検証：data/metadata/c04/c04_2022_2024_monthly_bankruptcy_original_cells_20261201.json",
 "この月次系列はTSRの負債1,000万円以上の倒産に限る。休廃業・解散とは別の調査であり、合算・比率計算を行わない。",
 "元の著作権保護されうるXLSX表そのものは公開GitHubへ複製しない。",
 "",
 "行政照会なし、独自の政策・統計分析なし。",
]
(D/"C04_2022_2024_MONTHLY_BANKRUPTCY_SOURCE_CELL_AUDIT_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"at":at,"months":len(records),"yearsum_consistent":not errors,"errors":errors,"all_source_first":min(source_seen),"all_source_last":max(source_seen)},ensure_ascii=False))
if errors:raise SystemExit("Source extraction consistency issues detected")
