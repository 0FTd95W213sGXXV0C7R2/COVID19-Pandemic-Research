#!/usr/bin/env python3
"""H02 official 2017/18 source-workbook and 2024 annual PDF acquisition probe.
Safely archive official primary-source bytes, checksum, inspect structure only."""
import hashlib,io,json,re,zipfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup
import fitz
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/mental_health/h02";META=ROOT/"data/metadata/h02";DOC=ROOT/"docs"
RAW.mkdir(parents=True,exist_ok=True);META.mkdir(parents=True,exist_ok=True)
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
session=requests.Session();session.headers.update({"User-Agent":"Mozilla/5.0 (public source preservation study)","Accept":"*/*"})
listing="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/hukushi_kaigo/seikatsuhogo/jisatsu/jisatsu_year_old.html"
pdf="https://www.npa.go.jp/safetylife/seianki/jisatsu/R07/R6jisatsunojoukyou.pdf"
result={"schema":"h02_npa_pdf_and_mhlw_2017_2018_chart_workbook_original_provenance_v1",
        "recorded_at_jst":now(),"listing_url":listing,"sources":[],"analysis":False,
        "source_verified_not_adopted":True}
def audit(url,tag,expected):
    rec={"tag":tag,"source_url":url,"retrieved_at_jst":now(),"http":None,"bytes":None,"sha256":None,
         "raw_path":None,"structure":None,"error":None}
    try:
        r=session.get(url,timeout=35)
        rec["http"]=r.status_code;r.raise_for_status()
        b=r.content
        if expected=="pdf":
            if not b.startswith(b"%PDF"):raise ValueError("Expected government PDF")
            doc=fitz.open(stream=b,filetype="pdf")
            page_index=9 if tag=="npa_2024" else 2
            rec["structure"]={"pages":len(doc),"table_page_index":page_index,"table_blocks":[
                {"block_no":k,"text":block[4][:1500]} for k,block in enumerate(doc[page_index].get_text("blocks")) if len(block)>4 and isinstance(block[4],str)
            ]}
            doc.close()
            path=RAW/("npa_2024_annual_confirmed_report.pdf" if tag=="npa_2024" else "mhlw_"+tag+".pdf")
        else:
            if not zipfile.is_zipfile(io.BytesIO(b)):raise ValueError("Expected Office OpenXML workbook")
            book=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
            ss=[]
            for ws in book.worksheets:
                ss.append({"sheet":ws.title,"rows":ws.max_row,"columns":ws.max_column,
                           "preview_rows":[[str(x)[:100] if x is not None else None for x in row] for row in ws.iter_rows(max_row=min(12,ws.max_row),max_col=min(14,ws.max_column),values_only=True)]})
            book.close()
            rec["structure"]={"sheets":ss}
            path=RAW/("mhlw_"+tag+".xlsx")
        rec["sha256"]=hashlib.sha256(b).hexdigest()
        rec["bytes"]=len(b)
        path.write_bytes(b);rec["raw_path"]=str(path.relative_to(ROOT))
    except Exception as e:rec["error"]=type(e).__name__+": "+str(e)[:320]
    result["sources"].append(rec)
    print(json.dumps({"tag":tag,"http":rec["http"],"bytes":rec["bytes"],"sha256":rec["sha256"],"error":rec["error"]},ensure_ascii=False))
audit(pdf,"npa_2024","pdf")
try:
    page=session.get(listing,timeout=30);page.raise_for_status()
    bs=BeautifulSoup(page.content,"html.parser")
    # Match link by nearest previous H2/H3 and context; log candidates before choosing.
    matches=[]
    for a in bs.find_all("a",href=True):
        if "図表の元データ" not in a.get_text(" ",strip=True):continue
        before=a.find_previous(["h2","h3","h4"])
        heading=before.get_text(" ",strip=True) if before else ""
        href=urljoin(page.url,a["href"])
        matches.append({"heading":heading,"url":href,"text":a.get_text(" ",strip=True)})
    result["chart_link_candidates"]=matches
    for yr,needle in [(2017,"平成29年"),(2018,"平成30年")]:
        candidates=[m for m in matches if needle in m["heading"]]
        if len(candidates)!=1:
            # Many government pages use bold rather than H2/H3; leave ambiguous rather than choosing a false source.
            result["sources"].append({"tag":"mhlw_"+str(yr)+"_chart","error":"ambiguous year link count "+str(len(candidates)),"candidates":candidates})
        else:
            audit(candidates[0]["url"],str(yr)+"_chart","pdf")
except Exception as e:
    result["listing_error"]=type(e).__name__+": "+str(e)[:300]
result["recorded_at_jst"]=now()
(META/"h02_official_2017_2018_chart_and_2024_pdf_probe_20261201.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# H02：警察庁2024年報・2017/2018年の図表原PDF一次資料の実取得",
       "","記録日時（日本時間）："+result["recorded_at_jst"],"","公式年報："+pdf,"過去年報一覧："+listing,
       "","## 実際に取得された一次ファイル"]
for x in result["sources"]:
    lines.append("- "+x["tag"]+": HTTP "+str(x.get("http"))+", bytes "+str(x.get("bytes"))+", SHA256 "+str(x.get("sha256"))+
                 ", path "+str(x.get("raw_path"))+", error "+str(x.get("error")))
lines.extend(["","PDFのテキスト層・表ページの構造を点検し、**この工程では月別人数の確定値をまだ抽出していない**。",
"警察庁年報の月別数値と、人口動態統計の自殺死亡は対象・計上時点が異なるため代入不可。",
"2016～2022年を対象に2024年12月の訂正告知がある。対象表・版の差を確認するまで2017/2018月次を無条件採用しない。",
"行政機関への照会なし、研究統計分析なし。",
"","構造ログ：data/metadata/h02/h02_official_2017_2018_chart_and_2024_pdf_probe_20261201.json"])
(DOC/"H02_OFFICIAL_SOURCE_BINARY_ARCHIVE_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
