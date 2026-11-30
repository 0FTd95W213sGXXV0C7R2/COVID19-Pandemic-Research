import requests, hashlib, json, zipfile, re
from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
SOURCES={
"maikin":"https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&month=23070909&tclass1=000001035519&tclass2=000001144508&toukei=00450071&tstat=000001011791&year=20260",
"lfs":"https://www.e-stat.go.jp/stat-search/files?cycle=0&tclass=000001226526",
"vacancies":"https://www.e-stat.go.jp/stat-search/files?bunya_l=03&layout=dataset&toukei=00450222"}
stamp=datetime.now(timezone(timedelta(hours=9))).strftime("%Y%m%d_%H%M%S")
out=Path("c02_"+stamp);out.mkdir()
s=requests.Session()
report=[]
for key,url in SOURCES.items():
 try:
  r=s.get(url,timeout=45);r.raise_for_status()
  (out/(key+".html")).write_bytes(r.content)
  soup=BeautifulSoup(r.content,"html.parser")
  links={}
  for a in soup.select("a[href]"):
   u=urljoin(url,a["href"])
   if urlparse(u).hostname!="www.e-stat.go.jp": continue
   if "file-download" not in u or "statInfId=" not in u: continue
   links[u]=a.get_text(" ",strip=True)
  report.append({"source":key,"listing":url,"links":len(links)})
  for i,(u,label) in enumerate(links.items()):
   try:
    x=s.get(u,timeout=90);x.raise_for_status();b=x.content
    if not b or b.lstrip().lower().startswith((b"<html",b"<!doctype")): raise ValueError("empty or HTML")
    name=f"{key}_{i:03}.bin";(out/name).write_bytes(b)
    report.append({"source":key,"url":u,"label":label,"file":name,"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b),"disposition":x.headers.get("Content-Disposition"),"status":"candidate_unverified"})
   except Exception as e: report.append({"url":u,"error":str(e)})
 except Exception as e: report.append({"source":key,"error":str(e)})
(out/"report.json").write_text(json.dumps({"timestamp_jst":stamp,"records":report},ensure_ascii=False,indent=2),encoding="utf-8")
with zipfile.ZipFile(str(out)+".zip","w",zipfile.ZIP_DEFLATED) as z:
 for f in out.iterdir():z.write(f,f.name)
print(str(out)+".zip")
if not any("sha256" in r for r in report):raise RuntimeError("No candidate files acquired")
