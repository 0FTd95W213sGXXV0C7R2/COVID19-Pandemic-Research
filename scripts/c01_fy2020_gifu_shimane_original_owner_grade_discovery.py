#!/usr/bin/env python3
"""2020 Gifu/Shimane School Basic Survey original XLS/XLSX acquisition and scope audit.
Do not infer national owner grade cells by subtraction; no C01 gate migration.
"""
import hashlib,io,json,re,ssl,urllib.request,zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/fy2020_prefecture_compulsory_originals"
IN=BASE/"c01_fy2020_national_four_school_original_source_targets_20261201.json"
OUT=BASE/"c01_fy2020_gifu_shimane_original_workbooks_acquisition_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2020_GIFU_SHIMANE_ORIGINAL_OWNER_GRADE_SOURCE_SCOPE_20261201.md"
src=json.loads(IN.read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
result={"schema":"c01_fy2020_gifu_shimane_original_owner_grade_discovery_v1","recorded_at_jst":now,
  "originals":[],"checks_total":0,"errors":[],"passed_acquisition":False,
  "fy2020_national_original_grade_all_4_schools_assembled":False,
  "C01_full_stage_direct_source_gate":50,"C01_full_stage_held":14,
  "no_rates_trends_or_causal_analysis":True}
def check(p,msg):
    result["checks_total"]+=1
    if not p:result["errors"].append(msg)
def colname(n):
    x=""
    while n:
        n,a=divmod(n-1,26)
        x=chr(65+a)+x
    return x
def summarize(rows,limit=26):
    selected=[]
    for ri,cells in rows:
        vals=[str(v) for v in cells.values()]
        important=any(re.search(r"国\s*立|義務教育学校|児童生徒数|学年別|岐阜市|松江市|前期課程",v) for v in vals)
        if important or (ri<=8 and len(selected)<limit):
            selected.append({"row":ri,"cells":dict(list(cells.items())[:48])})
        if len(selected)>=limit:break
    return selected
def inspect_xlsx(data):
    ns={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    out=[]
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            strings=["".join(t.text or "" for t in si.findall(".//x:t",ns)) for si in root.findall("x:si",ns)]
        names=sorted(n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml",n))
        for name in names:
            root=ET.fromstring(z.read(name))
            scanned=[];owner=False;grade=False;body=[]
            for row in root.findall(".//x:sheetData/x:row",ns):
                ri=int(row.attrib.get("r",0));cells={}
                for c in row.findall("x:c",ns):
                    ref=c.attrib.get("r","")
                    tp=c.attrib.get("t","")
                    v=c.find("x:v",ns)
                    if tp=="inlineStr":
                        txt="".join(t.text or "" for t in c.findall(".//x:is/x:t",ns))
                    elif v is not None and v.text is not None:
                        txt=strings[int(v.text)] if tp=="s" else v.text
                    else:continue
                    if txt.strip():cells[ref]=txt.strip()
                if cells:
                    values=list(cells.values())
                    if any("国立" in v or "国　立" in v for v in values):owner=True
                    if any("学年" in v or re.search(r"第[1-9１-９]学年",v) for v in values):grade=True
                    body.append((ri,cells))
            out.append({"sheet":name,"row_count":len(body),"owner_label_detected":owner,
                "grade_label_detected":grade,"original_row_excerpt":summarize(body)})
    return out
def inspect_xls(data):
    import xlrd
    book=xlrd.open_workbook(file_contents=data,on_demand=True)
    out=[]
    for sh in book.sheets():
        rows=[];owner=False;grade=False
        for i in range(sh.nrows):
            vals={}
            for j in range(min(sh.ncols,60)):
                value=sh.cell_value(i,j)
                if value=="" or value is None:continue
                string=str(int(value)) if isinstance(value,float) and value.is_integer() else str(value)
                vals[colname(j+1)+str(i+1)]=string
                if "国立" in string or "国　立" in string:owner=True
                if "学年" in string or re.search(r"第[1-9１-９]学年",string):grade=True
            if vals:rows.append((i+1,vals))
        out.append({"sheet":sh.name,"row_count":len(rows),"owner_label_detected":owner,
                    "grade_label_detected":grade,"original_row_excerpt":summarize(rows)})
    return out
for target in src["targets"]:
    name=target["region"].lower()
    ext=target["filetype"]
    url=target["source_url"]
    entry={"region":target["region"],"source_url":url,"official_page":target["published_page"],
           "original_sha256":None,"original_bytes":None,"archive_path":None,"sheets":[],
           "candidate_direct_national_grade_sheets":[],"original_acquisition_status":"HOLD","errors":[]}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"C01 Research Source Verification (Original Owner-Grade) 2026"})
        with urllib.request.urlopen(req,timeout=25,context=ssl.create_default_context()) as f:
            data=f.read(3*1024*1024+1)
        check(0<len(data)<=3*1024*1024,f"Original {name} workbook size invalid")
        if len(data)>3*1024*1024 or not data:raise ValueError("Workbook truncated, empty or oversized")
        if ext=="xlsx":
            check(zipfile.is_zipfile(io.BytesIO(data)),f"Original {name} is not valid ZIP-based XLSX")
            if not zipfile.is_zipfile(io.BytesIO(data)):raise ValueError("Invalid XLSX")
            parsed=inspect_xlsx(data)
        else:
            check(data.startswith(bytes.fromhex("D0CF11E0A1B11AE1")),f"Original {name} missing XLS CFB header")
            if not data.startswith(bytes.fromhex("D0CF11E0A1B11AE1")):raise ValueError("Invalid XLS")
            parsed=inspect_xls(data)
        RAW.mkdir(parents=True,exist_ok=True)
        outname=RAW/f"2020_{name}_compulsory_original.{ext}"
        outname.write_bytes(data)
        entry["archive_path"]=str(outname.relative_to(ROOT))
        entry["original_sha256"]=hashlib.sha256(data).hexdigest()
        entry["original_bytes"]=len(data)
        entry["sheets"]=parsed
        entry["candidate_direct_national_grade_sheets"]=[v["sheet"] for v in parsed
                        if v["owner_label_detected"] and v["grade_label_detected"]]
        entry["original_acquisition_status"]="PASS_ARCHIVED_SOURCE_SCOPE_ONLY"
    except Exception as exc:
        entry["errors"].append(type(exc).__name__+": "+str(exc))
        result["errors"].append(f"{name}: {type(exc).__name__}: {exc}")
    result["originals"].append(entry)
check(len(result["originals"])==2,"Exactly two government source workbooks expected")
check(all(x["original_sha256"] is not None for x in result["originals"]),
      "Both government originals must archive SHA256")
result["passed_acquisition"]=not result["errors"]
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2020 Shimane/Gifu compulsory-school original owner-grade discovery",
       "","JST: "+now,"Acquisition PASS: "+str(result["passed_acquisition"]),
       "Checks: "+str(result["checks_total"])+"; errors: "+str(len(result["errors"])),
       "","No national-grade stage verified by this exploratory acquisition. National FY2020 four-school source remains incomplete.",
       ""]
for orig in result["originals"]:
    lines.extend(["## "+orig["region"],
      "Official source: "+orig["source_url"],"SHA256: "+str(orig["original_sha256"]),
      "Source status: "+orig["original_acquisition_status"],
      "Sheets with both grade and national labels (candidates only): "+", ".join(orig["candidate_direct_national_grade_sheets"]),
      ""])
    for sh in orig["sheets"]:
        if sh["owner_label_detected"] and sh["grade_label_detected"]:
            lines+=["### "+sh["sheet"]]
            for row in sh["original_row_excerpt"][:12]:
                lines.append("- "+str(row["row"])+": "+json.dumps(row["cells"],ensure_ascii=False))
lines+=["","The prior C01 stage gate stays **50/64 direct, 14 HOLD**. The two workbook surveys are government publications of the same underlying School Basic Survey, not independent censuses."]
if result["errors"]:lines+=["","## Errors"]+["- "+e for e in result["errors"]]
DOC.parent.mkdir(parents=True,exist_ok=True)
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"passed":result["passed_acquisition"],"checks":result["checks_total"],
"files":[{"region":r["region"],"sha":r["original_sha256"],"sheets":len(r["sheets"]),"candidates":r["candidate_direct_national_grade_sheets"]} for r in result["originals"]],
"errors":result["errors"]},ensure_ascii=False))
if not result["passed_acquisition"]:raise SystemExit(1)
