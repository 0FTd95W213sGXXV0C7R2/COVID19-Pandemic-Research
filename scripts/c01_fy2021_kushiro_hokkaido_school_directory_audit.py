#!/usr/bin/env python3
"""C01 FY2021 Kushiro national compulsory school: independent Hokkaido school-list acquisition.
Never upgrade national stage coverage using all-owner municipality totals.
"""
import hashlib, io, json, re, ssl, urllib.request, zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"data/metadata/c01/c01_fy2021_kushiro_hokkaido_school_directory_original_20261202.json"
DOC=ROOT/"docs/C01_FY2021_KUSHIRO_HOKKAIDO_SCHOOL_LIST_SOURCE_AUDIT_20261202.md"
RAW=ROOT/"data/raw/education/c01/national_compulsory_2021/2021_hokkaido_school_directory_compulsory_original.xlsx"
URL="https://www.dokyoi.pref.hokkaido.lg.jp/fs/5/5/7/0/5/2/9/_/6%20%E7%BE%A9%E5%8B%99%E6%95%99%E8%82%B2%E5%AD%A6%E6%A0%A1%E3%81%AE%E9%83%A8.xlsx"
LANDING="https://www.dokyoi.pref.hokkaido.lg.jp/hk/ksk/chousatoukei/gakkou-ichiran/2021gakkou-i.html"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
res={"schema":"c01_fy2021_kushiro_school_directory_discovery_v1","recorded_at_jst":now,"year":2021,
 "school":"北海道教育大学附属釧路義務教育学校","original_url":URL,"landing_page":LANDING,
 "status":"HOLD_UNVERIFIED_NATIONAL_STAGE","source_sha256":None,"source_cells":[],
 "national_stage_verified":False,"direct_2021_1_to_6":None,"direct_2021_7_to_9":None,
 "official_2021_national_whole_school_total_from_prior_audit":586,
 "source_complete_cases_before_after":[62,62],"errors":[],"warnings":[]}
def normalized(s):return re.sub(r"\s+","",str(s or ""))
try:
 req=urllib.request.Request(URL,headers={"User-Agent":"Mozilla/5.0 (compatible; C01SchoolBasicAudit/1.0)"})
 with urllib.request.urlopen(req,timeout=22,context=ssl.create_default_context()) as f:
  blob=f.read(8*1024*1024+1)
 if len(blob)>8*1024*1024 or not zipfile.is_zipfile(io.BytesIO(blob)):raise ValueError("response is not a valid <=8MB XLSX")
 wb=load_workbook(io.BytesIO(blob),read_only=True,data_only=True)
 RAW.parent.mkdir(parents=True,exist_ok=True);RAW.write_bytes(blob)
 res["source_sha256"]=hashlib.sha256(blob).hexdigest()
 res["source_archive_path"]=str(RAW.relative_to(ROOT))
 res["sheets"]=wb.sheetnames
 matches=[]
 for ws in wb:
  for row in ws.iter_rows():
   cells=[(cell.coordinate,cell.value) for cell in row if cell.value is not None]
   if any("釧路" in normalized(v) and ("附属" in normalized(v) or "教育大学" in normalized(v)) for _,v in cells):
    record={"sheet":ws.title,"row":row[0].row,"cells":[{"cell":k,"value":str(v)} for k,v in cells][:55]}
    matches.append(record)
 res["source_cells"]=matches[:20]
 res["candidate_rows"]=len(matches)
 # A school list may contain the school's whole enrollment, without a stage split.
 # These cells must not be interpreted as separate grade populations automatically.
 res["status"]="ORIGINAL_SCHOOL_DIRECTORY_ARCHIVED__STAGE_DIRECT_NOT_AUTOMATICALLY_VERIFIED"
 res["warnings"].append("School directory rows are discovery evidence only. No grade source promotion without explicit FY2021 school-specific 1-6 and 7-9 original columns and independent numeric validation.")
 if not matches:res["warnings"].append("Kushiro school name not found in the parsed directory; source scope must be reviewed.")
except Exception as e:
 res["errors"].append(type(e).__name__+": "+str(e))
 res["status"]="HOLD_SOURCE_DOWNLOAD_OR_STRUCTURE_UNVERIFIED"
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2021 Kushiro national compulsory school: Hokkaido original school directory","",
 "Recorded (JST): "+now,"", "Original landing page: "+LANDING,"Original XLSX: "+URL,
 "Result: "+res["status"],"SHA256: "+str(res["source_sha256"]),
 "Candidate school rows: "+str(len(res["source_cells"])),
 "Direct national 1-6 / 7-9 from FY2021 original: NOT VERIFIED; 62/64 source completeness unchanged.","",
 "2021 MEXT national 5-school whole total=3,894; other four school-grade originals subtotal=3,308; Kushiro whole-school residual=586. This residual must never be used as directly observed stage populations.","",
 "## Candidate original rows"]
for row in res["source_cells"]:
 lines.append("- "+row["sheet"]+" row "+str(row["row"])+": "+json.dumps(row["cells"],ensure_ascii=False))
lines+=["","## Warnings and errors"]+["- "+s for s in res["warnings"]+res["errors"]]
lines+=["","No nonattendance rates, time trends, or causal analyses are authorized by this partial check."]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"status":res["status"],"sha":res["source_sha256"],"candidate_rows":len(res["source_cells"]),"errors":res["errors"]},ensure_ascii=False))
if res["errors"]:raise SystemExit(1)
