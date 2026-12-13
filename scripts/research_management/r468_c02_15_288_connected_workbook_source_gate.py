#!/usr/bin/env python3
"""R468: entire 96-month/3-industry official connected workbook vs saved e-Stat.

Read and verify BOTH saved original files and full explicit year/month axis.
Do not conflate 2020-census-connected vintages with as-issued PDFs or assert
a particular revision mechanism without official methodological proof.
"""
from __future__ import annotations
import hashlib,json
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[2]
XLS=ROOT/"data/raw/research/issue20-denominators/LFS-table1c3-connected.xlsx"
API=ROOT/"data/raw/research/issue20-followup/jpsre-v20-additional-responses.json"
BASE=ROOT/"data/audits/R459_C02_15_FULL_288_ARCHIVED_LFS_AND_2017_XLSX_VINTAGE_GATE.json"
OUT=ROOT/"data/audits/R468_C02_15_FULL_288_CONNECTED_WORKBOOK_TO_ARCHIVED_API_VINTAGE_GATE.json"
CODES={"00":5,"10":9,"67":16}
YEAR_LABELS={2017:"平成29年",2018:"平成30年",2019:"平成31年",2020:"令和 2年",2021:"令和 3年",
             2022:"令和 4年",2023:"令和 5年",2024:"令和 6年"}
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def run():
 original=json.loads(BASE.read_text(encoding="utf-8"))
 assert h(XLS)==original["connected_workbook"]["sha256"]
 assert h(API)==original["official_saved_api"]["sha256"]
 j=json.loads(API.read_text(encoding="utf-8"))
 raw=j["c0215data"]["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
 v={}
 for rec in raw:
  yy=int(rec["@time"][:4]);mm=int(rec["@time"][6:8]);cc=rec["@cat01"]
  k=(yy,mm,cc)
  assert k not in v
  v[k]=int(rec["$"])
 assert len(v)==288
 book=load_workbook(XLS,read_only=True,data_only=True)
 assert "原数値" in book.sheetnames
 ws=book["原数値"]
 output=[];violations=[];stats=defaultdict(lambda:{"total":0,"same":0,"different":0})
 for year in range(2017,2025):
  for month in range(1,13):
   row=190+(year-2017)*12+month-1
   a,b,c=[ws.cell(row,col).value for col in range(1,4)]
   if str(b).strip()!=f"{month}月":
    violations.append({"year":year,"month":month,"row":row,"axis_month":b})
    continue
   if month==1 and str(a).strip()!=YEAR_LABELS[year]:
    violations.append({"year":year,"month":month,"row":row,"axis_year":a,"expected":YEAR_LABELS[year]})
    continue
   if month==2 and str(a).strip()!=str(year):
    violations.append({"year":year,"month":month,"row":row,"axis_year":a})
    continue
   if month>=3 and a is not None:
    violations.append({"year":year,"month":month,"row":row,"axis_year":a})
    continue
   if not isinstance(c,str) or not c.strip():
    violations.append({"year":year,"month":month,"row":row,"axis_english_month":c})
    continue
   for code,col in CODES.items():
    val=ws.cell(row,col).value
    if not isinstance(val,(int,float)) or int(val)!=val:
     violations.append({"year":year,"month":month,"row":row,"col":col,"value":str(val)[:100]})
     continue
    connected=int(val);saved=v[(year,month,code)]
    record={"year":year,"month":month,"industry_code":code,
       "published_connected_original":connected,"saved_api_observed":saved,
       "connected_minus_saved":connected-saved,
       "excel_cell":f"{'E' if col==5 else 'I' if col==9 else 'P'}{row}",
       "date_axis":{"year_label":str(a) if a is not None else None,"month_label":b,"english_month_label":c},
       "unit":"ten_thousand_persons"}
    output.append(record)
    cell=stats[f"{year}/{code}"]
    cell["total"]+=1;cell["same" if connected==saved else "different"]+=1
 book.close()
 assert len(output)+len(violations)>=288,"Unexpected gaps before audit"
 totals=Counter("same" if x["connected_minus_saved"]==0 else "different" for x in output)
 result={"audit_id":"R468","item_id":"C02-15","recorded_at_jst":jst(),
  "saved_connected_official_workbook":{"path":str(XLS.relative_to(ROOT)),"sha256":h(XLS),
   "sheet":"原数値","validated_axis":"A year with Japanese era first month, numeric year Feb; B month in Japanese; C English month; E/I/P category columns"},
  "saved_api":{"path":str(API.relative_to(ROOT)),"sha256":h(API),
    "upstream_original_http_bytes_independently_verified":False},
  "full_2017_2024_12months_3categories":output,
  "direct_source_to_source_cells":len(output),"equal":totals["same"],"different":totals["different"],
  "by_year_industry":dict(stats),"unvalidated_axis_or_value":violations,
  "vintage_semantics":"Official connected long-term workbook vs saved e-Stat monthly source are separate official vintages; a discrepancy is NOT assumed to be transcription error and is NOT silently corrected.",
  "limits":["Comparison is across two saved source artifacts; not an independent time-of-publication source audit.",
    "R460, R461, R462 and R466 are separate issue-month original-PDF checks.",
    "2020 census benchmark and retrospective adjustments require publication-level methodology review to determine individual-vintage causes.",
    "Full C02-15 scope includes establishment Monthly Labour Survey regional/size/employment type and more industries; none inferred from this comparison."],
  "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R468":"FULL_ORIGINAL_SAVED_VINTAGE_WORKBOOK","compared":len(output),
    "same":totals["same"],"different":totals["different"],"axis_exceptions":violations[:10],
    "by_year":{str(y):{"same":sum(stats[f"{y}/{c}"]["same"] for c in CODES),
                      "different":sum(stats[f"{y}/{c}"]["different"] for c in CODES)} for y in YEAR_LABELS},
    "jst":result["recorded_at_jst"]},ensure_ascii=False))
 if violations or len(output)!=288:
  raise SystemExit("R468 full connected workbook axis/values incomplete; retain HOLD")
if __name__=="__main__":run()
