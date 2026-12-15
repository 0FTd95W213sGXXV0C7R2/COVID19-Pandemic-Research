import pathlib,datetime as d,json,urllib.request,re,hashlib,subprocess
from html.parser import HTMLParser
from urllib.parse import urljoin
D=pathlib.Path("data/raw/h06/calendar");D.mkdir(parents=True,exist_ok=True)
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  if tag=="a":self.links.append(dict(attrs).get("href",""))
def get(u):
 with urllib.request.urlopen(u,timeout=30) as r:return r.read()
out={}
for y in range(2017,2025):
 u=f"https://id-info.jihs.go.jp/surveillance/idwr/calendar/{y}/index.html"
 try:
  b=get(u);(D/f"{y}.html").write_bytes(b);p=Links();p.feed(b.decode("utf-8",errors="replace"))
  links=list(dict.fromkeys(urljoin(u,x) for x in p.links if x.lower().split("?")[0].endswith(".pdf")))
  candidates=[x for x in links if str(y) in x]
  files=[]
  for i,x in enumerate(candidates):
   b=get(x)
   if not b.startswith(b"%PDF"):continue
   f=D/f"{y}_{i}.pdf";f.write_bytes(b)
   txt=subprocess.check_output(["pdftotext","-layout",str(f),"-"]).decode()
   f.with_suffix(".txt").write_text(txt)
   files.append({"url":x,"path":str(f),"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)})
  out[y]={"index":u,"files":files,"status":"archived" if files else "no matching PDF"}
 except Exception as e:out[y]={"index":u,"error":str(e)}
(D/"manifest.json").write_text(json.dumps({"recorded_at_jst":d.datetime.now(d.timezone(d.timedelta(hours=9))).isoformat(),"years":out,"scope":"archive only; date comparison pending"},ensure_ascii=False,indent=2))
