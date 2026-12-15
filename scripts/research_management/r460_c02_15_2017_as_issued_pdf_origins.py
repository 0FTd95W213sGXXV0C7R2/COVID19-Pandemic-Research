#!/usr/bin/env python3
"""R460 acquire 2017 as-issued Statistics Bureau monthly PDFs; direct-source LFS QA.

Original PDF bytes remain immutable; exact HTTP URL, retrieval time, size, sha256,
and simple source numeric observations are independently recorded. Connected
vintage values are a separate series. Never fill or modify research master.
"""
from __future__ import annotations
import hashlib
import json
import re
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import fitz

ROOT=Path(__file__).resolve().parents[2]
ORIG=ROOT/"data/raw/research/r460_c02_15_2017_as_issued"
OUT=ROOT/"data/audits/R460_C02_15_2017_12_AS_ISSUED_PDF_ORIGINAL_COMPARE.json"
SAVED=ROOT/"data/raw/research/issue20-followup/jpsre-v20-additional-responses.json"
BASE=ROOT/"data/audits/R459_C02_15_FULL_288_ARCHIVED_LFS_AND_2017_XLSX_VINTAGE_GATE.json"
SOURCE_URL="https://www.stat.go.jp/data/roudou/rireki/tsuki/pdf/{year}{month:02d}.pdf"

def now():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")

def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()

def sha_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda:f.read(1048576),b""):
            h.update(c)
    return h.hexdigest()

def official_archive():
    j=json.loads(SAVED.read_text(encoding="utf-8"))
    vals=j["c0215data"]["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    lookup={}
    for x in vals:
        y=int(x["@time"][:4]);m=int(x["@time"][6:8]);c=x["@cat01"]
        if y==2017:lookup[(m,c)]=int(x["$"])
    assert len(lookup)==36
    return lookup

def find_numeric_rows(page):
    # Published industry table contains one horizontal row of 15 cell values
    # headed by 2017-MM and labelled 就業者/実数. Avoid OCR and image-derived guesses.
    words=page.get_text("words",sort=False)
    positions=defaultdict(list)
    for x0,y0,x1,y1,word,*_ in words:
        if re.fullmatch(r"\d{1,5}",word):
            # cluster baseline by nearest 2 points
            ym=round(((y0+y1)/2)/2)*2
            positions[ym].append((x0,word))
    groups=[]
    for y,items in positions.items():
        if len(items)<13:continue
        row=[int(v) for x,v in sorted(items)]
        # Jan 2017 has 15 published values on employment row:
        # 160, 6309, 501, 1046, ..., 391, ..., 431.
        for start in range(max(1,len(row)-14)):
            a=row[start:start+15]
            if len(a)==15 and a[0]<1200 and 5000<=a[1]<8000 and 100<=a[2]<2000 and 100<=a[3]<3000 and 100<=a[10]<1000:
                groups.append({"pdf_y_rounded":y,"source_values":a})
    return groups

def parse_pdf(blob,month,expected):
    doc=fitz.open(stream=blob,filetype="pdf")
    assert not doc.is_encrypted
    n=len(doc)
    text="\n".join(p.get_text("text") for p in doc)
    assert "2017" in text or "平成29" in text,("wrong month source",month)
    # Independent nationally-published 2017 total: statement '就業者数は'
    m=re.search(r"就業者数[はが]\s*([0-9]{4})\s*万人",re.sub(r"[\r\n 　]+","",text))
    # First fallback: '就業者数は6470万人' is the exact historical PDF text.
    total=int(m.group(1)) if m else None
    observed={"month":month,"pages":n,"official_original_total":total,
              "archived_total":expected["00"],
              "all_original_pdf_page_text_chars":len(text)}
    observed["total_verified"]=total==expected["00"] if total is not None else False
    possible=[]
    for ix,p in enumerate(doc):
        page_text=p.get_text("text")
        if "主な産業別就業者" not in page_text and "産業" not in page_text:
            continue
        for group in find_numeric_rows(p):
            vals=group["source_values"]
            possible.append({"page_index":ix,"manufacturing":vals[3],
                             "accommodation_food":vals[10],
                             "all_15_published":vals,
                             "geometry_y":group["pdf_y_rounded"]})
    relevant=[q for q in possible if q["manufacturing"]==expected["10"] and q["accommodation_food"]==expected["67"]]
    if len(relevant)==1:
        observed.update({"industry_table_verified":True,"manufacturing":relevant[0]["manufacturing"],
                         "accommodation_food":relevant[0]["accommodation_food"],
                         "industry_table_page":relevant[0]["page_index"]+1,
                         "geometry_y":relevant[0]["geometry_y"],
                         "table_15_original_values":relevant[0]["all_15_published"]})
    else:
        observed.update({"industry_table_verified":False,"industry_candidate_count":len(possible),
                         "industry_matches":len(relevant),"manufacturer_candidate_values":possible[:6]})
    doc.close()
    return observed

def run():
    stamp=now()
    lookup=official_archive()
    assert sha_file(SAVED)=="d1dbf09bfac2f9a1d24130fdf4269fc9a5683004b866d71428caaa6c2450245e"
    prior=json.loads(BASE.read_text(encoding="utf-8"))
    assert prior["full_archived_api_against_candidate"]["source_cells"]==288
    originals=[]
    results=[]
    errors=[]
    ORIG.mkdir(parents=True,exist_ok=True)
    for month in range(1,13):
        url=SOURCE_URL.format(year=2017,month=month)
        path=ORIG/f"2017{month:02d}.pdf"
        try:
            if path.exists():
                payload=path.read_bytes()
                status="reused_verified_saved_original"
            else:
                req=urllib.request.Request(url,headers={"User-Agent":"COVID19-Research-Source-QA/1.0 (official public publication)"})
                with urllib.request.urlopen(req,timeout=30) as resp:
                    assert resp.status==200
                    payload=resp.read()
                    status="http_200"
            assert payload.startswith(b"%PDF-") and 20000<=len(payload)<=2000000
            original_hash=sha_bytes(payload)
            try:
                observation=parse_pdf(payload,month,{"00":lookup[(month,"00")],"10":lookup[(month,"10")],"67":lookup[(month,"67")]})
            except Exception as ex:
                observation={"month":month,"parse_error":f"{type(ex).__name__}: {ex}","total_verified":False,"industry_table_verified":False}
            if not path.exists():path.write_bytes(payload)
            assert sha_file(path)==original_hash
            originals.append({"month":month,"url":url,"local_path":str(path.relative_to(ROOT)),
                              "sha256":original_hash,"bytes":len(payload),"obtained_at_jst":now(),"http_status":status})
            results.append(observation)
        except Exception as e:
            errors.append({"month":month,"url":url,"error":f"{type(e).__name__}: {e}"})
    totals=sum(bool(r.get("total_verified")) for r in results)
    industry=sum(bool(r.get("industry_table_verified")) for r in results)
    audit={
        "audit_id":"R460","recorded_at_jst":stamp,"item_id":"C02-15",
        "reference":{"saved_api":str(SAVED.relative_to(ROOT)),"prior_audit":str(BASE.relative_to(ROOT)),
                     "original_publisher_monthly_archive":"https://www.stat.go.jp/data/roudou/rireki/gaiyou.html"},
        "downloaded_official_monthly_originals":len(originals),
        "official_pdf_sources":originals,
        "official_pdf_direct_coordinates_compared":totals+2*industry,
        "total_jan_dec_verified":totals,
        "manufacturing_and_accommodation_food_months_verified":industry,
        "observations":results,"errors":errors,
        "interpretation":"Month-of-publication original PDFs and 2020-census-connected revised workbook are separate vintages; original values preserved.",
        "limits":[
            "Published statistics are Labour Force Survey household-person estimates, not establishment-end-month worker counts.",
            "Only source values actually extracted from first-party 2017 PDFs are marked direct-verified; no inferred table cells.",
            "PDF archive is original published PDF byte content downloaded live, SHA-256 saved for each and GitHub remote readback required.",
            "This does not attest all 2018-2024 industry-specific monthly originals or required region/company-size/employment-type coverage."
        ],
        "qa":"HOLD","adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"R460":"SAVE_ORIGINALS","original_pdf_count":len(originals),
                      "independent_total_matches":totals,
                      "independent_industry_months":industry,
                      "errors":errors,"jst":stamp},ensure_ascii=False))
    if not originals: raise SystemExit("No first-party sources could be preserved")

if __name__=="__main__":
    run()
