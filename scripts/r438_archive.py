import json, pathlib, hashlib, urllib.request, concurrent.futures, datetime, re
root=pathlib.Path("data/raw/research/r438")
root.mkdir(parents=True,exist_ok=True)
urls={}
def walk(x):
 if isinstance(x,dict):
  for k,v in x.items():
   if k=="url" and isinstance(v,str) and v.startswith("https://"): urls[v]=True
   else: walk(v)
 elif isinstance(x,list):
  for v in x: walk(v)
for p in pathlib.Path("data/audits").glob("R43[3-7]_CHATGPT*.json"): walk(json.loads(p.read_text()))
def get(url):
 req=urllib.request.Request(url,headers={"User-Agent":"Research archive/1.0","Accept":"*/*"})
 with urllib.request.urlopen(req,timeout=25) as r:
  b=r.read(25000001); return b,r.geturl(),r.headers.get("Content-Type","")
def work(url):
 row={"url":url}
 try:
  b,final,typ=get(url)
  if len(b)>25000000 or not b: raise ValueError("size")
  if not b.startswith(b"%PDF-") and (re.search(rb"captcha|verify you are human|access denied|just a moment",b[:15000],re.I) or "html" not in typ.lower()): raise ValueError("unverified response")
  if "/_pdf/" in url and not b.startswith(b"%PDF-"): raise ValueError("not PDF")
  p=root/(hashlib.sha256(url.encode()).hexdigest()[:20]+(".pdf" if b.startswith(b"%PDF-") else ".html"))
  p.write_bytes(b)
  row.update(path=str(p),final_url=final,content_type=typ,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),readback= p.read_bytes()==b)
  try:
   b2,_,_=get(url); row["repeat_http_match"]=hashlib.sha256(b2).hexdigest()==row["sha256"]
  except Exception as e: row["repeat_error"]=str(e)
 except Exception as e: row["error"]=str(e)
 return row
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: rows=list(ex.map(work,sorted(urls)))
out={"recorded_at_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"rows":rows,"saved":sum("path" in r for r in rows),"repeat_matches":sum(r.get("repeat_http_match",False) for r in rows),"limitations":"Repeat HTTP retrieval is not an independent provider; HTML identity and research scope require review. No QA promotion."}
pathlib.Path("data/audits/R438_ORIGINAL_ARCHIVE.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
