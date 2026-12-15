import urllib.request,urllib.parse,html.parser,pathlib,hashlib,json,datetime,zipfile
url="https://id-info.jihs.go.jp/surveillance/idwr/annual/2024/syulist/index.html"
d=pathlib.Path("data/raw/h06/weekly_2024_annual");d.mkdir(parents=True,exist_ok=True)
def get(u):
    with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Research archive/1.0"}),timeout=60) as r:return r.read(),r.geturl()
class Links(html.parser.HTMLParser):
    def __init__(self):super().__init__();self.href=None;self.label="";self.links={}
    def handle_starttag(self,t,a):
        if t=="a":self.href=dict(a).get("href");self.label=""
    def handle_data(self,s):
        if self.href:self.label+=s
    def handle_endtag(self,t):
        if t=="a" and self.href:self.links[self.label.strip()]=self.href;self.href=None
raw,final=get(url);(d/"catalog.html").write_bytes(raw)
p=Links();p.feed(raw.decode("utf-8"))
out=[]
for table in ["8-1","8-2","14-1","22-3"]:
    matches=[v for k,v in p.links.items() if k.replace(" ","").startswith("第"+table+"表")]
    assert len(matches)==1,(table,matches)
    u=urllib.parse.urljoin(final,matches[0]);b,f=get(u)
    assert urllib.parse.urlparse(f).hostname in {"id-info.jihs.go.jp","www.niid.go.jp","www.jihs.go.jp"}
    ext=".xlsx" if b.startswith(b"PK") else ".xls" if b.startswith(bytes.fromhex("d0cf11e0a1b11ae1")) else None
    assert ext,(table,b[:20])
    path=d/("table_"+table+ext);path.write_bytes(b)
    sha=hashlib.sha256(b).hexdigest();assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    out.append({"table":table,"url":u,"final_url":f,"path":str(path),"bytes":len(b),"sha256":sha})
(d/"manifest.json").write_text(json.dumps({"recorded_at_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"catalog_url":url,"catalog_sha256":hashlib.sha256(raw).hexdigest(),"files":out},ensure_ascii=False,indent=2))
