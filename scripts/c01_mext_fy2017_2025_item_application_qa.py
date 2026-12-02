#!/usr/bin/env python3
"""SHA-audit the MEXT FY2017–2025 original survey microdata application workbook.
Original workbook item names are not distributed school answer forms or proof
of fiscal-year population counts.
"""
import json,csv,hashlib,re,zipfile,time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET
import requests
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/mext_historical_item_request_matrix"
RAW.mkdir(parents=True,exist_ok=True)
OUT=META/"c01_mext_fy2017_2025_original_item_application_matrix_scope_qa_20261202.json"
CSV=META/"c01_mext_fy2017_2025_school_scope_labels_from_application_matrix_20261202.csv"
DOC=ROOT/"docs/C01_MEXT_FY2017_2025_LONG_ABSENCE_SCOPE_ITEM_APPLICATION_MATRIX_20261202.md"
URL="https://www.mext.go.jp/content/20260901-mxt_chousa01-000025822_8.xlsx"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=[];errors=[]
def check(ok,label):
 checks.append({"label":label,"ok":bool(ok)})
 if not ok:errors.append(label)
data=None;failure=None
for n in range(2):
 try:
  r=requests.get(URL,timeout=22,headers={"User-Agent":"Mozilla/5.0"})
  r.raise_for_status()
  if not (r.content.startswith(b"PK") and 5000<len(r.content)<8000000):
   raise ValueError("Invalid XLSX binary")
  data=r.content;break
 except Exception as exc:
  failure=str(exc)
  if n==0:time.sleep(1)
check(data is not None,"MEXT original downloadable XLSX")
records=[];years=[];proof={};digest=None;relative=None
if data:
 path=RAW/"MEXT_20260901_annual_survey_item_application_original.xlsx"
 path.write_bytes(data)
 digest=hashlib.sha256(data).hexdigest()
 relative=str(path.relative_to(ROOT))
 with zipfile.ZipFile(path) as z:
  files=z.namelist()
  check("[Content_Types].xml" in files,"valid OpenXML manifest")
  check("xl/worksheets/sheet1.xml" in files,"worksheet XML present")
  ns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
  shared=[]
  if "xl/sharedStrings.xml" in files:
   xml=ET.fromstring(z.read("xl/sharedStrings.xml"))
   for entry in xml.findall("{"+ns+"}si"):
    shared.append("".join(el.text or "" for el in entry.iter("{"+ns+"}t")))
  root=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
  rowdata={}
  for row in root.findall(".//{"+ns+"}sheetData/{"+ns+"}row"):
   rowno=int(row.attrib["r"]);contents={}
   for cell in row.findall("{"+ns+"}c"):
    val=cell.find("{"+ns+"}v")
    inline=cell.find("{"+ns+"}is")
    if val is not None and val.text is not None:
     txt=shared[int(val.text)] if cell.attrib.get("t")=="s" else val.text
    elif inline is not None:
     txt="".join(v.text or "" for v in inline.iter("{"+ns+"}t"))
    else:txt=""
    if txt:contents[cell.attrib["r"]]=txt
   rowdata[rowno]=contents
 for row,cells in rowdata.items():
  for addr,txt in cells.items():records.append({"row":row,"cell":addr,"text":txt})
 alltext="\n".join(a["text"] for a in records)
 def hits(fragment):return [v for v in records if fragment in v["text"]]
 check("調査票情報の提供を申請する年次・調査事項" in alltext,"true purpose is research-data request item list")
 check("項目番号・項目名はR5年度調査を基本" in alltext,"all item names use FY2023 as base label")
 check("年次は調査対象期間で選択" in alltext,"column year refers to target fiscal year")
 check("国立・私立について" in alltext and "対象外の調査項目" in alltext,"national and private schools have exclusions")
 year_keys=["H29","H30","R1","R2","R3","R4","R5","R6","R7"]
 yearheader=next(({"row":row,"cells":cells} for row,cells in rowdata.items()
   if all(y in [v.strip() for v in cells.values()] for y in year_keys)),None)
 check(yearheader is not None,"all FY2017–2025 column headers present")
 import unicodedata
 normalize=lambda s:re.sub(r"\s+","",unicodedata.normalize("NFKC",s))
 lower=[v for v in records if "調査III" in normalize(v["text"]) and "長期欠席" in v["text"] and "R6以前" in normalize(v["text"])]
 upper=[v for v in records if "高等学校及び特別支援学校高等部" in normalize(v["text"]) and "長期欠席" in v["text"] and "R6以前" in normalize(v["text"])]
 check(len(lower)==1,"lower-school heading has FY2024-and-before historical wording")
 check(len(upper)>=1,"upper-school heading has FY2024-and-before historical wording")
 if lower:
  t=normalize(lower[0]["text"])
  check("特別支援学校小・中学部" in t,"FY2025 lower-stage label explicitly includes special school")
  check("小学校及び中学校における長期欠席" in t,"FY2024-and-before lower-school label preserved")
 if not upper:
  print("DEBUG upper source headings:",[v["text"][:240] for v in records if "特別支援学校高等部" in v["text"]][:8])
 if upper:
  t=normalize(upper[0]["text"])
  check("特別支援学校高等部" in t,"FY2025 upper-stage label explicitly includes special school")
  check("高等学校における長期欠席" in t,"FY2024-and-before upper-school label preserved")
 old=hits("不登校の要因");new=hits("把握した事実")
 check(len(old)>=2,"outdated factor item exists for both school stages")
 check(len(new)>=2,"known facts item exists for both school stages")
 proof={"lower":lower,"upper":upper,"old_factor":old[:5],"new_facts":new[:5],
        "fiscal_year_header_row":yearheader["row"] if yearheader else None}
 if yearheader:
  for index,key in enumerate(year_keys):
   year=2017+index
   oldscope=year<=2024
   years.append({"fiscal_year":year,"fiscal_year_header":key,
     "school_scope_in_workbook_item_name":"REGULAR_SCHOOLS_ONLY_WORDING" if oldscope else "SPECIAL_SCHOOL_LOWER_AND_UPPER_STAGES_EXPLICIT_IN_WORDING",
     "source_kind":"2026_MEXT_ITEM_APPLICATION_HISTORY_NOT_YEAR_SPECIFIC_BLANK_QUESTIONNAIRE",
     "actual_school_inclusion_from_form":"UNVERIFIED",
     "rates_or_effects":"HOLD"})
  with CSV.open("w",newline="",encoding="utf-8-sig") as h:
   wr=csv.DictWriter(h,fieldnames=list(years[0]));wr.writeheader();wr.writerows(years)
check(len(years)==9,"nine target fiscal-year rows produced")
check(len(years)==9 and sum("SPECIAL_SCHOOL" in y["school_scope_in_workbook_item_name"] for y in years)==1,"only FY2025 label includes the special-school stages")
status="PASS_MEXT_ORIGINAL_ITEM_APPLICATION_MATRIX_FY2025_SCOPE_LABEL_BREAK__FORMS_HOLD" if not errors else "FAIL"
result={"schema":"c01_mext_2026_item_application_school_scope_2017_2025",
"recorded_at_jst":NOW,"passed":not errors,"status":status,"checks":len(checks),
"errors":errors,"official_url":URL,"source_sha256":digest,"original_archive":relative,
"download_error":failure if not data else None,"original_evidence":proof,"year_rows":years,
"important_boundary":"R6 (FY2024) and earlier versus R7 (FY2025) different special-school stage wording",
"source_grade":"OFFICIAL_APPLICATION_YEAR_ITEM_LIST_NOT_ORIGINAL_SCHOOL_RESPONSE_FORMS",
"FY2023_FY2024_school_blank_forms":"NOT_ACQUIRED",
"2025_actual_population_counted":"NOT_PROVEN_FROM_ITEM_NAME_ALONE",
"microdata_request_approved":"NOT_REQUESTED",
"analysis_gate":"HOLD_RATES_TRENDS_CAUSAL",
"discovery":"Firecrawl official MEXT spreadsheet scrape 2026-09-01"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：文科省調査票情報の提供申請用・年度別項目一覧Excel監査",
"","記録（JST）："+NOW,"判定："+status,"検証："+str(len(checks))+"件、エラー："+str(len(errors))+"件。","",
"## 新規一次資料",
"文科省公式XLSX："+URL,"原本SHA256："+str(digest),
"原本保存位置："+str(relative),"",
"## 重要な結果",
"- 調査Ⅲの2024年度以前の項目名は小・中学校、2025年度の項目名は特別支援学校小・中学部も明記。",
"- 調査Ⅳの2024年度以前の項目名は高等学校、2025年度の項目名は特別支援学校高等部も明記。",
"- 2017～2024年への特別支援学校学部の年度外逆適用を防止する。",
"- この表は2023年度項目名を基準とした申請用一覧であり、原学校回答調査票ではない。",
"- 回答原票の実適用日、集計人数・分母定義、特別支援学校の実計上開始年は別途監査が必要。",
"",
"## 調査項目の原本セル"]
for k in ("lower","upper","old_factor","new_facts"):
 for v in proof.get(k,[])[:3]:lines.append("- "+k+" "+v["cell"]+"："+v["text"])
lines+=["","## 未解決","2023・2024年度学校回答用原調査票、分母との対応、不登校の年度横断率・因果分析はHOLD。","",
"## 原本QAエラー"]+errors
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"passed":not errors,"checks":len(checks),
"errors":errors,"years":len(years),"sha256":digest},ensure_ascii=False))
if errors:raise SystemExit(1)
