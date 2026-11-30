import requests,re,hashlib,json,zipfile
from pathlib import Path
from datetime import datetime,timezone,timedelta
from urllib.parse import urljoin
from bs4 import BeautifulSoup
URL="https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&month=23070909&tclass1=000001035519&tclass2=000001144508&toukei=00450071&tstat=000001011791&year=20260"
s=requests.Session()
s.headers["User-Agent"]="Research data acquisition/1.0"
r=s.get(URL,timeout=90);r.raise_for_status()
stamp=datetime.now(timezone(timedelta(hours=9))).isoformat()
out=Path("maikin_202609");out.mkdir(exist_ok=True)
(out/"listing.html").write_bytes(r.content)
report={"acquired_at":stamp,"listing":URL,"files":[]}
soup=BeautifulSoup(r.content,"html.parser")
links={}
for a in soup.find_all("a",href=True):
 u=urljoin(URL,a["href"])
 if "file-download" in u and "statInfId=" in u:
  links[u]=a.get_text(" ",strip=True)
for i,(u,label) in enumerate(links.items()):
 try:
  x=s.get(u,timeout=180);x.raise_for_status()
  b=x.content
  if not b or b.lstrip().lower().startswith((b"<html",b"<!doctype")): raise ValueError("HTML or empty response")
  name=f"candidate_{i:02d}.bin"
  (out/name).write_bytes(b)
  report["files"].append({"name":name,"url":u,"label":label,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"content_type":x.headers.get("Content-Type"),"disposition":x.headers.get("Content-Disposition"),"status":"unverified_candidate"})
 except Exception as e:
  report["files"].append({"url":u,"error":str(e)})
(out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
with zipfile.ZipFile("maikin_202609.zip","w",zipfile.ZIP_DEFLATED) as z:
 for f in out.iterdir(): z.write(f,f.name)
print(json.dumps(report,ensure_ascii=False,indent=2))
if not any("sha256" in f for f in report["files"]): raise RuntimeError("No data acquired; inspect listing HTML")
