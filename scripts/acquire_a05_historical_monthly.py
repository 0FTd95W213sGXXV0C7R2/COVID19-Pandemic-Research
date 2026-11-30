import concurrent.futures as cf
import datetime, hashlib, json, re
from pathlib import Path
from urllib.parse import urljoin,urlparse
from html.parser import HTMLParser
import requests

out=Path("artifacts/a05-historical")
out.mkdir(parents=True,exist_ok=True)
def now(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.href=None; self.label=""
    def handle_starttag(self,tag,attrs):
        if tag=="a": self.href=dict(attrs).get("href"); self.label=""
    def handle_data(self,data):
        if self.href: self.label+=data
    def handle_endtag(self,tag):
        if tag=="a" and self.href:
            self.links.append((self.href,self.label.strip())); self.href=None
def acquire(ym):
    y,m=ym; yy=str(y)[-2:]; mm=f"{m:02d}"
    url=f"https://www.mhlw.go.jp/toukei/saikin/hw/iryosd/m{yy}/is{yy}{mm}.html"
    folder=out/f"{y}-{mm}"; folder.mkdir(exist_ok=True)
    records=[]
    def get(u,name):
        if urlparse(u).hostname!="www.mhlw.go.jp": raise ValueError("unexpected host")
        resp=requests.get(u,timeout=(10,45)); resp.raise_for_status()
        if urlparse(resp.url).hostname!="www.mhlw.go.jp": raise ValueError("unexpected redirect")
        p=folder/name; p.write_bytes(resp.content)
        records.append(dict(url=u,final_url=resp.url,file=str(p.relative_to(out)),bytes=len(resp.content),sha256=hashlib.sha256(resp.content).hexdigest(),acquired_jst=now(),content_type=resp.headers.get("Content-Type")))
        return resp
    try:
        resp=get(url,"index.html"); parser=Links(); parser.feed(resp.content.decode(resp.apparent_encoding or "utf-8", errors="replace"))
        candidates=[]
        for href,label in parser.links:
            u=urljoin(resp.url,href)
            if re.search(r"\.(pdf|xls|xlsx|zip|csv)$",urlparse(u).path,re.I) and urlparse(u).hostname=="www.mhlw.go.jp": candidates.append((u,label))
        for i,(u,label) in enumerate(dict.fromkeys(candidates)):
            try: get(u,f"{i:02d}"+Path(urlparse(u).path).suffix)
            except Exception as e: records.append(dict(url=u,error=str(e)))
        status="candidate_acquired" if any("sha256" in x and not x["file"].endswith("index.html") for x in records) else "no_data_file"
    except Exception as e: status="failed"; records.append(dict(url=url,error=str(e)))
    return dict(month=f"{y}-{mm}",status=status,records=records)
months=[(y,m) for y in range(2017,2024) for m in range(1,13) if (y,m)<(2023,3)]
with cf.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(acquire,months))
(out/"manifest.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
print({s:sum(x["status"]==s for x in results) for s in set(x["status"] for x in results)})
assert len(results)==74
