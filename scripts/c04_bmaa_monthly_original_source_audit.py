#!/usr/bin/env python3
"""C04 BMAA original public XLSX provenance and historical source-cell audit.
Fetch directly linked author originals, verify exact source and dates. Do not alter
existing TSR data or publish full third-party XLSX in public repo."""
from __future__ import annotations
import csv,hashlib,io,json,re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from openpyxl import load_workbook

R=Path(__file__).resolve().parents[1]
OUT=R/"data/metadata/c04";DOCS=R/"docs"
SOURCES={
 "national_debt_band_counts":{
  "id":"1Jkf_kPS2fbN5dObwn3s2aNVh4q-1O6Lj",
  "publisher_file":"QM_111_負債規模別倒産件数.xlsx",
  "listing":"https://ri.bmaa.jp/home/tosan/datasheets"},
 "annual_calendar_counts":{
  "id":"1RdoQKOTXKIU-rQsQlk55T5wkg9w6NAms",
  "publisher_file":"QYR_000_暦年倒産件数_負債額.xlsx",
  "listing":"https://ri.bmaa.jp/home/tosan/datasheets"}
}
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (source integrity and scientific research audit)","Accept":"*/*"})
audit={"schema":"c04_bmaa_official_long_monthly_source_v1","recorded_at_jst":at,
  "publisher_listing":"https://ri.bmaa.jp/home/tosan/datasheets",
  "definition_source":"https://ri.bmaa.jp/home/tosan",
  "source_metadata":{}, "dataset_rows":[],"missing_years":[],"annual_comparison":{},
  "raw_xlsx_redistributed":False,"statistical_analysis":False,
  "adoption":"PENDING_COMPARABILITY_AND_RIGHTS"}
month_data={}
annual_details={}
for label,spec in SOURCES.items():
    fid=spec["id"]
    url="https://docs.google.com/spreadsheets/d/"+fid+"/export?format=xlsx"
    fallback="https://drive.google.com/uc?export=download&id="+fid
    record={"google_file_id":fid,"filename_as_listed":spec["publisher_file"],
      "publisher_listing":spec["listing"],"download_url":url,"http_status":None,
      "sha256":None,"bytes":None,"sheets":[],"error":None,"fallback_used":False}
    contents=None
    for target in (url,fallback):
        try:
            resp=session.get(target,timeout=35)
            record["http_status"]=resp.status_code
            resp.raise_for_status()
            if not resp.content.startswith(b"PK"):raise ValueError("not a zipped Excel file")
            contents=resp.content
            record["download_url"]=target
            record["fallback_used"]=target!=url
            break
        except Exception as ex:
            record["error"]=type(ex).__name__+": "+str(ex)[:140]
    if contents is None:
        audit["source_metadata"][label]=record
        print(json.dumps({"source":label,"status":"UNAVAILABLE","error":record["error"]},ensure_ascii=False))
        continue
    record["error"]=None
    record["bytes"]=len(contents);record["sha256"]=hashlib.sha256(contents).hexdigest()
    try:
        wb=load_workbook(io.BytesIO(contents),read_only=True,data_only=True)
        for ws in wb.worksheets:
            first=[]
            for row in ws.iter_rows(min_row=1,max_row=min(5,ws.max_row),max_col=min(12,ws.max_column),values_only=True):
                first.append([str(c)[:100] if c is not None else None for c in row])
            record["sheets"].append({"name":ws.title,"max_row":ws.max_row,"max_column":ws.max_column,"header_preview":first})
            if label=="national_debt_band_counts":
                rows=ws.iter_rows(values_only=True)
                header=next(rows)
                candidates=[]
                for row_index,row in enumerate(rows,2):
                    if len(row)<5:continue
                    v=row[2]
                    m=re.fullmatch(r"(20(?:1[7-9]|2[0-4]))(?:0[1-9]|1[0-2])",str(v).strip().replace(".0",""))
                    if not m:continue
                    yr=int(str(v)[:4]);month=int(str(v)[4:6])
                    def number(x):
                        if isinstance(x,bool):return None
                        if isinstance(x,(int,float)) and x==int(x):return int(x)
                        if isinstance(x,str):
                            z=x.replace(",","").strip()
                            if re.fullmatch(r"\d+",z):return int(z)
                        return None
                    count=number(row[3])
                    bins=[number(x) for x in row[4:11]]
                    if count is None:continue
                    entry={"year":yr,"month":month,"yearmonth":f"{yr:04d}-{month:02d}",
                        "total":count,"component_bins":bins,"source_row":row_index,"sheet":ws.title,
                        "cell_total":f"D{row_index}","source_file_sha256":record["sha256"],
                        "source_url":target}
                    candidates.append(entry)
                if len(candidates)>len(month_data):month_data={x["yearmonth"]:x for x in candidates}
        wb.close()
    except Exception as ex:
        record["error"]="Workbook inspection: "+type(ex).__name__+": "+str(ex)[:180]
    audit["source_metadata"][label]=record
    print(json.dumps({"source":label,"http":record["http_status"],"sha":record["sha256"],"sheets":[{"name":x["name"],"rows":x["max_row"],"cols":x["max_column"]} for x in record["sheets"]],"months":len(month_data),"error":record["error"]},ensure_ascii=False))

if month_data:
    month_rows=sorted(month_data.values(),key=lambda x:x["yearmonth"])
    for x in month_rows:
        a=x["component_bins"]
        x["category_sum_consistent"]=len(a)==7 and all(isinstance(y,int) for y in a) and sum(a)==x["total"]
    audit["dataset_rows"]=month_rows
    existing=json.loads((OUT/"c04_2022_2024_monthly_bankruptcy_original_cells_20261201.json").read_text(encoding="utf-8"))
    assert existing["all_annual_matches"] is True
    target_totals={2017:8405,2018:8235,2019:8383,2020:7773,2021:6030,2022:6428,2023:8690,2024:10006}
    annual_comparison={}
    for yr,annual in target_totals.items():
        rr=[x for x in month_rows if x["year"]==yr]
        got=sum(x["total"] for x in rr) if len(rr)==12 else None
        annual_comparison[str(yr)]={"months":len(rr),"bmaa_sum":got,
             "tsr_published_annual":annual,
             "difference":got-annual if got is not None else None,
             "same_series_unproven":True,
             "status":"NUMERIC_MATCH_NOT_SUFFICIENT" if got==annual else ("MISMATCH_SOURCE_DIFFERENT" if got is not None else "INCOMPLETE_SOURCE")}
    audit["annual_comparison"]=annual_comparison
    audit["month_coverage"]={"observations":len(month_rows),"first":month_rows[0]["yearmonth"],"last":month_rows[-1]["yearmonth"],
        "years":{str(yr):sum(x["year"]==yr for x in month_rows) for yr in range(2017,2025)},
        "category_sums_valid":all(x["category_sum_consistent"] for x in month_rows)}
    fields=["yearmonth","year","month","total","category_values","source_row","sheet","cell_total","source_url","source_file_sha256","category_sum_consistent","quality_status","recorded_at_jst"]
    with (OUT/"c04_bmaa_2017_2024_monthly_source_comparison_20261201.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        for x in month_rows:
            writer.writerow({"yearmonth":x["yearmonth"],"year":x["year"],"month":x["month"],"total":x["total"],
                "category_values":"|".join("" if v is None else str(v) for v in x["component_bins"]),
                "source_row":x["source_row"],"sheet":x["sheet"],"cell_total":x["cell_total"],
                "source_url":x["source_url"],"source_file_sha256":x["source_file_sha256"],
                "category_sum_consistent":x["category_sum_consistent"],
                "quality_status":"INDEPENDENT_BMAA_SERIES_NOT_JOINED_WITH_TSR","recorded_at_jst":at})
audit["recorded_at_jst"]=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
(OUT/"c04_bmaa_2017_2024_source_audit_20261201.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C04 2017～2024年企業倒産月次：企業共済協会の公開原表の検証",
"","記録日時（日本時間）："+audit["recorded_at_jst"],"",
"一次資料：https://ri.bmaa.jp/home/tosan/datasheets",
"用語・調査設計：https://ri.bmaa.jp/home/tosan",
"e-Stat指標候補：https://dashboard.e-stat.go.jp/timeSeriesResult?indicatorCode=0701060100000010010","",
"## 取得できた原本"]
for k,v in audit["source_metadata"].items():
    report.extend(["- "+k+": HTTP "+str(v["http_status"])+", bytes "+str(v["bytes"])+", SHA256 "+str(v["sha256"])+", error "+str(v["error"])])
report.extend(["","## 期間と出典照合",
"対象月次観測数："+str(len(audit["dataset_rows"])),
"年別件数比較（TSRの年次表との**別系列比較**。同一性は確定しない）："])
for yr,v in audit.get("annual_comparison",{}).items():
    report.append("- "+yr+": "+str(v["months"])+"か月、企業共済協会 "+str(v["bmaa_sum"])+"件、TSR年次 "+str(v["tsr_published_annual"])+"件、判定 "+v["status"])
report.extend(["",
"企業共済協会はTSRデータ由来だが独自の倒産定義・負債規模分類・月次集計条件がある。2017～2021年の空欄をこの系列で埋めることは、同値性が証明されるまで禁止。通常の年間対月次の換算も禁止。",
"休廃業・解散の月次原表はこのデータシートとは別であり、見つかったとは主張しない。",
"閲覧・取得した元Excelは公開リポジトリに複製せず、原本URL・SHA256・構造・確認用の小規模数値事実の台帳だけを残す。",
"統計分析・因果推定なし、行政機関への照会なし。","",
"詳細：data/metadata/c04/c04_bmaa_2017_2024_source_audit_20261201.json",
"照合表：data/metadata/c04/c04_bmaa_2017_2024_monthly_source_comparison_20261201.csv（取得成功時のみ）",""])
(DOCS/"C04_BMAA_2017_2024_SOURCE_AND_COMPARABILITY_20261201.md").write_text("\n".join(report),encoding="utf-8")
