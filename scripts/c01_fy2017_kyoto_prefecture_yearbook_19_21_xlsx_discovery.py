#!/usr/bin/env python3
"""Archive Kyoto Prefecture 2017 statistical yearbook 19-21 original XLSX.
Use only Python standard library ZIP/XML to inspect workbook. No inferred
owner grade values are authorized from this exploratory original archive.
"""
import hashlib
import io
import json
import re
import ssl
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/kyoto_prefecture"
SOURCE="https://www.pref.kyoto.jp/tokei/yearly/tokeisyo/ts2017/documents/tokeisyo2017a1921.xlsx"
OUT=BASE/"c01_fy2017_kyoto_prefecture_yearbook_19_21_original_xlsx_discovery_20261201.json"
DOCUMENT=ROOT/"docs/C01_FY2017_KYOTO_PREFECTURE_YEARBOOK_19_21_XLSX_DISCOVERY_20261201.md"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
result={"schema":"c01_fy2017_kyoto_prefecture_original_yearbook_grade_workbook_discovery_v1",
        "recorded_at_jst":JST,"source_url":SOURCE,
        "source_landing_page":"https://www.pref.kyoto.jp/tokei/yearly/tokeisyo/ts2017/tokeisyo201719.html",
        "table":"19-21 義務教育学校の学年別児童生徒数",
        "download_status":"HOLD","sha256":None,"bytes":None,
        "worksheets":[],"detected_grade_cells_direct":[],
        "whole_nine_grade_2017_national_owner_status":"HOLD_PENDING_EXPLICIT_ORIGINAL_ROW",
        "global_c01_independent_denominator_gate":"46/64 DIRECT; 18 HOLD",
        "errors":[]}
try:
    req=urllib.request.Request(SOURCE,headers={"User-Agent":"C01-Research-PrimarySourceAudit/1.0"})
    with urllib.request.urlopen(req,timeout=22,context=ssl.create_default_context()) as f:
        data=f.read(2*1024*1024+1)
    assert 0 < len(data) <= 2*1024*1024 and zipfile.is_zipfile(io.BytesIO(data)), "Invalid or oversized xlsx workbook"
    RAW.mkdir(parents=True,exist_ok=True)
    destination=RAW/"2017_yearbook_19_21_compulsory_grade_original.xlsx"
    destination.write_bytes(data)
    result["sha256"]=hashlib.sha256(data).hexdigest()
    result["bytes"]=len(data)
    result["archive_path"]=str(destination.relative_to(ROOT))
    z=zipfile.ZipFile(io.BytesIO(data))
    NS={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    strings=[]
    if "xl/sharedStrings.xml" in z.namelist():
        s=ET.fromstring(z.read("xl/sharedStrings.xml"))
        for item in s.findall("x:si",NS):
            strings.append("".join(t.text or "" for t in item.findall(".//x:t",NS)))
    for name in sorted(n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml",n)):
        doc=ET.fromstring(z.read(name))
        scanned=[]
        for row in doc.findall(".//x:sheetData/x:row",NS):
            cells={}
            for cell in row.findall("x:c",NS):
                ref=cell.attrib.get("r")
                t=cell.attrib.get("t")
                v=cell.find("x:v",NS)
                if t=="inlineStr":
                    vstr="".join(s.text or "" for s in cell.findall(".//x:is/x:t",NS))
                elif v is not None and v.text is not None:
                    vstr=strings[int(v.text)] if t=="s" else v.text
                else:
                    continue
                if vstr.strip():
                    cells[ref]=vstr.strip()
            if cells and len(scanned)<95:
                scanned.append({"row":int(row.attrib.get("r","0")),"cells":cells})
        result["worksheets"].append({"sheet_path":name,"sample_rows":scanned})
    result["download_status"]="ORIGINAL_XLSX_SHA256_ARCHIVED_DISCOVERY_NOT_FULL_CENSUS"
except Exception as exc:
    result["errors"].append(type(exc).__name__+": "+str(exc))

result["passed_archive"]=bool(result["sha256"] and result["worksheets"] and not result["errors"])
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# Kyoto Prefecture FY2017 original school grade source discovery","",
       "Recorded JST: "+JST,"Source: "+SOURCE,
       "SHA256: "+str(result["sha256"]),"Download status: "+result["download_status"],
       "Archive passed: "+str(result["passed_archive"]),
       "","## Audited sheet samples"]
for w in result["worksheets"]:
    lines.append("### "+w["sheet_path"])
    for row in w["sample_rows"][:35]:
        lines.append("- Row "+str(row["row"])+": "+json.dumps(row["cells"],ensure_ascii=False))
lines+=["","No national owner school-stage coverage promotion by this exploratory script.",
        "Retain 46/64 direct and 18 held until a numeric original school or national row is verified."]
if result["errors"]:lines+=["","Errors:"]+["- "+e for e in result["errors"]]
DOCUMENT.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":JST,"sha":result["sha256"],"passed":result["passed_archive"],"sheets":len(result["worksheets"]),"error":result["errors"]},ensure_ascii=False))
if not result["passed_archive"]:raise SystemExit(1)
