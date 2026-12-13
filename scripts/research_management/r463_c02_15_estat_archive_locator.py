#!/usr/bin/env python3
"""R463 first-party e-Stat 2023/2024 monthly PDF locator diagnostic.
No guessing statInfIds; only discover links actually present in official pages.
"""
from __future__ import annotations
import hashlib,json,re,urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data/audits/R463_C02_15_ESTAT_2023_2024_MONTHLY_SOURCE_DISCOVERY.json"
PAGES={
"2023_aug":"https://www.e-stat.go.jp/stat-search/files?cycle=1&layout=datalist&month=23070908&tclass1=000001226833&tclass2=000001226834&toukei=00200531&tstat=000001226583&year=20230",
"2024_dec":"https://www.e-stat.go.jp/stat-search/files?cycle=1&layout=datalist&month=24101212&tclass1=000001226833&tclass2=000001226834&toukei=00200531&tstat=000001226583&year=20240",
"2023_year":"https://www.e-stat.go.jp/stat-search/files?cycle=1&layout=datalist&month=0&tclass1=000001226833&tclass2=000001226834&toukei=00200531&tstat=000001226583&year=20230",
"2024_year":"https://www.e-stat.go.jp/stat-search/files?cycle=1&layout=datalist&month=0&tclass1=000001226833&tclass2=000001226834&toukei=00200531&tstat=000001226583&year=20240"
}
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def get(u):
 req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (compatible; COVID19-Research-QA/1.0)"})
 with urllib.request.urlopen(req,timeout=35) as f:return f.read(),f.geturl(),f.status
def main():
 result={"audit_id":"R463","recorded_at_jst":now(),"sources":{},"errors":[],"analysis":"NOT_RUN","formal_qa":"HOLD"}
 for key,url in PAGES.items():
  try:
   raw,final,status=get(url)
   html=raw.decode("utf-8","replace")
   soup=BeautifulSoup(html,"html.parser")
   anchors=[]
   for a in soup.select("a[href]"):
    href=a.get("href","")
    if any(k in href.lower() for k in ["file-download","statinfid","stat_infid","files?","dataset"]):
     anchors.append({"href":href,"label":a.get_text(" ",strip=True)[:160],"parent_context":a.parent.get_text(" ",strip=True)[:260]})
   allids=sorted(set(re.findall(r"(?:statInfId|stat_infid)[=\x26]([0-9]{8,})",html)))
   result["sources"][key]={"url":url,"final_url":final,"http_status":status,"sha256":hashlib.sha256(raw).hexdigest(),"size":len(raw),"title":soup.title.get_text(" ",strip=True) if soup.title else None,
    "all_stat_infid":allids[:160],"anchor_count":len(anchors),"anchors":anchors[:100],"html_snippets":[html[max(0,m.start()-200):m.start()+320] for m in list(re.finditer(r"結果の概要|file-download|000040244941",html))[:15]]}
  except Exception as e:result["errors"].append({"key":key,"url":url,"error":f"{type(e).__name__}: {e}"})
 OUT.parent.mkdir(parents=True,exist_ok=True)
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 for k,v in result["sources"].items():
  print("R463",k,"HTTP",v["http_status"],"bytes",v["size"],"IDs",v["all_stat_infid"][:12],"links",v["anchors"][:4])
 print("errors",result["errors"],"JST",result["recorded_at_jst"])
if __name__=="__main__":main()
