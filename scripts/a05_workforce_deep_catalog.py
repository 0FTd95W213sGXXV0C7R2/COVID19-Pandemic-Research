import json,pathlib,datetime,hashlib,re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin,urlparse,parse_qs
import requests
from bs4 import BeautifulSoup
root=pathlib.Path("data/metadata/a05")
base="https://www.e-stat.go.jp/stat-search/files"
pairs={2018:("000001135684",["000001135686","000001135687"]),2020:("000001163706",["000001163708","000001163709"]),2022:("000001215100",["000001218640","000001218641","000001218642","000001218643","000001218644","000001215104"]),2024:("000001236302",["000001236303","000001236304","000001236305","000001236306","000001236307","000001236308"])}
def crawl(task):
 y,c1,c2=task
 params=dict(layout="datalist",data=1,metadata=1,year=str(y)+"0",toukei="00450026",tstat="000001135683",cycle=7,tclass1=c1,tclass2=c2,page=1,tclass3val=0)
 result={"year":y,"category":c2,"pages":[],"links":[]}
 try:
  pending=[requests.Request("GET",base,params=params).prepare().url];seen=set()
  while pending and len(seen)<30:
   u=pending.pop(0)
   if u in seen:continue
   seen.add(u)
   r=requests.get(u,timeout=35);r.raise_for_status()
   soup=BeautifulSoup(r.content,"html.parser")
   result["pages"].append({"url":u,"sha256":hashlib.sha256(r.content).hexdigest()})
   for a in soup.select("a[href]"):
    v=urljoin(u,a["href"]);q=parse_qs(urlparse(v).query)
    if urlparse(v).netloc!="www.e-stat.go.jp":continue
    if "stat_infid" in q or "statInfId" in q:
     result["links"].append({"url":v,"label":a.get_text(" ",strip=True),"context":a.parent.get_text(" ",strip=True)[:1000]})
    if q.get("tclass2")==[c2] and "page" in q and v not in seen and v not in pending:pending.append(v)
  result["status"]="candidate" if not pending else "page_limit"
 except Exception as e:result.update(status="error",error=str(e))
 return result
with ThreadPoolExecutor(max_workers=8) as ex: results=list(ex.map(crawl,[(y,c1,c2) for y,(c1,cs) in pairs.items() for c2 in cs]))
(root/"workforce_deep_catalog.json").write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"results":results},ensure_ascii=False,indent=2))
print([(x["year"],x["category"],x["status"],len(x["links"])) for x in results])
