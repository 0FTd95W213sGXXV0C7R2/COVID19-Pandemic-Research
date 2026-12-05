"""Inventory official definition-table links, without downloading originals."""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
from urllib.request import urlopen
import json, re, unicodedata
EXPECTED={"0318第2号":2,"0419第5号":1,"0524第1号":1,"0816第1号":1,"1115第7号":1,"0314第2号":1,"0829第4号":1,"1121第5号":1}
from datetime import datetime,timezone,timedelta
URL="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000188411_00037.html"
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(); self.row=None; self.href=None; self.rows=[]
    def handle_starttag(self,tag,attrs):
        if tag=="tr": self.row={"text":[],"links":[]}
        if tag=="a" and self.row is not None:
            href=dict(attrs).get("href","")
            u=urljoin(URL,href)
            if urlparse(u).hostname=="www.mhlw.go.jp" and urlparse(u).scheme=="https" and urlparse(u).path.lower().endswith((".xlsx",".xls",".zip")):
                self.row["links"].append(u)
    def handle_data(self,data):
        if self.row is not None: self.row["text"].append(data.strip())
    def handle_endtag(self,tag):
        if tag=="tr" and self.row is not None:
            s=" ".join(filter(None,self.row["text"]))
            if "定義テーブル" in s and self.row["links"]:
                n=unicodedata.normalize("NFKC",s)
                matches=[k for k in EXPECTED if k in n]
                if len(matches)==1:
                    k=matches[0]
                    links=self.row["links"]
                    if len(links)!=EXPECTED[k]: raise ValueError("unexpected link count: "+k)
                    self.rows.append({"notice":k,"row_text":s,"url":links[-1],"candidate":True})
            self.row=None
def main():
    with urlopen(URL,timeout=30) as r:
        p=Parser(); p.feed(r.read().decode("utf-8"))
    print(json.dumps({"source":URL,"recorded_jst":datetime.now(timezone(timedelta(hours=9))).isoformat(),"rows":p.rows,"expected_rows":8,"count_matches":{r["notice"] for r in p.rows}==set(EXPECTED) and len(p.rows)==8},ensure_ascii=False,indent=2))
    if len(p.rows)!=8 or {r["notice"] for r in p.rows}!=set(EXPECTED): raise SystemExit(1)
if __name__=="__main__": main()
