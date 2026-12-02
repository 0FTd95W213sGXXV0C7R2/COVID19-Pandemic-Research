#!/usr/bin/env python3
"""Archive FY2020-22 e-Stat reason-by-long-absence original XLSX.
Expose exact published aggregated cells and source notes for a future valid
bridge bound, without silently equating COVID avoidance + other to bridge.
"""
import csv
import hashlib
import json
import re
import time
import unicodedata
import zipfile
from datetime import datetime
from io import BytesIO
from pathlib import Path
from zoneinfo import ZoneInfo
import openpyxl
import requests
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/estat_2020_2022_reason_4_1_1"
RAW.mkdir(parents=True,exist_ok=True)
OUT=M/"c01_fy2020_2022_reason_original_4_1_1_source_cells_20261202.json"
CELLS=M/"c01_fy2020_2022_reason_original_4_1_1_source_cells_20261202.csv"
DOC=ROOT/"docs/C01_FY2020_2022_ESTAT_REASON_TABLE_4_1_1_ORIGINAL_SOURCE_CELLS_20261202.md"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
SOURCE=[
 (2020,"000032126098","000001158557","000001158558","000001158562"),
 (2021,"000032250568","000001171046","000001171047","000001171051"),
 (2022,"000040108345","000001210480","000001210481","000001210485")]
Q=[];ERROR=[];BOOKS=[];ROWS=[]
def qa(ok,text):
 Q.append({"name":text,"passed":bool(ok)})
 if not ok:ERROR.append(text)
def norm(v):
 return unicodedata.normalize("NFKC",str(v or "")).strip()
def fetch(url):
 last=None
 for t in range(2):
  try:
   r=requests.get(url,timeout=(12,30),headers={"User-Agent":"Mozilla/5.0 C01 census source verification"})
   r.raise_for_status()
   if len(r.content)<2000 or len(r.content)>10_000_000:raise ValueError("source size not reasonable OOXML")
   return r.content
  except Exception as ex:
   last=ex
   if t==0:time.sleep(1)
 raise last
baseline=M/"c01_fy2020_2022_absence_period_original_tables_bridge_search_20261202.json"
qa(baseline.is_file(),"prior 2020-22 duration source audit exists")
if baseline.is_file():
 b=json.loads(baseline.read_text(encoding="utf-8"))
 qa(b.get("passed") and len(b.get("originals",[]))==3,"previous 2020-22 duration original source 3/3 successful")
for year,ident,a,b,c in SOURCE:
 url="https://www.e-stat.go.jp/stat-search/file-download?statInfId="+ident+"&fileKind=0"
 listing=("https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0&"
  "toukei=00400304&tstat=000001112655&tclass1="+a+"&tclass2="+b+"&tclass3="+c+
  "&result_page=1&tclass4val=0&stat_infid="+ident)
 try:
  content=fetch(url)
  qa(content[:2]==b"PK",str(year)+" original OOXML signature")
  with zipfile.ZipFile(BytesIO(content)) as arc:
   qa(arc.testzip() is None,str(year)+" original ZIP CRC")
   qa("xl/workbook.xml" in arc.namelist(),str(year)+" workbook XML")
  book=openpyxl.load_workbook(BytesIO(content),read_only=True,data_only=True)
  source=RAW/("FY"+str(year)+"_reason_4-1-1_original_"+ident+".xlsx")
  source.write_bytes(content)
  sha=hashlib.sha256(content).hexdigest()
  qa(hashlib.sha256(source.read_bytes()).hexdigest()==sha,str(year)+" archived original SHA256")
  summary=[];tokens=[];row_count=0
  for ws in book.worksheets:
   if ws.max_row>2500 or ws.max_column>160:raise ValueError("source worksheet dimensions unsupported")
   examined=[];sample=[]
   for line in ws.iter_rows():
    cells=[]
    for cell in line:
     if cell.value is None:continue
     if isinstance(cell.value,str):
      content_val=norm(cell.value)
      tokens.append(content_val)
     else:
      content_val=str(cell.value)
     if not content_val:continue
     if cell.row<=52 and cell.column<=34:
      if len(ROWS)<3500:
       ROWS.append({"fiscal_year":year,"sheet":ws.title,"row":cell.row,"cell":cell.coordinate,
        "raw_value":content_val[:300],"cell_data_type":cell.data_type,
        "source_status":"OFFICIAL_PUBLIC_AGGREGATE_DO_NOT_IMPUTE"})
       row_count+=1
      cells.append({"cell":cell.coordinate,"value":content_val[:150]})
    if cells and len(examined)<55:examined.append({"source_row":line[0].row,"original_cells":cells[:28]})
   summary.append({"worksheet":ws.title,"rows":ws.max_row,"columns":ws.max_column,"top_original_rows":examined[:55]})
  alltext=" ".join(tokens)
  qa("不登校" in alltext and "その他" in alltext,f"{year} official original reason names include nonattendance and other")
  qa("新型コロナ" in alltext or "感染回避" in alltext,
     f"{year} official original reason category separately includes COVID avoidance")
  BOOKS.append({"fiscal_year":year,"statInfId":ident,"official_source_url":url,
    "official_listing_url":listing,"SHA256":sha,"archive":str(source.relative_to(ROOT)),
    "original_size":len(content),"worksheets":summary,
    "official_covid_reason_label_present":"新型コロナ" in alltext or "感染回避" in alltext,
    "bridge_joint_A_S_count":"NOT_VERIFIED_BY_REASON_MARGINALS",
    "source_evidence_grade":"ORIGINAL_SHA256_AND_PUBLIC_REASON_COUNTS"})
  book.close()
 except Exception as ex:
  ERROR.append(str(year)+" "+type(ex).__name__+" "+str(ex)[:350])
qa(len(BOOKS)==3,"all three original published COVID-era reason tables verified")
qa(len({z["SHA256"] for z in BOOKS})==3,"three independent original source hashes")
if ROWS:
 with CELLS.open("w",encoding="utf-8-sig",newline="") as f:
  wr=csv.DictWriter(f,fieldnames=list(ROWS[0]));wr.writeheader();wr.writerows(ROWS)
status="PASS_FY2020_2022_THREE_ORIGINAL_REASON_XLSX__BRIDGE_ESTIMATE_HOLD" if not ERROR else "FAIL_OFFICIAL_SOURCE_VERIFICATION"
obj={"recorded_at_jst":JST,"status":status,"passed":not ERROR,"checks":len(Q),"errors":ERROR,
 "original_workbooks":BOOKS,"original_cells_recorded":len(ROWS),
 "technical_limit":"Source row cells retained without labeling aggregate values as adjusted absence-only counts",
 "COVID_other_marginals_as_exact_bridge":"PROHIBITED",
 "derive_bridge_upper_bound":"ONLY_AFTER_VERIFYING_2020_2022_SURVEY_RULE_AND_REASON_COUNTS",
 "year_to_year_absence_adjustment":"HOLD"}
OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01：2020～2022年度e-Stat理由別長期欠席集計・原Excel（4-1-1）","",
"記録日時（JST）："+JST,"結果："+status,"QA："+str(len(Q))+"件、エラー："+str(len(ERROR))+"件。","",
"対象：小・中学校（国公私立別）の理由別長期欠席者数。欠席期間別表4-1-2とは別原本。",
"この3原Excelが公表する理由別人数を、A<30かつA+S>=30の直接計数とは見なさない。",
"","## 一次原資料・SHA256"]
for b in BOOKS:
 md.append("- "+str(b["fiscal_year"])+" "+b["official_source_url"]+" ／公式一覧 "+b["official_listing_url"]+" ／SHA256 "+b["SHA256"]+" ／"+b["archive"])
md+=["","## 今後の定量境界",
"一次回答票で『A<30の橋渡し群はその他または感染回避に分類』が確認できれば、条件付きで B >= C - (その他+感染回避) の下界が可能かを検証する。",
"これは校種・設置者・年度・分類の完全な一致が必要であり、現段階で人数の点推定として使わない。",
"","## 未解決","全長期欠席者の欠席日数Aと出席停止等Sの同時クロス集計。未取得はゼロではない。率・因果解析はHOLD。","",
"## 不一致"]+ERROR
DOC.write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"JST":JST,"status":status,"checks":len(Q),"errors":ERROR,"originals":len(BOOKS),"source_cells":len(ROWS)},ensure_ascii=False))
if ERROR:raise SystemExit(1)
