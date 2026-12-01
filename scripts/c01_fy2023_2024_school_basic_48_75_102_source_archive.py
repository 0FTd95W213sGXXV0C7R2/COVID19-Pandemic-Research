#!/usr/bin/env python3
"""Archive original FY2023/2024 School Basic Survey XLSX, only after exact e-Stat ID verification.

The source listing is an index, not a file-ID map. A workbook is promoted
only if its own A1 header confirms both the official table number and title.
Any unconfirmed candidate remains HOLD, with recorded error diagnostics.
No rates, cross-year statistics, or estimates of unpublished cells.
"""
import hashlib
import io
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
REGISTER=META/"c01_fy2023_2024_school_basic_elementary_junior_compulsory_official_source_register_20261201.json"
ARCHIVE=META/"c01_fy2023_2024_school_basic_48_75_102_original_archive_20261201.json"
RAW=ROOT/"data/raw/education/c01/school_basic_2023_2024"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
index=json.loads(REGISTER.read_text(encoding="utf-8"))
s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0 (source-integrity audit)","Accept":"text/html,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
records=[]
def pageurl(url,page):
    u=urlsplit(url)
    q=dict(parse_qsl(u.query,keep_blank_values=True))
    q["page"]=str(page)
    return urlunsplit(u._replace(query=urlencode(q)))
def texts_from_xlsx(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        bad=z.testzip()
        if bad:raise ValueError("OOXML checksum error: "+bad)
        if not {"[Content_Types].xml","xl/workbook.xml","xl/worksheets/sheet1.xml"}.issubset(z.namelist()):
            raise ValueError("Downloaded resource not an OOXML workbook")
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[n.get("name") for n in book.findall(NS+"sheets/"+NS+"sheet")]
        if not names:raise ValueError("No worksheets")
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in r.iter(NS+"t")) for r in root.findall(NS+"si")]
        tree=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        def text(c):
            v=c.find(NS+"v")
            val=v.text if v is not None else None
            if c.get("t")=="inlineStr":
                i=c.find(NS+"is")
                val="".join(t.text or "" for t in i.iter(NS+"t")) if i is not None else val
            if val is not None and c.get("t")=="s" and val.isdecimal():
                val=shared[int(val)] if int(val)<len(shared) else None
            return val
        cells={}
        for c in tree.iter(NS+"c"):
            ref=c.get("r")
            if not ref:continue
            match=re.search(r"\d+$",ref)
            if not match or int(match.group())>14:continue
            v=text(c)
            if v is not None:cells[ref]=str(v)[:160]
        return names,cells
for r in index["entries"]:
    y=int(r["fiscal_year"])
    num=str(r["official_table_number"])
    title=r["official_table_title"]
    item={"fiscal_year":y,"school_type":r["school_type"],
          "table_number":num,"official_table_title":title,
          "official_listing_url":r["official_listing_url"],
          "listing_evidence":[],"exact_listing_ids":[],
          "stat_inf_id":None,"download_url":None,"http":None,
          "workbook_a1":None,"sheets":[],"original_sha256":None,
          "original_bytes":None,"archive_path":None,
          "status":"HOLD","errors":[]}
    hits=[]
    try:
        for page in (1,):
            url=pageurl(r["official_listing_url"],page)
            res=s.get(url,timeout=25)
            note={"page":page,"http":res.status_code,"listing_sha256":hashlib.sha256(res.content).hexdigest()}
            item["listing_evidence"].append(note)
            res.raise_for_status()
            soup=BeautifulSoup(res.text,"html.parser")
            candidate_anchors=soup.select("a[data-value]")
            note["data_value_link_count"]=len(candidate_anchors)
            for a in candidate_anchors:
                ident=a.get("data-value","")
                label=" ".join(a.get_text(" ",strip=True).split())
                normalized=re.sub(r"\s|　","",label)
                if (re.fullmatch(r"\d{10,14}",ident)
                    and normalized==re.sub(r"\s|　","",title)):
                    hits.append({"page":page,"statInfId":ident,"label":label[:180]})
            note["relevant_link_examples"]=[{"label":" ".join(a.get_text(" ",strip=True).split())[:170],"id":a.get("data-value")} for a in candidate_anchors if re.sub(r"\s|　","",title) in re.sub(r"\s|　","",a.get_text(" ",strip=True))][:12]
            if hits:break
        item["exact_listing_ids"]=hits
        # Exactly one title-only link is mapped to each table by the official\n        # year-and-school-category listing; the workbook A1 additionally\n        # independently verifies the table number and title.\n        ids=set(x["statInfId"] for x in hits)
        if len(ids)!=1:
            raise ValueError(f"Official listing does not uniquely identify table {num}: {sorted(ids)}")
        ident=next(iter(ids))
        item["stat_inf_id"]=ident
        url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ident}&fileKind=0"
        item["download_url"]=url
        res=s.get(url,timeout=40)
        item["http"]=res.status_code
        res.raise_for_status()
        names,cells=texts_from_xlsx(res.content)
        a1=cells.get("A1","")
        norm=lambda t:re.sub(r"\s|　","",t)
        if not (norm(a1).startswith(num) and norm(title) in norm(a1)):
            raise ValueError(f"Government workbook A1 header differs: {a1!r}")
        item["workbook_a1"]=a1
        item["sheets"]=names
        item["cell_preview_first_sheet"]=cells
        RAW.mkdir(parents=True,exist_ok=True)
        file=RAW/f"{y}_school_basic_{r['school_type']}_table_{num}_statInfId_{ident}.xlsx"
        file.write_bytes(res.content)
        item["original_sha256"]=hashlib.sha256(res.content).hexdigest()
        item["original_bytes"]=len(res.content)
        item["archive_path"]=str(file.relative_to(ROOT))
        item["status"]="ORIGINAL_XLSX_BYTE_ARCHIVED__A1_AND_EXACT_LISTING_MATCH"
    except Exception as e:
        item["errors"].append(type(e).__name__+": "+str(e)[:400])
    records.append(item)
    print(json.dumps({k:item[k] for k in ("fiscal_year","school_type","table_number","stat_inf_id","original_bytes","status","errors")},ensure_ascii=False))
out={"schema":"c01_fy2023_2024_school_basic_original_48_75_102_archives_v1",
     "recorded_at_jst":NOW,"source_statistic":"00400001",
     "entries":records,"source_rows":len(records),
     "archived_count":sum(bool(x["archive_path"]) for x in records),
     "complete":len(records)==6 and all(x["archive_path"] for x in records),
     "analysis_gate":"HOLD_NO_CROSS_YEAR_ANALYSIS",
     "unverified_source_ids_not_promoted":True}
ARCHIVE.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if out["complete"]:
    for entry,record in zip(index["entries"],records):
        entry.update({"status":record["status"],
                      "stat_inf_id":record["stat_inf_id"],
                      "source_original_sha256":record["original_sha256"],
                      "original_bytes":record["original_bytes"],
                      "archive_path":record["archive_path"]})
    index["recorded_at_jst"]=NOW
    index["no_original_excel_claim"]=False
    REGISTER.write_text(json.dumps(index,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
else:
    raise SystemExit(f"FY2023/24 source acquisition partial: {out['archived_count']}/6; do not promote incomplete register")
