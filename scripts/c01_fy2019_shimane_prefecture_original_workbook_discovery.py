#!/usr/bin/env python3
"""C01 FY2019 Shimane Prefecture historical School Basic Survey original workbook discovery.

Read XLSX original OOXML with stdlib only; locate owner-grade tables by
sheet labels and numeric row cells. Never promote grade data from a residual.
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
RAW=ROOT/"data/raw/education/c01/shimane_prefecture"
OUT=BASE/"c01_fy2019_shimane_prefecture_compulsory_unpublished_original_xlsx_discovery_20261201.json"
DOC=ROOT/"docs/C01_FY2019_SHIMANE_PREF_COMPULSORY_ORIGINAL_XLSX_DISCOVERY_20261201.md"
URL="https://pref.shimane-toukei.jp/upload/user/00020961-lNdYd0.xlsx"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
data={"schema":"c01_fy2019_shimane_compulsory_unpublished_original_workbook_discovery_v1",
"recorded_at_jst":JST,"official_original_xlsx":URL,
"official_landing_page":"https://pref.shimane-toukei.jp/index.php?view=20948",
"original_table_title":"学校調査（義務教育学校）その１（市町村別学校数～へき地等指定学校の児童生徒数）",
"original_sha256":None,"original_bytes":None,"original_archive_path":None,
"sheets":[],"candidate_school_owner_grades":[],"direct_national_grade_9_validated":False,
"direct_stage_full_denominator_2019_verified":False,"coverage_gate_unchanged":"48_DIRECT_16_HOLD",
"errors":[]}
def request(url):
    req=urllib.request.Request(url,headers={"User-Agent":"C01-Education-PrimarySource-Audit/1.0"})
    with urllib.request.urlopen(req,timeout=28,context=ssl.create_default_context()) as response:
        payload=response.read(3*1024*1024+1)
    return payload
try:
    payload=request(URL)
    if not (0<len(payload)<=3*1024*1024 and zipfile.is_zipfile(io.BytesIO(payload))):
        raise ValueError("Invalid original XLSX or over 3 MiB")
    RAW.mkdir(parents=True,exist_ok=True)
    p=RAW/"2019_shimane_compulsory_education_school_survey_original.xlsx"
    p.write_bytes(payload)
    data["original_sha256"]=hashlib.sha256(payload).hexdigest()
    data["original_bytes"]=len(payload)
    data["original_archive_path"]=str(p.relative_to(ROOT))
    N={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            shared=ET.fromstring(z.read("xl/sharedStrings.xml"))
            for term in shared.findall("x:si",N):
                strings.append("".join(t.text or "" for t in term.findall(".//x:t",N)))
        for sheet_name in sorted(x for x in z.namelist() if re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml",x)):
            doc=ET.fromstring(z.read(sheet_name))
            cells={}
            for c in doc.findall(".//x:sheetData/x:row/x:c",N):
                ref=c.attrib.get("r","")
                kind=c.attrib.get("t","")
                value=c.find("x:v",N)
                if kind=="inlineStr":
                    txt="".join(t.text or "" for t in c.findall(".//x:is/x:t",N))
                elif value is not None and value.text is not None:
                    txt=strings[int(value.text)] if kind=="s" else value.text
                else:continue
                if txt.strip():cells[ref]=txt.strip()
            interesting=[]
            groups={}
            for ref,value in cells.items():
                m=re.fullmatch(r"([A-Z]+)([0-9]+)",ref)
                if not m:continue
                groups.setdefault(int(m.group(2)),[]).append((m.group(1),value))
            for row,values in sorted(groups.items()):
                matched=any(re.search(r"国\s*立|国立|学年別|児童生徒数|義務教育学校|計",value) for _,value in values)
                if row<=8 or matched:
                    interesting.append({"row":row,"cells":dict(values[:40])})
            sheet={"sheet_path":sheet_name,"populated_cells":len(cells),
                   "source_rows":len(groups),"notable_rows":interesting[:45],
                   "has_national_owner_label":any("国立" in v or re.search(r"国\s+立",v) for v in cells.values()),
                   "has_grade_word":any("学年" in v for v in cells.values())}
            data["sheets"].append(sheet)
            if sheet["has_national_owner_label"] and sheet["has_grade_word"]:
                data["candidate_school_owner_grades"].append(sheet_name)
    data["download_success"]=True
except Exception as exc:
    data["download_success"]=False
    data["errors"].append(type(exc).__name__+": "+str(exc))
OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2019 Shimane Prefecture original compulsory school workbook discovery","",
       "Recorded JST: "+JST,"Official source: "+URL,
       "Original SHA256: "+str(data["original_sha256"]),
       "Archive: "+str(data["original_archive_path"]),
       "Workbook sheets: "+str(len(data["sheets"])),
       "Direct national-owner grade verified: false (requires explicit original nine numeric grade cells)",
       ""]
for x in data["sheets"]:
    lines += ["## "+x["sheet_path"],"Native owner label: "+str(x["has_national_owner_label"]),
              "Grade label: "+str(x["has_grade_word"])]
    for row in x["notable_rows"][:15]:
        lines += [f'- row {row["row"]}: '+json.dumps(row["cells"],ensure_ascii=False)]
    lines.append("")
lines+=["Source scope is only the 2019 Shimane prefecture workbook; no 64-case source gate promotion.",
        "Full C01 stage independent source coverage remains 48/64 direct and 16 held."]
if data["errors"]:lines+=["Errors:"]+["- "+e for e in data["errors"]]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":JST,"source_pass":data["download_success"],
"original_sha":data["original_sha256"],"sheets":len(data["sheets"]),
"national_owner_grade_candidate_sheets":data["candidate_school_owner_grades"],
"errors":data["errors"]},ensure_ascii=False))
if not data["download_success"]:raise SystemExit(1)
