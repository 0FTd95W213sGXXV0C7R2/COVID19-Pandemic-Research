"""Read-only official source probe; no statistical analysis."""
import hashlib, json, urllib.request, urllib.parse, zipfile, io
from datetime import datetime, timezone, timedelta
from html.parser import HTMLParser
URL="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000198757_00004.html"
class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]
    def handle_starttag(self, tag, attrs):
        if tag=="a":
            href=dict(attrs).get("href","")
            u=urllib.parse.urljoin(URL,href)
            if urllib.parse.urlparse(u).hostname=="www.mhlw.go.jp" and u.lower().endswith(".xlsx"):
                self.links.append(u)
def get(url):
    with urllib.request.urlopen(url,timeout=30) as r:
        if urllib.parse.urlparse(r.geturl()).hostname!="www.mhlw.go.jp":
            raise ValueError("unexpected redirect")
        return r.read(20_000_001)
def main():
    p=Links(); p.feed(get(URL).decode("utf-8",errors="replace"))
    records=[]
    for u in dict.fromkeys(p.links):
        rec={"url":u,"recorded_jst":datetime.now(timezone(timedelta(hours=9))).isoformat()}
        try:
            b=get(u)
            if len(b)>20_000_000: raise ValueError("size limit")
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                if "xl/workbook.xml" not in z.namelist(): raise ValueError("not XLSX")
                if z.testzip(): raise ValueError("CRC failure")
            rec.update(status="format_pass",bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
        except Exception as e: rec.update(status="failed",error=str(e))
        records.append(rec)
    print(json.dumps(records,ensure_ascii=False,indent=2))
    if not records or any(r["status"]!="format_pass" for r in records): raise SystemExit(1)
if __name__=="__main__": main()
