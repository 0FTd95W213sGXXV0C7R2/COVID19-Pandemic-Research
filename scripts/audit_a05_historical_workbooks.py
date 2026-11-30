import zipfile,hashlib,json,io,datetime,re
from pathlib import Path
import pandas as pd
p=Path("data/raw/a05/monthly/historical/mhlw-a05-historical-46361977220.zip")
assert hashlib.sha256(p.read_bytes()).hexdigest()=="f5e4a741842f382543f9cfecfca5fd8f58cd9de0e5f4e80d7459d1061b78b377"
rows=[]
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 for m in json.loads(z.read("manifest.json")):
  for x in m["records"]:
   if "sha256" not in x: continue
   b=z.read(x["file"]); assert len(b)==x["bytes"] and hashlib.sha256(b).hexdigest()==x["sha256"]
   if not x["file"].lower().endswith((".xls",".xlsx")): continue
   try:
    book=pd.ExcelFile(io.BytesIO(b))
    for sheet in book.sheet_names:
     df=book.parse(sheet,header=None,dtype=object,keep_default_na=False)
     preview=df.head(20).astype(str).values.tolist()
     t=" ".join(v for row in preview for v in row)
     rows.append(dict(month=m["month"],file=x["file"],url=x["url"],sheet=sheet,shape=list(df.shape),candidate=("都道府県" in t or "北海道" in t) and ("病床" in t or "施設" in t),preview=preview))
   except Exception as e: rows.append(dict(month=m["month"],file=x["file"],error=str(e)))
out=Path("data/metadata/a05/historical_workbook_inventory.json")
out.write_text(json.dumps(dict(recorded_jst=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),status="inventory_not_adopted",months_with_candidate=sorted({x["month"] for x in rows if x.get("candidate")}),sheets=rows),ensure_ascii=False,indent=2),encoding="utf-8")
print("sheets",len(rows),"candidate months",len({x["month"] for x in rows if x.get("candidate")}))
