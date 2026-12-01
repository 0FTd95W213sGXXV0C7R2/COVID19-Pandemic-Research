#!/usr/bin/env python3
"""Archive byte-exact FY2022 e-Stat tables 48 and 75 with original cell evidence.

No workbook modification or extrapolation. Only a workbook whose internal
A1 table number and title match the official table listing is archived.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2022_stage_tables"
REG=META/"c01_fy2022_school_basic_standalone_elementary_junior_estat_original_targets_20261201.json"
OUT=META/"c01_fy2022_school_basic_standalone_48_75_original_sha_and_cells_20261201.json"
raw=json.loads(REG.read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (COVID19 Research source preservation)","Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
results=[]
for r in raw["tables"]:
    result={"fiscal_year":2022,"school":r["school"],"table_number":r["table_number"],
        "expected_title":r["table_name"],"stat_inf_id":r["stat_inf_id"],"official_url":r["official_listing_url"],
        "download_url":r["download_url"],"identity_confirmed":False,"sha256":None,
        "bytes":None,"archive_path":None,"sheets":[],"error":None}
    try:
        resp=session.get(r["download_url"],timeout=35);result["http"]=resp.status_code;resp.raise_for_status()
        b=resp.content
        with zipfile.ZipFile(io.BytesIO(b)) as wb:
            bad=wb.testzip()
            if bad:raise ValueError("ZIP corrupt: "+bad)
            names=set(wb.namelist())
            if not {"[Content_Types].xml","xl/workbook.xml","xl/worksheets/sheet1.xml"}.issubset(names):
                raise ValueError("Not original OOXML workbook")
            book=ET.fromstring(wb.read("xl/workbook.xml"))
            sheet_names=[x.attrib.get("name") for x in book.findall(ns+"sheets/"+ns+"sheet")]
            if not sheet_names:raise ValueError("Workbook no worksheets")
            shared=[]
            if "xl/sharedStrings.xml" in names:
                tree=ET.fromstring(wb.read("xl/sharedStrings.xml"))
                for entry in tree.findall(ns+"si"):
                    shared.append("".join(x.text or "" for x in entry.iter(ns+"t")))
            for n,name in enumerate(sheet_names,1):
                p=f"xl/worksheets/sheet{n}.xml"
                if p not in names:raise ValueError("Missing source worksheet "+p)
                tree=ET.fromstring(wb.read(p)); cells=[]
                for c in tree.iter(ns+"c"):
                    address=c.get("r","")
                    m=re.search(r"\d+",address)
                    if not m or int(m.group())>14:continue
                    val=c.find(ns+"v");value=val.text if val is not None else None
                    if c.get("t")=="inlineStr":
                        it=c.find(ns+"is");value="".join(x.text or "" for x in it.iter(ns+"t")) if it is not None else value
                    if value is None:continue
                    if c.get("t")=="s" and value.isdecimal() and int(value)<len(shared):value=shared[int(value)]
                    cells.append({"cell":address,"value":str(value)[:120]})
                result["sheets"].append({"name":name,"first_14_rows":cells})
            a1=next((x["value"] for x in result["sheets"][0]["first_14_rows"] if x["cell"]=="A1"),"")
            key=re.sub(r"\s|　","",a1)
            result["original_A1"]=a1
            result["identity_confirmed"]=key.startswith(str(r["table_number"])) and r["table_name"] in key
            if not result["identity_confirmed"]:raise ValueError("Workbook internal title is not expected official table")
        RAW.mkdir(parents=True,exist_ok=True)
        path=RAW/f"2022_school_basic_table_{r['table_number']}_statInfId_{r['stat_inf_id']}.xlsx"
        path.write_bytes(b)
        result["sha256"]=hashlib.sha256(b).hexdigest()
        result["bytes"]=len(b);result["archive_path"]=str(path.relative_to(ROOT))
        r["original_archived"]=True;r["original_sha256"]=result["sha256"];r["original_bytes"]=result["bytes"]
        r["original_archive_path"]=result["archive_path"]
    except Exception as e:
        result["error"]=type(e).__name__+": "+str(e)[:300]
    results.append(result)
    print(json.dumps({k:result[k] for k in ("school","stat_inf_id","http","identity_confirmed","bytes","error") if k in result},ensure_ascii=False))
summary={"schema":"c01_fy2022_school_basic_48_75_original_excel_archives_v1","recorded_at_jst":now,
         "source_worksheets":results,"complete":len(results)==2 and all(r["identity_confirmed"] and r["archive_path"] for r in results),
         "statistical_analysis":"NOT_PERFORMED","school_stage_crosswalk_status":"HOLD"}
OUT.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
raw["recorded_at_jst"]=now;raw["claims_status"]="TWO_OFFICIAL_XLSX_ARCHIVED_AND_IDENTITY_VERIFIED" if summary["complete"] else "PARTIAL_OR_FAILED"
REG.write_text(json.dumps(raw,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if not summary["complete"]:raise SystemExit("2022 school-only original workbook acquisition failed")
