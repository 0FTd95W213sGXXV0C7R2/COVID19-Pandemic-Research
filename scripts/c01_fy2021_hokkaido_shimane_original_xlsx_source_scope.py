#!/usr/bin/env python3
"""C01 FY2021 source-level discovery for Shimane and Hokkaido.
Exact original XLSX byte SHA and direct owner-grade cells are mandatory.
No arithmetic residual is admitted as a directly published owner-grade.
"""
import hashlib,io,json,re,ssl,urllib.request,zipfile
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2021"
REG=META/"c01_fy2021_national_five_school_original_source_targets_20261201.json"
DEST=META/"c01_fy2021_hokkaido_shimane_compulsory_original_xlsx_source_scope_20261201.json"
REPORT=ROOT/"docs/C01_FY2021_HOKKAIDO_SHIMANE_NATIONAL_GRADE_ORIGINAL_XLSX_SOURCE_20261201.md"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
reg=json.loads(REG.read_text(encoding="utf-8"))
out={"schema":"c01_fy2021_hokkaido_shimane_xlsx_original_discovery_v1","recorded_at_jst":now,"sources":[],
     "errors":[],"success_downloads":0,"fully_verified_national_grade_school_sources":0,
     "promote_C01_owner_stage_cases":0,"source_gate_direct_unchanged":52,"source_gate_held_unchanged":12}
def pull(url):
    req=urllib.request.Request(url,headers={"User-Agent":"C01-Education-Original-Statistical-Audit/1.0"})
    with urllib.request.urlopen(req,timeout=24,context=ssl.create_default_context()) as resp:
        return resp.read(4*1024*1024+1)
def inspect(data,region):
    N={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    summary=[]
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si",N):
                strings.append("".join(x.text or "" for x in si.findall(".//m:t",N)))
        for sheet in sorted(x for x in z.namelist() if re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml",x)):
            root=ET.fromstring(z.read(sheet))
            rows=[];labels=[];sheet_owner=False;grade=False
            for row in root.findall(".//m:sheetData/m:row",N):
                r=int(row.attrib.get("r","0"));cells={}
                for c in row.findall("m:c",N):
                    ref=c.attrib.get("r");typ=c.attrib.get("t","")
                    v=c.find("m:v",N)
                    if typ=="inlineStr":value="".join(x.text or "" for x in c.findall(".//m:is/m:t",N))
                    elif v is None or v.text is None:continue
                    elif typ=="s":value=strings[int(v.text)]
                    else:value=v.text
                    if value.strip():cells[ref]=value.strip()
                if not cells:continue
                if any("国立" in v or "国　立" in v or "国 立" in v for v in cells.values()):sheet_owner=True
                if any("学年" in v or "学 年" in v or "学　年" in v for v in cells.values()):grade=True
                if r<=10 or any(("国立" in v or "国　立" in v or "学年別児童" in v or "釧路" in v or "松江" in v) for v in cells.values()):
                    if len(labels)<20:labels.append({"row":r,"cells":dict(list(cells.items())[:55])})
                rows.append((r,cells))
            candidate=(sheet_owner and grade) or (region=="Hokkaido" and grade)
            if candidate:
                # Preserve up to ten exact source rows starting at first data row,
                # without presupposing a row number or owner columns.
                excerpt=[{"row":n,"cells":dict(list(vals.items())[:55])} for n,vals in rows if n>=4][:9]
                summary.append({"sheet":sheet,"owner_label":sheet_owner,"grade_label":grade,
                                "first_data_rows":excerpt,"headings":labels[:12],
                                "total_rows":len(rows)})
    return summary
for region in ("Hokkaido","Shimane"):
    target=next(x for x in reg["source_candidates"] if x["region"]==region)
    entry={"region":region,"url":target["grade_source_url"],"archive_path":None,
           "sha256":None,"bytes":None,"candidate_source_sheets":[],"download_status":"HOLD","errors":[]}
    try:
        data=pull(entry["url"])
        if not 0<len(data)<=4*1024*1024 or not zipfile.is_zipfile(io.BytesIO(data)):
            raise ValueError("Invalid XLSX original source body or oversized")
        raw=RAW/("2021_"+region.lower()+"_national_compulsory_original.xlsx")
        RAW.mkdir(parents=True,exist_ok=True)
        raw.write_bytes(data)
        entry["archive_path"]=str(raw.relative_to(ROOT))
        entry["sha256"]=hashlib.sha256(data).hexdigest()
        entry["bytes"]=len(data)
        entry["candidate_source_sheets"]=inspect(data,region)
        entry["download_status"]="PASS_ORIGINAL_XLSX_SHA_ARCHIVED__GRADE_SOURCE_SCOPE_PENDING"
        out["success_downloads"]+=1
    except Exception as e:
        entry["errors"].append(str(e));out["errors"].append(region+": "+str(e))
    out["sources"].append(entry)
DEST.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# FY2021 Hokkaido and Shimane original owner-grade XLSX scope","",
       "JST record: "+now,"Original XLSX files SHA archived: "+str(out["success_downloads"])+"/2",
       "C01 complete national stage source cases unchanged: 52/64 direct, 12 HOLD",""]
for item in out["sources"]:
    lines+=["## "+item["region"],"Original URL: "+item["url"],
            "SHA256: "+str(item["sha256"]),
            "Candidate grade/owner sheets: "+str(len(item["candidate_source_sheets"])),""]
    for sheet in item["candidate_source_sheets"][:4]:
        lines+=["### "+sheet["sheet"],"Owner label present: "+str(sheet["owner_label"]),
                "First source row excerpt: "+json.dumps(sheet["first_data_rows"][:2],ensure_ascii=False)]
lines+=["","No C01 grade-source promotion before a national owner grade row is independently verified and all five schools covered."]
if out["errors"]:lines+=["","Errors"]+["- "+e for e in out["errors"]]
REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":now,"downloads":out["success_downloads"],"errors":out["errors"],
                  "sources":[{"region":x["region"],"sha256":x["sha256"],"candidate_sheets":len(x["candidate_source_sheets"])} for x in out["sources"]]},ensure_ascii=False))
if out["success_downloads"]!=2:raise SystemExit(1)
