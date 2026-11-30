import requests,pandas as pd,io,json,hashlib,zipfile,datetime
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
out={"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"status":"evidence_only"}
def get(url):
 r=requests.get(url,timeout=45);r.raise_for_status();return r
url="https://www.mhlw.go.jp/toukei/saikin/hw/iryosd/08/xls/seigo_h29.xls"
try:
 r=get(url); book=pd.read_excel(io.BytesIO(r.content),sheet_name=None,header=None,keep_default_na=False)
 out["errata"]={"url":url,"sha256":hashlib.sha256(r.content).hexdigest(),"sheets":{k:{"shape":list(v.shape),"rows":v.astype(str).values.tolist()} for k,v in book.items()}}
except Exception as e:out["errata_error"]=str(e)
try:
 zpath=Path("data/raw/a05/monthly/historical/mhlw-a05-historical-46361977220.zip")
 with zipfile.ZipFile(zpath) as z:
  names=[n for n in z.namelist() if "2021-12/" in n and n.endswith("index.html")]
  assert len(names)==1
  h=BeautifulSoup(z.read(names[0]),"html.parser")
  base="https://www.mhlw.go.jp/toukei/saikin/hw/iryosd/m21/is2112.html"
  links=[{"label":a.get_text(" ",strip=True),"url":urljoin(base,a["href"])} for a in h.find_all("a",href=True) if a["href"].lower().endswith((".xls",".xlsx"))]
  books=[n for n in z.namelist() if "2021-12/" in n and n.endswith((".xlsx",".xls"))]
  hashes={n:hashlib.sha256(z.read(n)).hexdigest() for n in books}
  for a in links:
   try:a["sha256"]=hashlib.sha256(get(a["url"]).content).hexdigest();a["matching_archive"]=[n for n,v in hashes.items() if v==a["sha256"]]
   except Exception as e:a["error"]=str(e)
  out["dec2021"]={"page":base,"text":h.get_text(" ",strip=True),"links":links,"archive_hashes":hashes}
except Exception as e:out["dec2021_error"]=str(e)
Path("data/metadata/a05/primary_batch_evidence.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(list(out))
