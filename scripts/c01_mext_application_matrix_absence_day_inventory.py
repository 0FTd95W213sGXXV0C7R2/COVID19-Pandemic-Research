import hashlib,json,re
from pathlib import Path
from datetime import datetime,timezone,timedelta
import openpyxl
p=Path("data/raw/education/c01/mext_historical_item_request_matrix/MEXT_20260901_annual_survey_item_application_original.xlsx")
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=="3ee7d74f98c850d7dd589ddabfe5646ebebff4b2fc58f2017097ed0a70f58128"
w=openpyxl.load_workbook(p,data_only=False)
sheets=[]
for s in w:
    rows=[]
    for row in s:
        cells={c.coordinate:str(c.value) for c in row if c.value is not None}
        if cells: rows.append({"row":row[0].row,"cells":cells})
    sheets.append({"name":s.title,"dimensions":s.dimensions,"rows":rows,"merged_ranges":[str(x) for x in s.merged_cells.ranges]})
assert sheets
hits=[{"sheet":s["name"],**r} for s in sheets for r in s["rows"] if any(re.search("欠席日数|出席停止|忌引|欠席期間|長期欠席|欠席理由",v) for v in r["cells"].values())]
assert hits
out={"recorded_at_jst":datetime.now(timezone(timedelta(hours=9))).isoformat(),"source_sha256":sha,"source_url":"https://www.mext.go.jp/content/20260901-mxt_chousa01-000025822_8.xlsx","archive":str(p),"sheets":sheets,"keyword_hits":hits,"checks":{"sha256":True,"nonempty_workbook":True,"keyword_hits":True},"analysis_gate":"HOLD: application item labels do not establish individual A/S availability or joint distribution","passed":True}
Path("data/metadata/c01/c01_mext_application_matrix_absence_day_full_inventory_20261202.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print("PASS",len(sheets),len(hits))
