#!/usr/bin/env python3
"""Verify FY2022 School Basic table135 source by original government XLSX A1.

The initially probed e-Stat identifier is NOT accepted until the original
download internal title and year match table135; other IDs are not guessed.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
REG=M/"c01_fy2022_school_basic_stage_exact_worksheet_candidate_register_20261201.json"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
candidate="000032264820"
url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={candidate}&fileKind=0"
out={"schema":"c01_fy2022_schoolbasic_highschool135_source_identity_v1","recorded_at_jst":NOW,
     "candidate_probed":candidate,"download_url":url,"original_title_match":False,
     "original_workbook_SHA256":None,"archived":False,"error":None}
try:
 s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
 resp=s.get(url,timeout=40);out["http"]=resp.status_code;resp.raise_for_status()
 blob=resp.content
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
   if z.testzip() is not None:raise ValueError("xlsx ZIP corrupt")
   ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
   xml=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
   v=next((c for c in xml.iter(ns+"c") if c.get("r")=="A1"),None)
   if v is None:raise ValueError("no original XLSX A1")
   text="".join(n.text or "" for n in v.iter(ns+"t"))
   if not text:
       x=v.find(ns+"v")
       text=x.text or "" if x is not None else ""
       if v.get("t")=="s" and text.isdigit():
          shared=ET.fromstring(z.read("xl/sharedStrings.xml")).findall(ns+"si")
          text="".join(n.text or "" for n in shared[int(text)].iter(ns+"t"))
   normalized=re.sub(r"\s|　","",text)
   out["source_workbook_A1"]=text[:200]
   out["original_title_match"]=bool(re.search(r"^135",normalized) and "学年別生徒数" in normalized)
   if not out["original_title_match"]:raise ValueError("Official workbook ID did not open table135; no archive promoted")
 raw=ROOT/"data/raw/education/c01/school_basic_2022_stage_tables"/f"2022_school_basic_table_135_statInfId_{candidate}.xlsx"
 raw.parent.mkdir(parents=True,exist_ok=True)
 raw.write_bytes(blob)
 out["archive_path"]=str(raw.relative_to(ROOT))
 out["original_workbook_SHA256"]=hashlib.sha256(blob).hexdigest()
 out["original_workbook_bytes"]=len(blob);out["archived"]=True
 registry=json.loads(REG.read_text(encoding="utf-8"))
 target=next(t for t in registry["tables"] if t["school"]=="high_school")
 target.update({"table_number":"135","table_name":"学年別生徒数","stat_inf_id":candidate,"id_verified":True,
  "id_source":"official_e-stat_original_XLSX_A1_table135_header","registered_but_original_excel_not_archived":False})
 registry["source_status"]="FOUR_STAGE_CANDIDATES_SOURCE_IDENTITIES_VERIFIED"
 registry["recorded_at_jst"]=NOW
 REG.write_text(json.dumps(registry,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
except Exception as e:
 out["error"]=type(e).__name__+": "+str(e)[:300]
(M/"c01_fy2022_school_basic_table135_exact_source_identity_20261201.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(out,ensure_ascii=False))
if not out["archived"]:raise SystemExit("High-school table 135 workbook identity is unverified")
