#!/usr/bin/env python3
"""Archive Shimane Prefecture FY2019 original school survey workbook and identify
whether national compulsory school pupil grade rows are directly published.
No extrapolated residual can be recorded as an original grade source.
"""
import hashlib
import io
import json
import re
import ssl
import unicodedata
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
URL="https://pref.shimane-toukei.jp/upload/user/00020961-lNdYd0.xlsx"
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/shimane_prefecture/2019_compulsory_school_original.xlsx"
OUT=META/"c01_fy2019_shimane_prefecture_compulsory_original_xlsx_discovery_20261201.json"
DOC=ROOT/"docs/C01_FY2019_SHIMANE_PREFECTURE_COMPULSORY_SOURCE_DISCOVERY_20261201.md"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
source={"schema":"c01_fy2019_shimane_prefecture_compulsory_school_original_workbook_discovery_v1",
        "recorded_at_jst":now,"official_url":URL,
        "landing_page":"https://pref.shimane-toukei.jp/index.php?view=20948",
        "title":"令和元年度 学校調査（義務教育学校）その１（市町村別学校数～へき地等指定学校の児童生徒数）",
        "sha256":None,"bytes":None,"archive_path":str(RAW.relative_to(ROOT)),
        "sheets":[],"numeric_original_national_grade_direct_source_identified":False,
        "source_stage_global_gate":"48/64 direct, 16 hold","errors":[]}
try:
    request=urllib.request.Request(URL,headers={"User-Agent":"C01-PrimarySourceResearch/1.0"})
    with urllib.request.urlopen(request,timeout=25,context=ssl.create_default_context()) as response:
        data=response.read(4*1024*1024+1)
    assert 0<len(data)<=4*1024*1024 and zipfile.is_zipfile(io.BytesIO(data)),"Not a bounded official xlsx"
    RAW.parent.mkdir(parents=True,exist_ok=True);RAW.write_bytes(data)
    source["sha256"]=hashlib.sha256(data).hexdigest();source["bytes"]=len(data)
    ns={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        ss=[]
        if "xl/sharedStrings.xml" in z.namelist():
            xml=ET.fromstring(z.read("xl/sharedStrings.xml"))
            ss=["".join(t.text or "" for t in si.findall(".//x:t",ns)) for si in xml.findall("x:si",ns)]
        sheetfiles=[x for x in z.namelist() if re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml",x)]
        for f in sheetfiles:
            doc=ET.fromstring(z.read(f));rows=[]
            for row in doc.findall(".//x:sheetData/x:row",ns):
                values={}
                for cell in row.findall("x:c",ns):
                    v=cell.find("x:v",ns); t=cell.attrib.get("t"); ref=cell.attrib.get("r")
                    if t=="inlineStr":value="".join(e.text or "" for e in cell.findall(".//x:is/x:t",ns))
                    elif v is not None and v.text is not None:value=ss[int(v.text)] if t=="s" else v.text
                    else:continue
                    value=unicodedata.normalize("NFKC",str(value)).strip()
                    if value:values[ref]=value
                if values:rows.append({"n":int(row.attrib["r"]),"cells":values})
            interesting=[]
            for j,r in enumerate(rows):
                text=" ".join(r["cells"].values())
                if any(word in text for word in ("学年別児童生徒数","国  立","国立","義務教育学校","747","学年別")):
                    for sub in rows[max(0,j-1):min(len(rows),j+2)]:
                        if sub["n"] not in [q["n"] for q in interesting]:interesting.append(sub)
                if len(interesting)>28:break
            source["sheets"].append({"sheet_xml":f,"row_count":len(rows),"first_rows":rows[:6],
                                    "near_target_rows":interesting[:28],
                                    "candidate_747_rows":[r for r in rows if any(str(v)=="747" for v in r["cells"].values())][:8],
                                    "candidate_grade_row_national":None})
except Exception as ex:
    source["errors"].append(type(ex).__name__+": "+str(ex))
source["passed_archive"]=bool(source["sha256"] and source["sheets"] and not source["errors"])
OUT.write_text(json.dumps(source,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# Shimane FY2019 original compulsory school grade workbook discovery","",
       "Recorded JST: "+now,"Source: "+URL,
       "SHA256: "+str(source["sha256"]),
       "Archive PASS: "+str(source["passed_archive"]),
       "Original national 9-grade row directly verified: NO (discovery stage).",
       "","## Workbook sheet list and inspected matching rows"]
for sheet in source["sheets"]:
    lines+=["","### "+sheet["sheet_xml"]+" ("+str(sheet["row_count"])+" rows)"]
    for row in sheet["near_target_rows"][:10]:lines.append("- "+str(row["n"])+": "+json.dumps(row["cells"],ensure_ascii=False)[:450])
lines+=["","No grade-based C01 gate changes. Still 48/64 direct and 16 HOLD."]
if source["errors"]:lines+=["","Errors:"]+["- "+e for e in source["errors"]]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"passed":source["passed_archive"],"sha":source["sha256"],"sheets":len(source["sheets"]),"error":source["errors"],"JST":now},ensure_ascii=False))
if not source["passed_archive"]:raise SystemExit(1)
