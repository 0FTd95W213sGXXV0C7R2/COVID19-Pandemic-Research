#!/usr/bin/env python3
"""R472 prefectural publication archive exact 2017-2024 scope, direct original bytes.

Saitama public listing is independent of national MLS; this audit discovers
and preserves official locations for all 96 prefectural monthly reports. The
purpose is to establish that regional data exist before an ID-level QA pass.
No numeric cell is claimed as independently original-checked here.
"""
from __future__ import annotations
import hashlib,json,re,urllib.request
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
from urllib.parse import urljoin
ROOT=Path(__file__).resolve().parents[2]
URL="https://www.pref.saitama.lg.jp/a0206/a031/"
OUT=ROOT/"data/audits/R472_C02_15_SAITAMA_PREFECTURAL_2017_2024_96_MONTH_OFFICIAL_INDEX.json"
DEST=ROOT/"data/raw/research/r472_c02_15_saitama_archive"
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def run():
 req=urllib.request.Request(URL,headers={"User-Agent":"Mozilla/5.0 (COVID19-Pandemic-Research-Prefectural-source)"})
 with urllib.request.urlopen(req,timeout=35) as r:raw=r.read();final=r.geturl();assert r.status==200
 DEST.mkdir(parents=True,exist_ok=True);OUT.parent.mkdir(parents=True,exist_ok=True)
 out=DEST/"saitama_2017_2024_official_month_list.html"
 out.write_bytes(raw)
 soup=BeautifulSoup(raw.decode("utf-8","replace"),"html.parser")
 candidates={}
 for h in soup.find_all(re.compile("^h[2-5]$")):
  title=h.get_text(" ",strip=True)
  pattern=re.search(r"\((20(?:1[7-9]|2[0-4]))年\)",title)
  year=int(pattern.group(1)) if pattern else None
  if year is None:continue
  siblings=[]
  for sibling in h.next_siblings:
   if getattr(sibling,"name",None) in ["h2","h3","h4"]:break
   siblings.append(sibling)
  for node in siblings:
   if not hasattr(node,"find_all"):continue
   for a in node.find_all("a",href=True):
    label=a.get_text(" ",strip=True)
    mt=re.match(r"^(1[0-2]|[1-9])月",label)
    if mt:
     m=int(mt.group(1));uri=urljoin(final,a["href"])
     if (year,m) in candidates:raise AssertionError(f"duplicate {(year,m)}")
     candidates[(year,m)]={"year":year,"month":m,"label":label,"url":uri,"calendar_header":title}
 missing=[{"year":y,"month":m} for y in range(2017,2025) for m in range(1,13) if (y,m) not in candidates]
 assert len(candidates)<=96
 audit={"audit_id":"R472","item_id":"C02-15","recorded_at_jst":jst(),"official_url":URL,
 "resolved_url":final,"original_sha256":hashlib.sha256(raw).hexdigest(),"original_bytes":len(raw),
 "original_path":str(out.relative_to(ROOT)),"required_2017_2024_months":96,
 "discovered_months":len(candidates),"published_months":[candidates[k] for k in sorted(candidates)],
 "missing":missing,"note":"Saitama is only one prefecture: demonstrates the need for 47 prefecture collection and publication-vintage/industry×size×type source matching. Does not substitute a national series or satisfy C02-15 all-prefectural scope.",
 "formal_qa":"HOLD","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R472":"SAITAMA_OFFICIAL_REGIONAL_PUBLICATION_INDEX","months":len(candidates),
   "missing":missing[:12],"jst":audit["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":run()
