#!/usr/bin/env python3
"""Extract compact, original 2022 School Basic Survey high-school table 135 cells.
Read-only OOXML, preserve exact source cell coordinates and headers.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
P=M/"c01_fy2022_school_basic_table135_exact_source_identity_20261201.json"
e=json.loads(P.read_text(encoding="utf-8"))
if e.get("archived") is not True:raise RuntimeError("Table135 original not archived")
b=(ROOT/e["archive_path"]).read_bytes()
if hashlib.sha256(b).hexdigest()!=e["original_workbook_SHA256"]:raise RuntimeError("Original SHA mismatch")
n="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
shared=[]
sheets=[]
with zipfile.ZipFile(io.BytesIO(b)) as z:
  if "xl/sharedStrings.xml" in z.namelist():
    t=ET.fromstring(z.read("xl/sharedStrings.xml"))
    shared=["".join(x.text or "" for x in s.iter(n+"t")) for s in t.findall(n+"si")]
  t=ET.fromstring(z.read("xl/workbook.xml"))
  names=[s.get("name") for s in t.findall(n+"sheets/"+n+"sheet")]
  for i,name in enumerate(names,1):
    path=f"xl/worksheets/sheet{i}.xml"
    if path not in z.namelist():continue
    sh=ET.fromstring(z.read(path));rows={}
    for c in sh.iter(n+"c"):
      addr=c.get("r","")
      rown=int(re.search(r"\d+",addr).group())
      if rown>14:continue
      col=re.search(r"[A-Z]+",addr).group()
      if len(col)>1 and col>"AG":continue
      v=c.find(n+"v")
      val=v.text if v is not None else None
      if c.get("t")=="inlineStr":
        it=c.find(n+"is")
        if it is not None:val="".join(x.text or "" for x in it.iter(n+"t"))
      if val is None:continue
      if c.get("t")=="s" and val.isdigit():val=shared[int(val)]
      if rown in (1,2,3,4,5,6,7,8,9,10,11,12):
        rows.setdefault(str(rown),[]).append({"cell":addr,"value":str(val)[:120]})
    # keep A2 + relevant source header rows; 135 may use year-specific 2022 rows
    trim={key:values[:34] for key,values in rows.items() if key in ("1","2","3","4","5","6","7","8","9","10","11","12")}
    sheets.append({"sheet":name,"source_cells":trim})
out={"schema":"c01_2022_highschool135_original_compact_source_cells_v1",
     "recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds"),
     "source_pdf_or_excel":"official_e-stat_original_xlsx","statInfId":e["candidate_probed"],
     "sha256":e["original_workbook_SHA256"],"workbook_archive":e["archive_path"],
     "sheets":sheets,"source_reconciled_to_absenteeism":False}
dest=M/"c01_fy2022_high_school_135_exact_original_national_cells_20261201.json"
dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"sheets":len(sheets),"names":[s["sheet"] for s in sheets],
   "rows_per_sheet":[len(s["source_cells"]) for s in sheets]},ensure_ascii=False))
