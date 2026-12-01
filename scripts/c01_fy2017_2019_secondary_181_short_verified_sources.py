#!/usr/bin/env python3
"""Bounded C01 archive: 2017–2019 secondary school first-stage table 181.

2018/2019 file IDs are independently sourced from exact e-Stat metadata.
2017 is discovered ONLY from its official category URL; never interpolate IDs.
Max 3 categories/downloads; 9s connection+read request timeouts, no retries.
No claims about complete owner-stage source crosswalk or rate analysis.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlparse,parse_qs
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]; META=ROOT/"data/metadata/c01"
SRC=META/"c01_fy2017_2021_school_basic_20_official_category_targets_20261201.json"
OUT=META/"c01_fy2017_2019_secondary_181_original_short_archive_20261201.json"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
targets=json.loads(SRC.read_text(encoding="utf-8"))
cat={int(z["fiscal_year"]):z["official_listing_url"] for z in targets["entries"] if z["school"]=="secondary_school_early"}
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
session=requests.Session();session.headers.update({"User-Agent":"Mozilla/5.0 (research source audit)", "Accept":"text/html,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
def parse_book(binary):
    with zipfile.ZipFile(io.BytesIO(binary)) as z:
        if z.testzip():raise ValueError("Invalid XLSX ZIP member")
        doc=ET.fromstring(z.read("xl/workbook.xml"))
        sheetnames=[x.attrib["name"] for x in doc.findall(NS+"sheets/"+NS+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(x.text or "" for x in r.iter(NS+"t")) for r in root.findall(NS+"si")]
        preview=[]
        for k,name in enumerate(sheetnames,1):
            path=f"xl/worksheets/sheet{k}.xml"
            if path not in z.namelist():raise ValueError("Missing worksheet")
            root=ET.fromstring(z.read(path)); cells={}
            for c in root.iter(NS+"c"):
                addr=c.attrib.get("r",""); match=re.search(r"\d+$",addr)
                if not match or int(match.group())>10:continue
                val=c.find(NS+"v")
                text=val.text if val is not None else None
                if c.attrib.get("t")=="inlineStr":
                    text="".join(t.text or "" for t in c.iter(NS+"t"))
                if c.attrib.get("t")=="s" and text and text.isdigit():
                    text=shared[int(text)] if int(text)<len(shared) else None
                if text is not None:cells[addr]=str(text)[:140]
            preview.append({"sheet":name,"first_10_rows":cells})
        return preview
previous=json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"entries":[]}
verified_cache={r["fiscal_year"]:r for r in previous["entries"] if r.get("archive_path") and r.get("original_source_sha256")}
rows=[]
for y in (2017,2018,2019):
    item={"fiscal_year":y,"table_number":"181","expected_title":"前期課程の学年別生徒数",
          "official_category_url":cat[y],
          "official_file_id":{2018:"000031776496",2019:"000031893856"}.get(y),
          "original_source_sha256":None,"archive_path":None,"original_bytes":None,"sheets":[],
          "status":"HOLD","error":None,"recorded_at_jst":now}
    cached=verified_cache.get(y)
    if cached:
        path=ROOT/cached["archive_path"]
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==cached["original_source_sha256"]:
            rows.append(cached)
            print(json.dumps({"year":y,"reused_original":True,"sha256":cached["original_source_sha256"]},ensure_ascii=False),flush=True)
            continue
    try:
        if y==2017:
            page=session.get(cat[y],timeout=(6,9))
            item["official_category_http"]=page.status_code
            page.raise_for_status()
            soup=BeautifulSoup(page.text,"html.parser")
            matches=[(a.get("data-value"),a.get_text(" ",strip=True))
                     for a in soup.select("a[data-value]")
                     if re.sub(r"\s|　","",a.get_text(" ",strip=True))=="前期課程の学年別生徒数"
                     and re.fullmatch(r"\d{10,14}",a.get("data-value",""))]
            item["official_exact_text_candidates"]=matches
            unique=set(x[0] for x in matches)
            if len(unique)!=1:raise ValueError("2017 official exact table181 file ID not unique")
            item["official_file_id"]=next(iter(unique))
        file_id=item["official_file_id"]
        item["official_metadata_url"]=f"https://www.e-stat.go.jp/stat-search/files?stat_infid={file_id}"
        item["official_download_url"]=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={file_id}&fileKind=0"
        response=session.get(item["official_download_url"],timeout=(6,12))
        item["download_http"]=response.status_code;response.raise_for_status()
        blob=response.content
        sheets=parse_book(blob)
        first=sheets[0]["first_10_rows"]
        headers=" ".join(str(v) for k,v in first.items() if re.search(r"[12]$",k))
        # The 2017–2019 tables can have titles split with phonetic readings.
        valid_table=any(re.search(r"(^|\D)181(\D|$)",str(v)) for v in first.values())
        valid_stages=("前期課程" in headers or all(c in headers for c in ("前","期","課","程")))
        item["title_source_cells"]={k:v for k,v in first.items() if k.endswith("1") or k.endswith("2")}
        item["sheets"]=sheets
        if not valid_table or not valid_stages:raise ValueError("Original XLSX lacks 181 + first-stage table header")
        RAW.mkdir(parents=True,exist_ok=True)
        target=RAW/f"{y}_secondary_school_early_statInfId_{file_id}_original.xlsx"
        target.write_bytes(blob)
        item["archive_path"]=str(target.relative_to(ROOT))
        item["original_source_sha256"]=hashlib.sha256(blob).hexdigest()
        item["original_bytes"]=len(blob)
        item["status"]="ORIGINAL_XLSX_VERIFIED_TABLE_181_SOURCE_ONLY__STAGE_COUNTS_NOT_YET_ADOPTED"
    except Exception as exc:
        item["error"]=type(exc).__name__+": "+str(exc)[:280]
    rows.append(item)
    print(json.dumps({"year":y,"file_id":item["official_file_id"],"status":item["status"],
                      "sheets":len(item["sheets"]),"error":item["error"]},ensure_ascii=False),flush=True)
result={"schema":"c01_fy2017_2019_secondary_first_stage_181_bounded_source_archive_v1",
        "recorded_at_jst":now,"entries":rows,
        "verified_original_count":sum(bool(v["archive_path"]) for v in rows),
        "year_count":3,"all_verified":all(v["archive_path"] for v in rows),
        "request_bound":"At most 4 HTTP requests, each 6+12s timeout, no retries",
        "source_scope":"SECONDARY_SCHOOL_FIRST_STAGE_SOURCE_ARCHIVAL_ONLY",
        "analysis_adoption":"HOLD_OWNERSHIP_STAGE_RECONCILIATION_AND_2020_22_DEFINITION"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
