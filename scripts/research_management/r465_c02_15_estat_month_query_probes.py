#!/usr/bin/env python3
"""R465 source calendar query-code discovery; source URLs never inferred from month codes alone."""
from __future__ import annotations
import json,urllib.parse,urllib.request,hashlib,re
from bs4 import BeautifulSoup
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data/audits/R465_C02_15_ESTAT_MONTH_QUERY_CODE_PROBES.json"
Q={"cycle":"1","layout":"datalist","tclass1":"000001226833","tclass2":"000001226834","toukei":"00200531","tstat":"000001226583"}
CASES=[(2023,8,"23070908"),(2023,9,"23070909"),(2023,10,"24101210"),(2024,12,"24101212"),
(2024,1,"24101201"),(2024,1,"23070901"),(2024,1,"24010101"),(2024,1,"24010201"),
(2024,2,"24101202"),(2024,2,"23070902"),(2024,8,"23070908"),(2024,8,"24101208"),
(2024,9,"23070909"),(2024,9,"24101209"),(2024,6,"24101206"),(2024,4,"24101204"),
(2024,1,None),(2023,8,None)]
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def run():
 items=[]
 for y,m,code in CASES:
  q={**Q,"year":f"{y}0"}
  if code is not None:q["month"]=code
  url="https://www.e-stat.go.jp/stat-search/files?"+urllib.parse.urlencode(q)
  row={"year":y,"month_expected":m,"query_month_code":code,"url":url}
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (COVID19-research-public-original-audit)"})
   with urllib.request.urlopen(req,timeout=25) as f: raw=f.read();row["http"]=f.status
   txt=raw.decode("utf-8","replace");html=BeautifulSoup(txt,"html.parser")
   row["page_title"]=html.title.get_text(" ",strip=True) if html.title else None
   row["content_sha256"]=hashlib.sha256(raw).hexdigest()
   dl=[{"label":a.get_text(" ",strip=True),"href":a.get("href")} for a in html.find_all("a",href=True)
       if "statInfId=" in a.get("href","") and "file-download" in a.get("href","")]
   row["first_pdf_downloads"]=dl[:4];row["pdf_download_count"]=len(dl)
   row["month_query_facets"]=[{"label":a.get_text(" ",strip=True)[:30],"href":a.get("href","")[:200]} for a in html.find_all("a",href=True)
       if "month=" in a.get("href","") and re.search(r"\d月",a.get_text(" ",strip=True))][:35]
  except Exception as e:row["error"]=f"{type(e).__name__}: {e}"
  items.append(row)
  print("R465",y,m,code,"page",row.get("page_title"),"PDFs",row.get("first_pdf_downloads",[])[:2],"error",row.get("error"))
 OUT.write_text(json.dumps({"audit_id":"R465","recorded_at_jst":now(),"query_probes":items,"formal_qa":"HOLD","analysis":"NOT_RUN"},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":run()
