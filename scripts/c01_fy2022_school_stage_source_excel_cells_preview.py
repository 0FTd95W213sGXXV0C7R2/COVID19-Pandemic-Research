#!/usr/bin/env python3
"""Make a lossless-for-selected-cells reading preview of already archived official XLSX.

Direct OOXML inspection only, without rewriting workbook or extrapolating
school-stage populations. Retains original cell addresses for future QA.
"""
import hashlib,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
index=json.loads((META/"c01_fy2022_school_basic_stage_original_xlsx_sha_registry_20261201.json").read_text(encoding="utf-8"))
originals={x["table_number"]:x for x in index["entries"] if x["archive_path"]}
id181=META/"c01_fy2022_school_basic_table181_exact_source_identity_20261201.json"
if id181.exists():
    result=json.loads(id181.read_text(encoding="utf-8"))
    if result.get("source_promoted") is True:
        originals["181"]={"table_number":"181","archive_path":result["original_archive_path"],
                         "sha256":result["official_excel_sha256"],"statInfId":result["candidate_only_before_checks"]}
id135=META/"c01_fy2022_school_basic_table135_exact_source_identity_20261201.json"
if id135.exists():
    ident=json.loads(id135.read_text(encoding="utf-8"))
    if ident.get("archived") is True:
        originals["135"]={"table_number":"135","archive_path":ident["archive_path"],
                          "sha256":ident["original_workbook_SHA256"],"statInfId":ident["candidate_probed"]}
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
out={"schema":"c01_fy2022_school_stage_exact_source_workbook_cells_preview_v1",
     "recorded_at_jst":now,"semantically_reconciled":False,"workbooks":[]}
def colnum(ref):
    letters=re.match(r"[A-Z]+",ref).group()
    n=0
    for c in letters:n=n*26+ord(c)-64
    return n
for table,source in sorted(originals.items()):
    path=ROOT/source["archive_path"]
    if not path.is_file():raise RuntimeError("Original missing: "+str(path))
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    if sha!=source["sha256"]:raise RuntimeError("Original sha mismatch: "+table)
    item={"table_number":table,"statInfId":source["statInfId"],"raw_path":source["archive_path"],
          "sha256":sha,"sheets":[]}
    with zipfile.ZipFile(path) as z:
        if z.testzip():raise RuntimeError("Original OOXML ZIP corrupt")
        names=z.namelist()
        shared=[]
        if "xl/sharedStrings.xml" in names:
            st=ET.fromstring(z.read("xl/sharedStrings.xml"))
            for v in st.findall(ns+"si"):
                shared.append("".join(x.text or "" for x in v.iter(ns+"t")))
        wb=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.get("name") for x in wb.findall(ns+"sheets/"+ns+"sheet")]
        for sheet_n,name in enumerate(names,1):
            sp=f"xl/worksheets/sheet{sheet_n}.xml"
            if sp not in z.namelist():continue
            xml=ET.fromstring(z.read(sp))
            cells=[]
            for cell in xml.iter(ns+"c"):
                addr=cell.get("r","")
                m=re.search(r"\d+",addr)
                if not m or int(m.group())>45 or colnum(addr)>33:continue
                val=cell.find(ns+"v")
                v=val.text if val is not None else None
                if cell.get("t")=="inlineStr":
                    inline=cell.find(ns+"is")
                    v="".join(x.text or "" for x in inline.iter(ns+"t")) if inline is not None else v
                if v is None:continue
                if cell.get("t")=="s" and v.isdigit():
                    v=shared[int(v)] if int(v)<len(shared) else v
                cells.append({"cell":addr,"raw_value":str(v)[:150]})
            item["sheets"].append({"name":name,"preview_rows_through":45,"preview_columns_through":"AG",
                                   "cells":cells})
    out["workbooks"].append(item)
print(json.dumps({"recorded_at_jst":now,"workbooks":[{"table":x["table_number"],
 "sheets":len(x["sheets"]),"cells":[len(s["cells"]) for s in x["sheets"]]} for x in out["workbooks"]]},ensure_ascii=False))
dest=META/"c01_fy2022_school_basic_stage_source_cells_preview_20261201.json"
dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
