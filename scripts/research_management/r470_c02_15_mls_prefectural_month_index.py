#!/usr/bin/env python3
"""R470: archive exact official 2020-2024 monthly prefectural MLS overview locator rows.

This is a provenance and scope study, NOT a numeric prefectural end-month
worker QA. Inspect links and official file/table meaning before deriving any
region×industry×size×type dataset, and do not transfer national values.
"""
from __future__ import annotations
import json,hashlib,re,urllib.request
from pathlib import Path
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data/audits/R470_C02_15_2020_2024_PREFECTURAL_MLS_MONTHLY_PUBLICATION_INDEX.json"
SRC=ROOT/"data/raw/research/r470_c02_15_prefectural_index"
URL="https://www.mhlw.go.jp/toukei/list/30-1a.html"
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def run():
 req=urllib.request.Request(URL,headers={"User-Agent":"Mozilla/5.0 (COVID19 Research-Official-Primary-Scope/1.0)"})
 with urllib.request.urlopen(req,timeout=40) as r:
  raw=r.read();actual=r.geturl();assert r.status==200
 SRC.mkdir(parents=True,exist_ok=True);OUT.parent.mkdir(parents=True,exist_ok=True)
 p=SRC/"mhlw_national_prefectural_publications.html"
 p.write_bytes(raw)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(raw).digest()
 soup=BeautifulSoup(raw.decode("utf-8","replace"),"html.parser")
 heads=soup.find_all(re.compile("^h[1-6]$"))
 evidence=[]
 for y in range(2020,2025):
  candidates=[]
  for h in heads:
   if str(y) not in h.get_text(" ",strip=True):continue
   links=[]
   node=h.find_next_sibling()
   while node is not None and node.name not in ("h2","h3","h4","h5"):
    for a in node.find_all("a",href=True):
     href=urljoin(URL,a["href"]);label=a.get_text(" ",strip=True)
     if re.fullmatch(r"(?:0?[1-9]|1[012])月",label):
      links.append({"month":int(label[:-1]),"url":href,"label":label})
    node=node.find_next_sibling()
   if links:candidates.append({"heading":h.get_text(" ",strip=True),"links":links})
  evidence.append({"year":y,"groups":candidates,"candidate_group_count":len(candidates)})
 result={"audit_id":"R470","item_id":"C02-15","recorded_at_jst":now(),
   "url":URL,"final_url":actual,"original_path":str(p.relative_to(ROOT)),
   "original_bytes":len(raw),"original_sha256":hashlib.sha256(raw).hexdigest(),
   "annual_official_month_link_candidates":evidence,
   "note":"HTML has separate national and prefectural headings; mapping is just link discovery. No numeric regional dataset inferred.",
   "formal_qa":"HOLD","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
 print(json.dumps({"R470":"PREFECTURAL_MONTH_INDEX",
   "years":[{"year":r["year"],"group":r["candidate_group_count"],
     "months": [len(z["links"]) for z in r["groups"]]} for r in evidence],
   "jst":result["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":run()
