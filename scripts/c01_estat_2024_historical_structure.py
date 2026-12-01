#!/usr/bin/env python3
"""C01 inspect original FY2024 e-Stat historical non-attendance Excel cell geometry.
Store source cells, labels and value types; no numerical interpretation."""
import json,hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
manifest=json.loads((META/"c01_estat_2024_3_source_xlsx_integrity_20261201.json").read_text(encoding="utf-8"))
source=next(i for i in manifest["originals"] if i["id"]=="000040366338")
p=ROOT/source["raw_path"]
assert hashlib.sha256(p.read_bytes()).hexdigest()==source["sha256"]
wb=load_workbook(p,read_only=True,data_only=True)
out=[]
for sh in wb:
 for idx,row in enumerate(sh.iter_rows(values_only=True),1):
  cells=[]
  for j,val in enumerate(row,1):
   if val is None or str(val).strip()=="":continue
   cells.append({"column":get_column_letter(j),"source_cell":f"{get_column_letter(j)}{idx}",
                 "raw":str(val)[:150],"type":type(val).__name__})
  if cells:out.append({"sheet":sh.title,"row_index":idx,"nonempty_cells":cells[:24],"nonempty_count":len(cells)})
wb.close()
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
result={"schema":"c01_estat_2024_historical_xlsx_row_and_cell_structure_v1",
 "recorded_at_jst":at,"statInfId":"000040366338","source_sha256":source["sha256"],
 "source_url":source["url"],"nonblank_rows":out,
 "intent":"inspect exact source cells before deciding which year and attendance counts to transfer",
 "statistical_analysis":False,"adoption":"NO_VALUES_ADOPTED"}
(META/"c01_estat_2024_historical_year_cell_structure_20261201.json").write_text(
 json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
(DOC/"C01_ESTAT_2024_HISTORICAL_YEAR_CELL_STRUCTURE_20261201.md").write_text(
 "# C01 e-Stat2024年度長期表の原セル構造\n\n日本時間記録："+at+
 "\n\n元Excel SHA256："+source["sha256"]+
 "\n\n構造確認により非空白行"+str(len(out))+"件の元セル座標と列値を記録。"+
 "分類と年度ラベルの目視・訂正歴を検証するまでは数値を採用しない。"+
 "\n\nJSON：data/metadata/c01/c01_estat_2024_historical_year_cell_structure_20261201.json\n"+
 "行政への照会なし、研究統計分析なし。\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":at,"rows":len(out),"sample":[{"row":x["row_index"],"cells":x["nonempty_cells"][:3]} for x in out[:12]]},ensure_ascii=False))
