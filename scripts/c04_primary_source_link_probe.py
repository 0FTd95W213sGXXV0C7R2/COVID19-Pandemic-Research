#!/usr/bin/env python3
"""C04 original government bankruptcy table discovery; source link audit, not analysis."""
import hashlib,json,re,time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin,urlparse
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"data/metadata/c04"
DOCS=ROOT/"docs"
NAME="c04_primary_source_links_probe_20261201"
SOURCES={
 "SME_MONTHLY":"https://www.chusho.meti.go.jp/koukai/chousa/tousan/index.html",
 "SME_WHITEPAPER":"https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html",
 "SMALL_WHITEPAPER":"https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/shokibo/b1_1_8.html",
 "TOKYO_MONTHLY":"https://www.sangyo-rodo.metro.tokyo.lg.jp/data/sangyo/tosan",
}
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (compatible; HistoricalResearchSourceAudit/1.0; no contact)", "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.5"})
results={}
for key,url in SOURCES.items():
    entry={"source":url,"attempted_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds"),"status":"UNTESTED","http_status":None,"final_url":None,"page_bytes":None,"sha256":None,"excel_links":[],"target_figure_context":[],"error":None}
    try:
        response=s.get(url,timeout=20,allow_redirects=True)
        entry["http_status"]=response.status_code;entry["final_url"]=response.url
        entry["page_bytes"]=len(response.content)
        entry["sha256"]=hashlib.sha256(response.content).hexdigest()
        response.raise_for_status()
        entry["status"]="PAGE_FETCHED"
        soup=BeautifulSoup(response.content,"html.parser")
        for anchor in soup.find_all("a",href=True):
            href=urljoin(response.url,anchor["href"])
            text=anchor.get_text(" ",strip=True)
            parent=anchor.parent
            context=parent.parent.get_text(" ",strip=True)[:500] if parent and parent.parent else ""
            if (".xlsx" in href.lower() or ".xls" in href.lower() or "excel" in text.lower()) and len(entry["excel_links"])<300:
                entry["excel_links"].append({"href":href,"text":text[:130],"context":context})
        page_text=soup.get_text(" ",strip=True)
        for fig in ["第1-1-60図","第1-1-61図","第1-1-62図"]:
            i=page_text.find(fig)
            entry["target_figure_context"].append({"figure":fig,"found":i>=0,"context":page_text[max(0,i-70):i+280] if i>=0 else ""})
    except Exception as e:entry["status"]="UNAVAILABLE";entry["error"]=f"{type(e).__name__}: {str(e)[:500]}"
    results[key]=entry
    print(json.dumps({"source":key,"status":entry["status"],"http":entry["http_status"],"excel_links":len(entry["excel_links"]),"error":entry["error"]},ensure_ascii=False))
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
report={"schema":"c04_source_listing_and_excel_link_probe_v1","recorded_at_jst":at,"sources":results,"data_downloaded":False,"statistics_calculated":False,"source_adoption":"HOLD_PUBLISHER_RIGHTS_AND_DIRECT_RAW_VERIFICATION"}
OUT.mkdir(parents=True,exist_ok=True)
(OUT/(NAME+".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C04 全国月次・年次統計の一次配布元URL実測", "",f"記録日時（日本時間）：{at}","",
"この検査では公式ページにアクセスしてHTTP結果、ページSHA256、Excelリンクと周辺文脈を記録。表の数字は抽出せず、原ファイルの統計的な採用を行わない。","",
"| 掲載元 | HTTP | Excelリンク件数 | 判定 |","|---|---:|---:|---|"]
for k,v in results.items():lines.append(f"| [{k}]({v['source']}) | {v['http_status']} | {len(v['excel_links'])} | {v['status']} |")
lines.extend(["","2025年版白書の第1-1-60/61/62図は倒産件数と休廃業・解散件数の**別系列**。暦年・年度、月次・年次、TSR・TDBの公表規則を区別する。",
"2025年8月以降の中小企業庁の業種分類見出し変更は2017～2024の系列への機械的接続の可否に影響するので版を保全。",
"HTML取得403/503等の場合は未取得を記録し、原ファイルリンクを捏造しない。",
"出典の公表条件・第三者ライセンス未確認の間はTSR等のデータを無断再配布しない。",
"行政機関への照会なし。分析停止。","",
"詳細：data/metadata/c04/"+NAME+".json",""])
(DOCS/"C04_OFFICIAL_DOWNLOAD_LINK_PROBE_20261201.md").write_text("\n".join(lines),encoding="utf-8")
