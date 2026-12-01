#!/usr/bin/env python3
"""Acquire exact e-Stat FY2022 school-stage original workbooks with SHA256.

This script archives *unaltered* official OOXML files; it does not construct
new spreadsheets or infer published stage counts from a numeric search.
"""
import hashlib,io,json,re,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2022_stage_tables"
RAW.mkdir(parents=True,exist_ok=True)
INDEX=json.loads((META/"c01_fy2022_school_basic_stage_exact_worksheet_candidate_register_20261201.json").read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
out={"schema":"c01_fy2022_school_basic_original_stage_tables_byte_archive_v1",
     "recorded_at_jst":now,"statistic_id":"00400001",
     "validated_file_identity":"e-Stat listing exact table number/name and verified downloadable OOXML bytes",
     "source_registry_path":str((META/ "c01_fy2022_school_basic_stage_exact_worksheet_candidate_register_20261201.json").relative_to(ROOT)),
     "entries":[],"analysis_adoption":"HOLD_SCHOOL_STAGE_NUMERIC_SEMANTIC_CHECK"}
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/octet-stream,*/*"})
ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
for record in INDEX["tables"]:
    id=record.get("stat_inf_id")
    if not id or not record.get("id_verified"):
        continue
    row={"table_number":record["table_number"],"title":record["table_name"],
         "statInfId":id,"download_url":f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={id}&fileKind=0",
         "http_status":None,"bytes":None,"sha256":None,"archive_path":None,
         "sheet_names":[],"cell_preview":[],"error":None}
    try:
        resp=session.get(row["download_url"],timeout=40)
        row["http_status"]=resp.status_code
        resp.raise_for_status()
        data=resp.content
        with zipfile.ZipFile(io.BytesIO(data)) as f:
            bad=f.testzip()
            if bad is not None:raise ValueError("OOXML ZIP bad member: "+bad)
            names=set(f.namelist())
            if not {"[Content_Types].xml","xl/workbook.xml"}.issubset(names):
                raise ValueError("Not an XLSX workbook")
            root=ET.fromstring(f.read("xl/workbook.xml"))
            row["sheet_names"]=[x.attrib.get("name") for x in root.findall(f"{ns}sheets/{ns}sheet")]
            if not row["sheet_names"]:
                raise ValueError("No worksheets in XLSX")
            shared=[]
            if "xl/sharedStrings.xml" in names:
                siroot=ET.fromstring(f.read("xl/sharedStrings.xml"))
                for si in siroot.findall(f"{ns}si"):
                    shared.append("".join(t.text or "" for t in si.iter(f"{ns}t")))
            path=next((x for x in sorted(names) if re.fullmatch(r"xl/worksheets/sheet\d+\.xml",x)),None)
            if path:
                sheet=ET.fromstring(f.read(path))
                for cell in sheet.iter(f"{ns}c"):
                    val=cell.find(f"{ns}v")
                    v=val.text if val is not None else None
                    if v is None:
                        inline=cell.find(f"{ns}is")
                        v="".join(t.text or "" for t in inline.iter(f"{ns}t")) if inline is not None else None
                    if v is not None and cell.get("t")=="s" and v.isdigit() and int(v)<len(shared):
                        v=shared[int(v)]
                    if v is not None:
                        row["cell_preview"].append({"cell":cell.get("r"),"value":str(v)[:150]})
                    if len(row["cell_preview"])>=55:break
        file=RAW/f"2022_school_basic_table_{record['table_number']}_statInfId_{id}.xlsx"
        file.write_bytes(data)
        row["bytes"]=len(data)
        row["sha256"]=hashlib.sha256(data).hexdigest()
        row["archive_path"]=str(file.relative_to(ROOT))
    except Exception as e:
        row["error"]=type(e).__name__+": "+str(e)[:350]
    out["entries"].append(row)
    print(json.dumps({k:row[k] for k in ("table_number","statInfId","http_status","bytes","sha256","sheet_names","error")},ensure_ascii=False))
out["acquired_count"]=sum(x["archive_path"] is not None for x in out["entries"])
out["verified_ids_from_registry"]=len(out["entries"])
p=META/"c01_fy2022_school_basic_stage_original_xlsx_sha_registry_20261201.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if out["acquired_count"]!=out["verified_ids_from_registry"]:
    raise SystemExit("One or more verified e-Stat source XLSX could not be archived")
