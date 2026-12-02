#!/usr/bin/env python3
"""Archive 2020-2022 e-Stat published absence-period tables, inspect evidence
for A<30 AND A+S>=30 bridge. No invented bridge counts or adjusted rates."""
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
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/estat_2020_2022_absence_period"
RAW.mkdir(parents=True,exist_ok=True)
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OUT=META/"c01_fy2020_2022_absence_period_original_tables_bridge_search_20261202.json"
CSV=META/"c01_fy2020_2022_absence_period_original_table_field_inventory_20261202.csv"
DOC=ROOT/"docs/C01_FY2020_2022_ESTAT_ABSENCE_PERIOD_EXCEL_BRIDGE_VARIABLE_AUDIT_20261202.md"
SPECS=[
 (2020,"000032126099","000001158557","000001158558","000001158562"),
 (2021,"000032250569","000001171046","000001171047","000001171051"),
 (2022,"000040108346","000001210480","000001210481","000001210485")
]
CHECK=[];ERROR=[];ORIGINALS=[];LABELS=[]
def qa(ok,text):
 CHECK.append({"test":text,"passed":bool(ok)})
 if not ok:ERROR.append(text)
def norm(x):
 return unicodedata.normalize("NFKC",str(x or "")).replace(" ","").replace("\u3000","").replace("\n","")
def download(url):
 last=None
 for i in range(2):
  try:
   res=requests.get(url,timeout=(12,30),headers={"User-Agent":"Mozilla/5.0 C01 public original XLSX audit"})
   res.raise_for_status()
   if len(res.content)<2000 or len(res.content)>8000000:raise ValueError("outside bounded original XLSX size")
   return res.content
  except Exception as exc:
   last=exc
   if i==0:time.sleep(1)
 raise last
for name in ("c01_fy2017_2024_30day_threshold_adjustability_identifiability_gate_20261202.json",
 "c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json"):
 path=META/name
 qa(path.is_file(),name+" existing source evidence present")
 if path.is_file():
  data=json.loads(path.read_text(encoding="utf-8"))
  qa(data.get("passed") is True,name+" earlier source audit passed")
for year,ident,a,b,c in SPECS:
 url="https://www.e-stat.go.jp/stat-search/file-download?statInfId="+ident+"&fileKind=0"
 listing=("https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0"
  "&toukei=00400304&tstat=000001112655&tclass1="+a+"&tclass2="+b+"&tclass3="+c+
  "&result_page=1&tclass4val=0&stat_infid="+ident)
 try:
  raw=download(url)
  qa(raw[:2]==b"PK",str(year)+" original OOXML ZIP signature")
  if raw[:2]!=b"PK":raise ValueError("not XLSX OOXML")
  with zipfile.ZipFile(BytesIO(raw)) as z:
   qa(z.testzip() is None,str(year)+" original ZIP CRC")
   qa("xl/workbook.xml" in z.namelist(),str(year)+" original XLSX workbook XML")
  wb=openpyxl.load_workbook(BytesIO(raw),read_only=True,data_only=True)
  sha=hashlib.sha256(raw).hexdigest()
  local=RAW/("FY"+str(year)+"_nonattendance_duration_original_"+ident+".xlsx")
  local.write_bytes(raw)
  qa(hashlib.sha256(local.read_bytes()).hexdigest()==sha,str(year)+" original archived SHA256 matches")
  sheets=[];alltext=[]
  for ws in wb.worksheets:
   first=[];labels=[];number_count=0;string_count=0
   if ws.max_row>3000 or ws.max_column>180:
    raise ValueError("source worksheet over bounded inspection limits")
   for row in ws.iter_rows():
    for cell in row:
     if cell.value is None:continue
     if isinstance(cell.value,(int,float)) and not isinstance(cell.value,bool):
      number_count+=1
      continue
     if not isinstance(cell.value,str):continue
     val=norm(cell.value)
     if not val:continue
     string_count+=1
     alltext.append(val[:220])
     if len(first)<32:first.append({"cell":cell.coordinate,"text":val[:170]})
     if re.search("欠席|期間|30日|出席停止|忌引|病気|学年|不登校|実人数|区分",val):
      if len(labels)<180:labels.append({"cell":cell.coordinate,"text":val[:220]})
      if len(LABELS)<3500:
       LABELS.append({"fiscal_year":year,"worksheet":ws.title,"cell":cell.coordinate,
                      "source_text":val[:220],"evidence_grade":"ORIGINAL_LABEL_ONLY_NOT_JOINT_A_S_COUNT"})
   sheets.append({"name":ws.title,"max_row":ws.max_row,"max_column":ws.max_column,
      "initial_text_cells":first,"relevant_text_cells":labels,
      "numeric_cells":number_count,"text_cells":string_count})
  joined=" ".join(alltext)
  qa("不登校" in joined and ("期間" in joined or "欠席" in joined),
    str(year)+" exact official original workbook nonattendance duration labels")
  joint_candidates=[x for x in alltext if "30日未満" in x and ("出席停止" in x or "合計" in x)]
  ORIGINALS.append({"year":year,"statInfId":ident,"official_original_url":url,
    "official_eStat_listing_url":listing,"original_sha256":sha,"original_size":len(raw),
    "archive_path":str(local.relative_to(ROOT)),"sheets":sheets,
    "textual_joint_condition_candidates":joint_candidates[:15],
    "joint_A_under30_and_A_plus_S_atleast30_numeric_source_count":"NOT_VERIFIED",
    "direct_adjustment_status":"HOLD_DO_NOT_INFER_ZERO",
    "source_grade":"DIRECT_ORIGINAL_ESTAT_XLSX_SHA256_AND_CELL_LABELS"})
  wb.close()
 except Exception as e:
  ERROR.append(str(year)+" "+type(e).__name__+" "+str(e)[:220])
qa(len(ORIGINALS)==3,"all three published nonattendance duration XLSX originals audited")
qa(len(set(x["original_sha256"] for x in ORIGINALS))==3,"three unique source hashes")
qa(all(x["direct_adjustment_status"]=="HOLD_DO_NOT_INFER_ZERO" for x in ORIGINALS),
 "bridge count never inferred from duration or other marginal source")
if LABELS:
 with CSV.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(LABELS[0]));w.writeheader();w.writerows(LABELS)
status="PASS_THREE_ORIGINAL_DURATION_TABLES__BRIDGE_COUNT_NOT_POINT_IDENTIFIED" if not ERROR else "FAIL_ORIGINAL_SOURCE_AUDIT"
result={"schema":"C01_2020_2022_published_nonattendance_duration_table_bridge_source_audit_v1",
 "recorded_at_jst":JST,"passed":not ERROR,"status":status,"qa_checks":len(CHECK),
 "errors":ERROR,"originals":ORIGINALS,"original_cell_labels":len(LABELS),
 "search_scope":"three specifically titled original duration tables, not all published tables",
 "official_glossary_url":"https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/yougo/1267642.htm",
 "glossary_evidence_grade":"FIRECRAWL_OFFICIAL_HTML_NOT_YEAR_SPECIFIC_BLANK_SURVEY",
 "bridge_person_count":"NOT_IDENTIFIED_FROM_A_SOURCE_VERIFIED_CROSS_TAB",
 "reason_other_equals_bridge":"FALSE","COVID_avoidance_reason_equals_bridge":"FALSE",
 "numeric_adjustments":None,"cross_year_rates":"HOLD","causal_effects":"HOLD"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C01：2020～2022年度『不登校児童生徒の欠席期間別実人数』原Excelの30日補正可能性監査",
"","記録日時（JST）："+JST,"判定："+status,"検証："+str(len(CHECK))+"件、不一致："+str(len(ERROR))+"件。",
"","## 探索範囲と限界","e-Stat公開の不登校児童生徒の欠席期間別実人数に限定した原Excel3件をSHA256原本保存。",
"これらの欠席期間集計を、COVID期の全長期欠席者に対するA<30かつA+S>=30の人数と同一視しない。",
"文字列検査は原項目名の確認であり、未掲載を全国全資料について断定するものではない。",
"","## 原本"]
for x in ORIGINALS:
 report.append("- "+str(x["year"])+"年度："+x["official_original_url"]+
  " ／詳細 "+x["official_eStat_listing_url"]+" ／SHA256 "+x["original_sha256"]+
  " ／"+x["archive_path"])
 report.append("  - シート："+", ".join(y["name"] for y in x["sheets"]))
 report.append("  - 明示的なA<30および出席停止等との組合せ候補数（文字列のみ）："+
               str(len(x["textual_joint_condition_candidates"])))
report+=["","## 独立した政府一次資料",
 "文部科学省公式用語解説：https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/yougo/1267642.htm",
 "このページは『病気』『経済的理由』『不登校』の理由で30日に満たず出席停止等を足して30日以上となるものを『その他』に含むことを説明する。",
 "ただし『その他』には旅行・家庭の事情等の別理由もある。その他の全人数を橋渡し群とはしない。",
 "","## 未解決",
 "年度別・学校種別別・設置者別・理由別の、欠席日数A<30かつ合算A+S>=30人数を含むクロス集計が必要。",
 "公開全資料で当該集計が存在しないと断定したわけではない。分母は既存監査PASS、30日基準を統一した分子・率・因果はHOLD。","",
 "## QAエラー"]+ERROR
DOC.write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"JST":JST,"status":status,"checks":len(CHECK),"errors":ERROR,"original_count":len(ORIGINALS),
 "label_count":len(LABELS),"joint_label_counts":[(x["year"],len(x["textual_joint_condition_candidates"])) for x in ORIGINALS]},ensure_ascii=False))
if ERROR:raise SystemExit(1)
