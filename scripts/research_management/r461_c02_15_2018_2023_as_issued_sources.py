#!/usr/bin/env python3
"""R461: acquire 2018–2022 + Jan–Jul 2023 first-party as-issued LFS PDFs.

C02-15 bounded source-vintage audit. NEVER replace stored API values or mark
formal QA PASS from a bounded monthly subset. Exact first-party binary bytes,
source coordinates, independent text extraction and full Git readback required.
"""
from __future__ import annotations
import hashlib, json, re, time, urllib.request, unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo
import fitz

ROOT=Path(__file__).resolve().parents[2]
RAW=ROOT/"data/raw/research/issue20-followup/jpsre-v20-additional-responses.json"
BASE=ROOT/"data/audits/R459_C02_15_FULL_288_ARCHIVED_LFS_AND_2017_XLSX_VINTAGE_GATE.json"
ORIG=ROOT/"data/raw/research/r461_c02_15_2018_2023_as_issued"
OUT=ROOT/"data/audits/R461_C02_15_2018_2023_ISSUED_ORIGINALS_VINTAGE.json"
INDEX="https://www.stat.go.jp/data/roudou/rireki/gaiyou.html"
TARGET=[(y,m) for y in range(2018,2023) for m in range(1,13)]+[(2023,m) for m in range(1,8)]
CATS=("00","10","67")
UA="COVID19-Research-Source-QA/1.0 (official archived publications)"

def jst():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def digest(blob):
    return hashlib.sha256(blob).hexdigest()
def fetch(url):
    err=None
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":UA})
            with urllib.request.urlopen(req,timeout=30) as r:
                if r.status != 200: raise ValueError(f"HTTP {r.status}")
                return r.read()
        except Exception as ex:
            err=ex
            if attempt<2:time.sleep(2*(attempt+1))
    raise RuntimeError(f"Fetch failed {url}: {type(err).__name__}: {err}")
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.href=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            h=dict(attrs).get("href")
            if h:self.href.append(h)
def source_index():
    html=fetch(INDEX)
    h=Links();h.feed(html.decode("utf-8",errors="replace"))
    found={}
    for ref in h.href:
        absolute=urljoin(INDEX,ref)
        match=re.search(r"/tsuki/pdf/(20\d{4})\.pdf(?:\?|$)",absolute)
        if match:
            z=match.group(1);key=(int(z[:4]),int(z[4:]))
            found[key]=absolute
    return found,{"url":INDEX,"obtained_at_jst":jst(),"sha256":digest(html),"bytes":len(html)}
def archive():
    blob=RAW.read_bytes()
    old=json.loads(BASE.read_text(encoding="utf-8"))
    expected_sha=old["official_saved_api"]["sha256"]
    assert digest(blob)==expected_sha,"Saved API wrapper changed; stop"
    j=json.loads(blob)
    rec=j["c0215data"]["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
    lookup={}
    for v in rec:
        y=int(v["@time"][:4]);m=int(v["@time"][6:8]);c=v["@cat01"]
        assert c in CATS
        k=(y,m,c)
        assert k not in lookup
        lookup[k]=int(v["$"])
    assert len(lookup)==288
    return lookup,expected_sha

def table_candidates(page):
    # Source row shape only, NO expected/saved values in selection.
    # 15 cells: agriculture, nonagriculture, construction, manufacturing,
    # other primary industries, through accommodation/food at offset 10.
    groups=defaultdict(list)
    for x0,y0,x1,y1,word,*_ in page.get_text("words",sort=False):
        if re.fullmatch(r"\d{1,5}",word):
            mid=round(((y0+y1)/2)/2)*2
            groups[mid].append((x0,int(word)))
    out=[]
    for y,items in groups.items():
        arr=[v for x,v in sorted(items)]
        for pos in range(max(0,len(arr)-14)):
            a=arr[pos:pos+15]
            if len(a)==15 and 50<=a[0]<500 and 5000<=a[1]<8000 and 100<=a[2]<1000 and 500<=a[3]<2000 and 100<=a[10]<1000:
                out.append({"page_y_rounded":y,"values":a})
    return out

def inspect(data,year,month):
    doc=fitz.open(stream=data,filetype="pdf")
    try:
        assert not doc.is_encrypted
        first=unicodedata.normalize("NFKC",doc[0].get_text("text"))
        # Detect both year and publication month before interpreting values.
        year_ok=(str(year) in first)
        month_ok=bool(re.search(rf"(?<!\d)0?{month}\s*月分",first))
        matches=re.findall(r"就業者数[はが]\s*([0-9]{4})\s*万人",re.sub(r"[\r\n 　]+","",first))
        if not matches:
            matches=re.findall(r"就業者[\s　]*([0-9]{4})[\s　]",first)
        total=int(matches[0]) if len(set(matches))==1 and matches else None
        rows=[]
        for i,page in enumerate(doc):
            s=page.get_text("text")
            if "産業" not in s:continue
            for row in table_candidates(page):
                rows.append({"page":i+1,**row})
        unique={(r["page"],tuple(r["values"])):r for r in rows}
        # Ambiguous extraction is not accepted; do not select by matching API.
        industry=next(iter(unique.values())) if len(unique)==1 else None
        return {"page_count":len(doc),"identity_year_found":year_ok,
                "identity_month_found":month_ok,
                "reported_total_candidates":matches[:6],"total":total,
                "industry_candidate_rows":len(unique),
                "industry":None if industry is None else {
                    "manufacturing":industry["values"][3],
                    "accommodation_food":industry["values"][10],
                    "pdf_page":industry["page"],
                    "pdf_y_rounded":industry["page_y_rounded"],
                    "original_row_15_values":industry["values"]}}
    finally:doc.close()

def run():
    lookup,archive_sha=archive()
    sources,index_meta=source_index()
    ORIG.mkdir(parents=True,exist_ok=True);OUT.parent.mkdir(parents=True,exist_ok=True)
    originals=[];rows=[];errors=[];cell_comparisons=[]
    for y,m in TARGET:
        url=sources.get((y,m))
        if not url:
            errors.append({"year":y,"month":m,"stage":"OFFICIAL_INDEX_NOT_LISTED"})
            continue
        path=ORIG/f"{y}{m:02d}.pdf"
        try:
            if path.exists():
                data=path.read_bytes();acq="REUSED_SAVED_BYTES"
            else:
                data=fetch(url);acq="HTTP_200"
            assert data.startswith(b"%PDF-") and 20000<=len(data)<=2000000
            sha=digest(data)
            obs=inspect(data,y,m)
            if not path.exists():path.write_bytes(data)
            assert digest(path.read_bytes())==sha
            originals.append({"year":y,"month":m,"url":url,"local_path":str(path.relative_to(ROOT)),
                              "sha256":sha,"bytes":len(data),"obtained_at_jst":jst(),"method":acq})
            rows.append({"year":y,"month":m,**obs})
            if not (obs["identity_year_found"] and obs["identity_month_found"]):
                errors.append({"year":y,"month":m,"stage":"PDF_IDENTITY_UNCERTAIN"})
                continue
            src={"00":obs["total"]}
            if obs["industry"] is not None:
                src.update({"10":obs["industry"]["manufacturing"],"67":obs["industry"]["accommodation_food"]})
            for cat,value in src.items():
                if value is None:continue
                saved=lookup[(y,m,cat)]
                cell_comparisons.append({"year":y,"month":m,"industry_code":cat,
                    "issued_value":value,"saved_api_value":saved,"saved_minus_issued":saved-value,
                    "unit":"ten_thousand_persons","source_url":url,
                    "source_pdf_page":1 if cat=="00" else obs["industry"]["pdf_page"]})
        except Exception as e:
            errors.append({"year":y,"month":m,"stage":"DOWNLOAD_OR_PARSE",
                           "error":f"{type(e).__name__}: {str(e)[:240]}"})
    counts=Counter("equal" if r["saved_minus_issued"]==0 else "different" for r in cell_comparisons)
    audit={
        "audit_id":"R461","item_id":"C02-15","recorded_at_jst":jst(),
        "official_index":index_meta,"saved_api_source":{"path":str(RAW.relative_to(ROOT)),"sha256":archive_sha,
            "independent_upstream_http_bytes_verified":False},
        "upstream_source_scope":"2018-2022 all 12 months/year plus 2023 Jan-Jul explicitly listed in official discontinued archive",
        "target_months":len(TARGET),"downloaded_pdf_count":len(originals),
        "official_monthly_originals":originals,"pdf_extraction_diagnostics":rows,
        "independent_original_pdf_vs_saved_api_cells":cell_comparisons,
        "direct_cell_comparison_count":len(cell_comparisons),
        "equal_count":counts["equal"],"different_count":counts["different"],
        "errors":errors,
        "interpretation":"As-issued LFS PDFs are NOT interchangeable with subsequently connected/current e-Stat database vintages. Preserve both.",
        "limitations":["This is a bounded LFS household-person monthly series, not establishment-based Monthly Labour Survey.",
          "Not a full C02-15 original source family: 2023 Aug-Dec and 2024 not covered by this discontinued archive.",
          "Source table rows with ambiguous or missing text geometry remain unverified; no saved API value is used to select an original extraction.",
          "This does not resolve research regional, establishment size, employment-type, all-industry or year-scope requirements.",
          "GitHub remote original-byte readback must be executed in workflow after push."],
        "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
    OUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"originals":len(originals),"target":len(TARGET),"direct_cells":len(cell_comparisons),
                      "equal":counts["equal"],"different":counts["different"],
                      "issues":len(errors),"jst":audit["recorded_at_jst"]},ensure_ascii=False))
    assert originals,"No originals acquired"
if __name__=="__main__":run()
