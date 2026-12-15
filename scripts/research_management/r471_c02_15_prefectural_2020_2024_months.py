#!/usr/bin/env python3
"""R471: archive 2017-2024 first-party 96-month prefectural MLS public index and exact table metadata.

Extract each publication listing page URL from the central MHLW index directly.
These primary prefectural monthly tables publish only selected industries/size
bands; no manufactured whole-industry region×size×type data.
"""
from __future__ import annotations
import json,hashlib,urllib.request,re,datetime,time
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[2]
ORIG=ROOT/"data/raw/research/r471_c02_15_prefectural_monthly_page_index"
OUT=ROOT/"data/audits/R471_C02_15_2017_2024_REGIONAL_96_MONTH_PUBLICATION_COVERAGE.json"
URL="https://www.mhlw.go.jp/toukei/list/30-1a.html"
def now():return datetime.datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def get(url):
 err=None
 for i in range(3):
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (COVID19-Research-Prefectural-Audit)"})
   with urllib.request.urlopen(req,timeout=30) as resp:
    assert resp.status==200
    return resp.read(),resp.geturl()
  except Exception as e:
   err=e
   if i<2:time.sleep(2*(i+1))
 raise RuntimeError(f"{type(err).__name__}:{err}")
def index_links(raw):
 soup=BeautifulSoup(raw.decode("utf-8","replace"),"html.parser")
 headers=soup.find_all(re.compile("^h[2-5]$"))
 groups=[]
 for h in headers:
  title=h.get_text(" ",strip=True)
  if "地方調査" in title and "月別結果" in title:
   section=[]
   for nextnode in h.next_elements:
    if getattr(nextnode,"name",None) in ("h2","h3") and nextnode is not h:break
    if getattr(nextnode,"name",None)=="a" and nextnode.get("href"):
     label=nextnode.get_text(" ",strip=True)
     if re.fullmatch(r"(?:0?[1-9]|1[012])月",label):
      yearhead=nextnode.find_previous(re.compile("^h[2-5]$"))
      ytext=yearhead.get_text(" ",strip=True) if yearhead else ""
      m=re.search(r"20(?:1[7-9]|2[0-4])",ytext)
      if m:
       section.append({"year":int(m.group()),"month":int(label[:-1]),
        "url":urljoin(URL,nextnode.get("href")),"heading":ytext})
   groups.append(section)
 return groups
def run():
 ORIG.mkdir(parents=True,exist_ok=True);OUT.parent.mkdir(parents=True,exist_ok=True)
 raw,url=get(URL)
 idxpath=ORIG/"index_mhlw_all_years.html"
 idxpath.write_bytes(raw);ih=hashlib.sha256(raw).hexdigest()
 groups=index_links(raw)
 all_links={}
 for group in groups:
  for v in group:all_links[(v["year"],v["month"])]=v
 selected=[]
 for y in range(2020,2025):
  for m in range(1,13):
   if (y,m) in all_links:selected.append(all_links[(y,m)])
 errors=[];samples=[]
 # Sample original monthly HTML across pre-pandemic, pandemic, post, 2 size bands.
 chosen=[(2020,1),(2020,12),(2021,6),(2022,10),(2023,6),(2024,1),(2024,12)]
 for y,m in chosen:
  if (y,m) not in all_links:continue
  link=all_links[(y,m)]
  try:
   h,final=get(link["url"])
   p=ORIG/f"regional_{y}{m:02d}.html";p.write_bytes(h)
   s=BeautifulSoup(h.decode("utf-8","replace"),"html.parser")
   t=s.get_text(" ",strip=True)
   pdf=[{"label":a.get_text(" ",strip=True)[:120],"url":urljoin(final,a["href"])}
         for a in s.select("a[href]") if re.search(r"\.xlsx?(?:$|\?)",a.get("href",""),re.I)]
   samples.append({"year":y,"month":m,"official_index_url":link["url"],"resolved_url":final,
      "path":str(p.relative_to(ROOT)),"sha256":hashlib.sha256(h).hexdigest(),"bytes":len(h),
      "published_xlsx_links":pdf[:30],"source_table_labels":
      [x for x in ["調査産業計","製造業","事業所規模5人以上","事業所規模30人以上","都道府県別"] if x in t],
      "notes":t[t.find("注：")-20:t.find("注：")+600] if "注：" in t else None})
  except Exception as ex:errors.append({"year":y,"month":m,"error":f"{type(ex).__name__}: {str(ex)[:150]}"})
 result={"audit_id":"R471","item_id":"C02-15","recorded_at_jst":now(),
   "central_index":{"url":URL,"sha256":ih,"bytes":len(raw),"original_path":str(idxpath.relative_to(ROOT))},
   "parsed_link_sections":len(groups),"region_monthly_publication_links_2020_2024":selected,
   "expected_2020_2024_months":60,"located_months":len(selected),
   "unlocated_months":[{"year":y,"month":m} for y in range(2020,2025) for m in range(1,13) if (y,m) not in all_links],
   "original_monthly_publication_samples":samples,"errors":errors,
   "interpretation":"Regional monthly survey overview publishes selected 5+/30+ size and TL/manufacturing tables; verify actual downloadable tables before claiming region×all-industry×employment type. National mean cannot be derived by averaging prefectures.",
   "formal_qa":"HOLD","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
 print(json.dumps({"R471":"PREFECTURAL_OFFICIAL_MONTHLY_PUBLICATION","found":len(selected),
   "samples":len(samples),"errors":errors,"jst":result["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":run()
