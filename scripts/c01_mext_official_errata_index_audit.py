#!/usr/bin/env python3
"""C01: preserve official corrections for FY2017–FY2024 MEXT truancy/absenteeism survey.
Discover government PDF links on the exact MEXT errata index, record dated revisions,
SHA256 and textual evidence. Do not silently edit annual-series source values."""
from __future__ import annotations
import hashlib,json,re
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
import requests,fitz
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/education/c01/official_errata"
META=ROOT/"data/metadata/c01"
DOCS=ROOT/"docs"
RAW.mkdir(parents=True,exist_ok=True);META.mkdir(parents=True,exist_ok=True)
INDEX="https://www.mext.go.jp/a_menu/shotou/seitoshidou/1300356_00003.htm"
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (original source/erratum audit)","Accept":"*/*"})
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
resp=session.get(INDEX,timeout=40);resp.raise_for_status()
soup=BeautifulSoup(resp.content,"html.parser")
years={"平成29年度":2017,"平成30年度":2018,"令和元年度":2019,
       "令和2年度":2020,"令和3年度":2021,"令和4年度":2022,
       "令和5年度":2023,"令和6年度":2024}
candidates=[]
for a in soup.find_all("a",href=True):
    title=a.get_text(" ",strip=True)
    if "正誤表" not in title:continue
    match=[(v,k) for k,v in years.items() if k in title]
    if len(match)!=1:continue
    year=match[0][0]
    url=urljoin(resp.url,a["href"])
    if not url.endswith(".pdf"):continue
    candidates.append({"fiscal_year":year,"listed_title":title,"original_url":url})
if len(candidates)<8 or len(set(x["original_url"] for x in candidates))!=len(candidates):
    raise ValueError("Erratum index yielded insufficient or duplicate links")
audit={"schema":"c01_mext_correction_index_original_pdf_scope_v1",
       "recorded_at_jst":now(),"listing_url":INDEX,"index_sha256":hashlib.sha256(resp.content).hexdigest(),
       "entries":[],"analysis":False,"merge_with_annual_data":"PROHIBITED_PENDING_TABLE_SPECIFIC_REVIEW"}
for i,c in enumerate(candidates):
    entry={**c,"downloaded_at_jst":now(),"sha256":None,"bytes":None,"pages":None,"raw_path":None,
           "text_nagative_keywords_not_proof":True,"possible_attendance_term_mentions":None,
           "first_page_excerpt":None,"error":None}
    try:
        r=session.get(c["original_url"],timeout=60);r.raise_for_status()
        b=r.content
        if not b.startswith(b"%PDF"):raise ValueError("errata URL not PDF")
        doc=fitz.open(stream=b,filetype="pdf")
        full="\n".join(page.get_text("text") for page in doc)
        entry["possible_attendance_term_mentions"]={word:full.count(word) for word in ("不登校","長期欠席","欠席","学校")}
        entry["first_page_excerpt"]=full[:320]
        entry["pages"]=len(doc)
        doc.close()
        file=RAW/f"mext_absenteeism_correction_fy{c['fiscal_year']}_notice{i+1:02d}.pdf"
        file.write_bytes(b)
        entry.update({"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b),"raw_path":str(file.relative_to(ROOT))})
    except Exception as e:entry["error"]=type(e).__name__+": "+str(e)[:250]
    audit["entries"].append(entry)
    print(json.dumps({"year":entry["fiscal_year"],"bytes":entry["bytes"],"pages":entry["pages"],"error":entry["error"]},ensure_ascii=False))
audit["recorded_at_jst"]=now()
audit["notice_count"]=len(audit["entries"])
audit["downloaded_count"]=sum(x["sha256"] is not None for x in audit["entries"])
audit["years_with_erratum"]=sorted(set(x["fiscal_year"] for x in audit["entries"]))
(META/"c01_2017_2024_official_errata_pdf_register_20261201.json").write_text(
 json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C01：文科省の過年度正誤表 原PDF取得と未解決の統計版管理",
"","記録日時（日本時間）："+audit["recorded_at_jst"],
"","出典：https://www.mext.go.jp/a_menu/shotou/seitoshidou/1300356_00003.htm",
"",
"| 対象年度 | 改訂元PDF | SHA256 | ページ数 |","|---|---|---|---:|"]
for x in audit["entries"]:
    report.append(f"| {x['fiscal_year']} | {x['original_url']} | {x['sha256'] or '未取得'} | {x['pages'] or '未確認'} |")
report+=["",
f"原本取得 {audit['downloaded_count']}/{audit['notice_count']}件、正誤表のある年度：{audit['years_with_erratum']}。",
"**重要**：公開正誤表が存在するだけで不登校人数が修正されたとは判断できない。また本文テキスト内に『不登校』がないことも、PDFの検索/フォント符号化のため対象外の証明とはならない。表番号・修正前後セルを独立照合して適用するまで、旧年報と新年報は無条件に同一系列として連結しない。",
"2024年度は2026-01-16修正版の本体年報を原本として記録済み。2022年度には2026-09-30の追加訂正告知がある。これらの改訂日を別に扱う。",
"行政機関への照会なし、統計分析・政策効果分析なし。",
"監査台帳：data/metadata/c01/c01_2017_2024_official_errata_pdf_register_20261201.json"]
(DOCS/"C01_MEXT_CORRECTIONS_FY2017_2024_PROVENANCE_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
if audit["downloaded_count"]!=audit["notice_count"]:
    raise RuntimeError("Correction source archive incomplete")
