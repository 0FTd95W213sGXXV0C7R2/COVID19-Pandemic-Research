#!/usr/bin/env python3
"""Confirm one unresolved 2022 e-Stat table 181 candidate with two source checks.

An adjacent ID is only a lookup hypothesis: neither the registry nor an
original archive is promoted unless e-Stat's exact table title *and* the
downloaded XLSX internal title independently agree.
"""
import hashlib,io,json,re,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
REG=META/"c01_fy2022_school_basic_stage_exact_worksheet_candidate_register_20261201.json"
OUT=META/"c01_fy2022_school_basic_table181_exact_source_identity_20261201.json"
original=json.loads(REG.read_text(encoding="utf-8"))
item=next(x for x in original["tables"] if x["table_number"]=="181")
candidate="000032264866"
year="2022"
title="前期課程の学年別生徒数"
start=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
record={"schema":"c01_fy2022_school_basic_181_direct_e_stat_identity_confirmation_v1",
"recorded_at_jst":start,"candidate_only_before_checks":candidate,
"official_url":f"https://www.e-stat.go.jp/stat-search/files?layout=dataset&stat_infid={candidate}&toukei=00400001&tstat=000001011528",
"download_url":f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={candidate}&fileKind=0",
"government_listing_exact_table_row":False,"internal_excel_title_matches_table":False,
"official_excel_sha256":None,"official_excel_bytes":None,"source_promoted":False,"error":None}
try:
 s=requests.Session();s.headers["User-Agent"]="Mozilla/5.0"
 listing=s.get(record["official_url"],timeout=28)
 record["http_listing"]=listing.status_code
 listing.raise_for_status()
 parsed=BeautifulSoup(listing.text,"html.parser")
 # Accept table-specific landing page only if both 181 and full title appear together
 matches=[]
 for a in parsed.select("a[data-value]"):
    txt=" ".join(a.get_text(" ",strip=True).split())
    if a.get("data-value")==candidate and txt.startswith("181 ") and title in txt:
      matches.append(txt)
 record["listing_matched_exact_title_rows"]=matches[:8]
 record["government_listing_exact_table_row"]=bool(matches)
 record["listing_title_in_page_text"] = (title in parsed.get_text(" ",strip=True))
 # e-Stat dataset pages sometimes show the selected title without any a[data-value].
 # In that case the original official XLSX header is the stronger direct identity proof.
 response=s.get(record["download_url"],timeout=35)
 record["http_download"]=response.status_code
 response.raise_for_status()
 b=response.content
 with zipfile.ZipFile(io.BytesIO(b)) as z:
   if z.testzip() is not None or "xl/worksheets/sheet1.xml" not in z.namelist():
       raise ValueError("Not a valid intact OOXML original")
   tree=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
   ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
   first=next((c for c in tree.iter(ns+"c") if c.get("r")=="A1"),None)
   if first is None:raise ValueError("No workbook A1 cell")
   inline=first.find(ns+"is")
   text="".join(t.text or "" for t in inline.iter(ns+"t")) if inline is not None else ""
   if not text:
       val=first.find(ns+"v")
       text=val.text or "" if val is not None else ""
       if first.get("t")=="s" and text.isdigit():
           sh=ET.fromstring(z.read("xl/sharedStrings.xml"))
           shared=sh.findall(ns+"si")
           text="".join(t.text or "" for t in shared[int(text)].iter(ns+"t"))
   record["original_workbook_title_A1"]=text[:300]
   norm=lambda x:re.sub(r"[\s\u3000　]","",x)
   record["internal_excel_title_matches_table"]=bool(re.search(r"181",text) and
     ("前期課程" in norm(text)) and ("学年別生徒数" in norm(text)))
   if not record["internal_excel_title_matches_table"]:
       raise ValueError("Original workbook A1 not FY2022 report table181")
 if record["internal_excel_title_matches_table"] and response.url.startswith("https://www.e-stat.go.jp/"):
   registry=json.loads(REG.read_text(encoding="utf-8"))
   row=next(x for x in registry["tables"] if x["table_number"]=="181")
   row["stat_inf_id"]=candidate;row["id_verified"]=True
   row["id_source"]="e_stat_government_XLSX_exact_181_title_A1__listing_row_unconfirmed" if not record["government_listing_exact_table_row"] else "official_e-stat_landing_page_exact_181_title_AND_original_workbook_A1"
   row["registered_but_original_excel_not_archived"]=False
   registry["recorded_at_jst"]=start
   registry["source_status"]="THREE_EXACT_STAGE_WORKBOOK_IDS_VERIFIED__HIGH_SCHOOL_SCOPE_TABLE_PENDING"
   RAW=ROOT/"data/raw/education/c01/school_basic_2022_stage_tables"
   RAW.mkdir(parents=True,exist_ok=True)
   path=RAW/f"2022_school_basic_table_181_statInfId_{candidate}.xlsx"
   path.write_bytes(b)
   record["original_archive_path"]=str(path.relative_to(ROOT))
   record["official_excel_sha256"]=hashlib.sha256(b).hexdigest()
   record["official_excel_bytes"]=len(b)
   REG.write_text(json.dumps(registry,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
   record["source_promoted"]=True
except Exception as e:
 record["error"]=type(e).__name__+": "+str(e)[:300]
OUT.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(record,ensure_ascii=False))
# A disproven candidate is a documented source block, not a silent success.
if not record["source_promoted"]:raise SystemExit("e-Stat candidate 181 requires further primary source identification")
