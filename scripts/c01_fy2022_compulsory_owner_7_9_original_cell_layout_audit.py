#!/usr/bin/env python3
"""Inspect FY2022 national/private compulsory-education school original XLSX layouts.

Produces bounded plain-text source-cell evidence, not a derived series.
Do not count municipal subtotal rows until their dimensions are identified.
"""
import json,re,zipfile,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
REG=json.loads((META/"c01_fy2022_compulsory_education_unpublished_owner_7_9_original_sha_20261201.json").read_text(encoding="utf-8"))
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
out={"schema":"c01_2022_compulsory_unpublished_7_9_original_xlsx_cell_layout_v1",
     "recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds"),"tables":[]}
for entry in REG["entries"]:
    p=ROOT/entry["original_path"]
    if not p.exists():raise SystemExit("Source original missing: "+str(p))
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    if digest!=entry["original_xlsx_sha256"]:raise SystemExit("Source original SHA changed")
    rec={"owner":entry["ownership"],"statInfId":entry["official_file_id"],"sha256":digest,"sheets":[]}
    with zipfile.ZipFile(p) as z:
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            rt=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in item.iter(NS+"t")) for item in rt.findall(NS+"si")]
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.get("name") for x in book.findall(NS+"sheets/"+NS+"sheet")]
        for i,name in enumerate(names,1):
            sh=f"xl/worksheets/sheet{i}.xml"
            if sh not in z.namelist():continue
            root=ET.fromstring(z.read(sh))
            rows=[]
            for rr in root.iter(NS+"row"):
                line=int(rr.get("r","0"));vals=[]
                for c in rr.iter(NS+"c"):
                    addr=c.get("r","")
                    m=re.match(r"([A-Z]+)\d+",addr)
                    if not m:continue
                    letters=m.group(1);col=0
                    for cc in letters:col=col*26+ord(cc)-64
                    if col>24:continue
                    val=c.find(NS+"v");v=val.text if val is not None else None
                    if c.get("t")=="inlineStr":
                        inline=c.find(NS+"is")
                        v="".join(t.text or "" for t in inline.iter(NS+"t")) if inline is not None else v
                    if v is None:continue
                    if c.get("t")=="s" and v.isdecimal() and int(v)<len(shared):v=shared[int(v)]
                    vals.append({"cell":addr,"value":str(v)[:90]})
                if vals:rows.append({"row":line,"cells":vals})
            summaries=[r for r in rows if any(
               cell["value"].strip().replace(" ","") in ("全国","総計","合計","全国計","総数","計")
               for cell in r["cells"][:5])]
            near_end=rows[-9:]
            rec["sheets"].append({"name":name,"populated_rows":len(rows),
                "head_rows":rows[:13],"end_rows":near_end,"matched_total_rows":summaries[:12]})
    out["tables"].append(rec)
    print(json.dumps({"owner":entry["ownership"],"sheets":[{
        "name":s["name"],"row_count":s["populated_rows"],
        "head_sample":s["head_rows"][:5],"end_sample":s["end_rows"][-3:],
        "totals":s["matched_total_rows"][:3]} for s in rec["sheets"]]},ensure_ascii=False))
dest=META/"c01_fy2022_compulsory_owner_7_9_source_layout_evidence_20261201.json"
dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
