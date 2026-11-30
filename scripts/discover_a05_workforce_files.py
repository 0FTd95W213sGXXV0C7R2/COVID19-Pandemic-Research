import json, pathlib, datetime, requests, hashlib, csv, io
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from urllib.parse import urljoin
root=pathlib.Path("artifacts/a05-workforce");root.mkdir(parents=True,exist_ok=True)
def run(y):
 url=f"https://www.e-stat.go.jp/stat-search/files?data=1&metadata=1&layout=datalist&toukei=00450026&tstat=000001135683&year={y}0"
 out={"year":y,"url":url,"status":"pending"}
 try:
  r=requests.get(url,timeout=45);r.raise_for_status()
  soup=BeautifulSoup(r.content,"html.parser")
  links=[{"label":a.get_text(" ",strip=True),"url":urljoin(url,a["href"])} for a in soup.select("a[href]") if "stat_infid" in a["href"] or "tclass" in a["href"]]
  out.update(status="catalog_candidate",links=links,sha256=hashlib.sha256(r.content).hexdigest())
  (root/f"physician_{y}.html").write_bytes(r.content)
 except Exception as e:out.update(status="error",error=str(e))
 return out
with ThreadPoolExecutor(max_workers=4) as ex: result=list(ex.map(run,[2018,2020,2022,2024]))
d=json.loads(pathlib.Path("data/metadata/a05/workforce_catalog_batch.json").read_text())
candidates=[]
for x in d["results"]:
 for t in x.get("tables",[]):
  title=str(t.get("TITLE",{}))
  if (x["code"]=="00450027" and any(k in title for k in ["看護師","保健師","助産師"])) or (x["code"]=="00200524" and "年齢" in title):
   candidates.append({"year":x["year"],"code":x["code"],"table":t})
(root/"candidate_inventory.json").write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"physician":result,"existing_candidates":candidates},ensure_ascii=False,indent=2))
print("existing candidates",len(candidates))
print([(x["year"],x["status"],len(x.get("links",[]))) for x in result])
