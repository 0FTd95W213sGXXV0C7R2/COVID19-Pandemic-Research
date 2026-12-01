#!/usr/bin/env python3
"""Save official FY2017–2021 School Basic Survey original XLSX for four school types.

Use only category-scoped government e-Stat listings and one *exact* table-title
match. Original internal Excel header must independently confirm the title.
Never infer a file identifier from number adjacency; failed discoveries stay HOLD.
Do not perform incidence/rate or policy-effect analysis.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01"
REG=M/"c01_fy2017_2021_school_basic_20_official_category_targets_20261201.json"
OUT=M/"c01_fy2017_2021_school_basic_20_original_excel_sha_archive_20261201.json"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
idx=json.loads(REG.read_text(encoding="utf-8"))
s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
def norm(t):return re.sub(r"\s|　","",t)
def cell_text(c,shared):
    v=c.find(ns+"v");val=v.text if v is not None else None
    if c.get("t")=="inlineStr":
        item=c.find(ns+"is")
        val="".join(v.text or "" for v in item.iter(ns+"t")) if item is not None else val
    if val is not None and c.get("t")=="s" and val.isdecimal():
        val=shared[int(val)] if int(val)<len(shared) else None
    return val
def inspect(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip():raise ValueError("Bad OOXML original ZIP member")
        if not {"[Content_Types].xml","xl/workbook.xml","xl/worksheets/sheet1.xml"}.issubset(z.namelist()):
            raise ValueError("Downloaded file is not intact OOXML XLSX")
        root=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.get("name") for x in root.findall(ns+"sheets/"+ns+"sheet")]
        if not names:raise ValueError("Original workbook has no worksheet")
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            ss=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(x.text or "" for x in r.iter(ns+"t")) for r in ss.findall(ns+"si")]
        worksheets=[]
        for i,name in enumerate(names,1):
            path=f"xl/worksheets/sheet{i}.xml"
            if path not in z.namelist():raise ValueError("Missing original sheet XML "+path)
            sh=ET.fromstring(z.read(path));rows={}
            for c in sh.iter(ns+"c"):
                a=c.get("r","");digit=re.search(r"\d+$",a)
                if not digit or int(digit.group())>10:continue
                value=cell_text(c,shared)
                if value is not None:rows[a]=str(value)[:150]
            worksheets.append({"name":name,"original_top10_cells":rows})
        return worksheets
items=[]
for rec in idx["entries"]:
    y=rec["fiscal_year"];school=rec["school"]
    expected=rec["expected_exact_table_title"]
    o={"fiscal_year":y,"school":school,"source_category":rec["official_listing_url"],
       "expected_exact_title":expected,"file_id":None,"original_a1":None,
       "sha256":None,"original_bytes":None,"archive_path":None,
       "sheets":[],"status":"HOLD","errors":[]}
    try:
        listing=s.get(rec["official_listing_url"],timeout=25)
        o["listing_http"]=listing.status_code
        o["listing_html_sha256"]=hashlib.sha256(listing.content).hexdigest()
        listing.raise_for_status()
        parsed=BeautifulSoup(listing.text,"html.parser")
        candidates=[]
        for a in parsed.select("a[data-value]"):
            sid=a.get("data-value","")
            title=" ".join(a.get_text(" ",strip=True).split())
            if re.fullmatch(r"\d{10,14}",sid) and norm(title)==norm(expected):
                candidates.append({"id":sid,"title":title})
        o["exact_listing_candidates"]=candidates
        o["official_link_candidates_for_title"]=[{"text":" ".join(a.get_text(" ",strip=True).split())[:140],"data_value":a.get("data-value")} for a in parsed.select("a[data-value]") if norm(expected) in norm(a.get_text(" ",strip=True))][:16]
        unique=set(x["id"] for x in candidates)
        if len(unique)!=1:raise ValueError("Official category has "+str(len(unique))+" exact "+expected+" file IDs")
        ident=next(iter(unique));o["file_id"]=ident
        url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ident}&fileKind=0"
        o["original_download_url"]=url
        dl=s.get(url,timeout=40)
        o["download_http"]=dl.status_code
        dl.raise_for_status()
        sheets=inspect(dl.content)
        a1=sheets[0]["original_top10_cells"].get("A1","")
        o["original_a1"]=a1
        if norm(expected) not in norm(a1):
            raise ValueError("Official XLSX A1 does not contain exact expected table title: "+a1[:100])
        o["sheets"]=sheets
        RAW.mkdir(parents=True,exist_ok=True)
        filepath=RAW/f"{y}_{school}_statInfId_{ident}_original.xlsx"
        filepath.write_bytes(dl.content)
        o["sha256"]=hashlib.sha256(dl.content).hexdigest()
        o["original_bytes"]=len(dl.content)
        o["archive_path"]=str(filepath.relative_to(ROOT))
        o["status"]="ORIGINAL_XLSX_ARCHIVED__EXACT_LISTING_AND_A1_VERIFIED"
    except Exception as e:
        o["errors"].append(type(e).__name__+": "+str(e)[:320])
    items.append(o)
    print(json.dumps({k:o[k] for k in ("fiscal_year","school","file_id","original_bytes","original_a1","status","errors")},ensure_ascii=False))
out={"schema":"c01_fy2017_2021_20_original_school_basic_workbooks_sha256_archive_v1",
     "recorded_at_jst":now,"entry_count":len(items),"archived_count":sum(bool(x["archive_path"]) for x in items),
     "complete":len(items)==20 and all(x["archive_path"] for x in items),
     "entries":items,"not_a_school_stage_denominator_reconciliation":True,
     "analysis_status":"HOLD"}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# Do not promote the entire registry if any owner-school file has not passed A1 check.
if out["complete"]:
    for t,e in zip(idx["entries"],items):
        t.update({"identity_status":"ORIGINAL_XLSX_ARCHIVED__EXACT_LISTING_AND_A1_VERIFIED",
                  "stat_inf_id":e["file_id"],"sha256":e["sha256"],
                  "archive_path":e["archive_path"]})
    idx["recorded_at_jst"]=now
    REG.write_text(json.dumps(idx,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
else:
    raise SystemExit(f"Only {out['archived_count']} of 20 original e-Stat XLSX source files fully verified.")
