#!/usr/bin/env python3
"""R467 exact column/date-axis inspection of already archived official connected workbook."""
import json,hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/"data/raw/research/issue20-denominators/LFS-table1c3-connected.xlsx"
BASE=ROOT/"data/audits/R459_C02_15_FULL_288_ARCHIVED_LFS_AND_2017_XLSX_VINTAGE_GATE.json"
OUT=ROOT/"data/audits/R467_C02_15_ARCHIVED_CONNECTED_WORKBOOK_AXIS_PROBE.json"
p=P.read_bytes();s=hashlib.sha256(p).hexdigest();old=json.loads(BASE.read_text())
assert s==old["connected_workbook"]["sha256"]
wb=load_workbook(P,read_only=True,data_only=True)
ws=wb["原数値"]
rows=[]
for year in range(2017,2025):
 for m in [1,2,6,12]:
  i=190+(year-2017)*12+m-1
  data=[ws.cell(i,c).value for c in range(1,17)]
  rows.append({"year_expected":year,"month_expected":m,"row":i,
               "axis_A_D":data[:4],"series_E_I_P":[data[4],data[8],data[15]],"all_A_P":data})
wb.close()
result={"audit_id":"R467","recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds"),
"official_connected_workbook":{"path":str(P.relative_to(ROOT)),"sha256":s},
"source_2017_map_is_existing_verified":True,"proposed_calendar_rows":rows,
"interpretation":"Diagnostic only; do not infer unverified 2018-24 year/month from 2017 cell mapping without validating axis labels.",
"formal_qa":"HOLD","analysis":"NOT_RUN"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str)+"\n")
print(json.dumps({"R467":"CONNECTION_AXES","samples":[{"year":a["year_expected"],"month":a["month_expected"],"row":a["row"],"axis":a["axis_A_D"],"eip":a["series_E_I_P"]} for a in rows]},ensure_ascii=False,default=str))
