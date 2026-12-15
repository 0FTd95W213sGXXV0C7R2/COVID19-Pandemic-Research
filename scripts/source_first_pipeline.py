import csv,io,json,hashlib,re,time,urllib.request,urllib.parse
import http.client
import os
from tempfile import NamedTemporaryFile
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_r334_batch import independent
ROOT=Path(__file__).resolve().parents[1]
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with NamedTemporaryFile(dir=p.parent,delete=False) as f:
  t=Path(f.name)
  try:
   f.write(b);f.flush();os.fsync(f.fileno());f.close();t.replace(p)
  finally:
   t.unlink(missing_ok=True)
 assert p.read_bytes()==b
def dump(p,x):put(p,(json.dumps(x,ensure_ascii=False,indent=2)+"\n").encode())
def acquire(c,p):
 if c.get("jpsre_receipt"):
  import base64
  envelope=json.loads((ROOT/c["jpsre_receipt"]).read_text())
  chunks=envelope["chunks"] if "chunks" in envelope else [json.loads(envelope["readback"]["content"])]
  if not chunks:raise ValueError("empty transfer")
  parts=[]; offset=0; total=chunks[0]["originalBytes"]
  if type(total) is not int or not 0<total<=16000000:raise ValueError("invalid original size")
  for i,chunk in enumerate(chunks):
   part=base64.b64decode(chunk["base64"],validate=True)
   end=offset+len(part); final=i==len(chunks)-1
   if not (chunk["chunkOffset"]==offset and 0<len(part)==chunk["chunkBytes"] and end<=total and sha(part)==chunk["chunkSha256"] and chunk["originalBytes"]==total and chunk["originalSha256"]==c["sha256"] and chunk["provenanceSha256"]==c["provenance_sha256"] and chunk["complete"] is final and chunk["nextOffset"]==(None if final else end) and (end==total)==final):
    raise ValueError("invalid chunk sequence or integrity")
   parts.append(part);offset=end
  b=b"".join(parts)
  if len(b)!=total or sha(b)!=c["sha256"]:raise ValueError("original integrity mismatch")
  if p.exists():assert p.read_bytes()==b,"JPSRE original differs from archive"
  else:put(p,b)
  return b,"JPSRE_RECEIPT_VERIFIED",c["acquired_at_jst"]
 receipt=p.with_suffix(p.suffix+".acquisition.json")
 staged=p.with_suffix(p.suffix+".pending")
 if receipt.exists():
  meta=json.loads(receipt.read_text())
  saved=p if p.exists() else staged
  if meta["url"]!=c["url"] or not saved.exists() or sha(saved.read_bytes())!=meta["sha256"] or saved.stat().st_size!=meta["bytes"]:raise ValueError("checkpoint integrity failure")
  if c.get("sha256") and c["sha256"]!=meta["sha256"]:raise ValueError("checkpoint version mismatch")
  if saved==staged:staged.replace(p)
  return p.read_bytes(),"RESUMED",meta["acquired_at_jst"]
 if p.exists():
  b=p.read_bytes()
  if c.get("sha256"):
   if sha(b)!=c["sha256"]:raise ValueError("cached original hash mismatch")
  elif c.get("git_blob_sha"):
   if hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()!=c["git_blob_sha"]:raise ValueError("Git blob mismatch")
  else:raise ValueError("missing original identity")
  return b,"REUSED",c["acquired_at_jst"]
 if c.get("route")!="official_direct" or not c.get("jpsre_unavailable_reason"):raise ValueError("JPSRE acquisition required")
 url=c["url"]; host=urllib.parse.urlparse(url).hostname
 if urllib.parse.urlparse(url).scheme!="https" or host not in c["allowed_hosts"]:raise ValueError("unapproved URL")
 class Redirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,req,fp,code,msg,headers,newurl):
   u=urllib.parse.urlparse(newurl)
   if u.scheme!="https" or u.hostname not in c["allowed_hosts"]:raise ValueError("unapproved redirect")
   return super().redirect_request(req,fp,code,msg,headers,newurl)
 for n in range(3):
  try:
   with urllib.request.build_opener(Redirect()).open(urllib.request.Request(url,headers={"User-Agent":"Research source archive/1.0"}),timeout=30) as f:
    b=f.read(30_000_001)
    length=f.headers.get("Content-Length")
    if isinstance(length,str) and len(b)!=int(length):raise http.client.IncompleteRead(b)
   if not b or len(b)>30_000_000 or (c.get("sha256") and sha(b)!=c["sha256"]):raise ValueError("source size or version mismatch")
   at=now()
   put(staged,b)
   dump(receipt,{"url":url,"sha256":sha(b),"acquired_at_jst":at,"bytes":len(b),"route":"official_direct"})
   staged.replace(p)
   return b,"DOWNLOADED",at
  except (OSError,http.client.IncompleteRead):
   if n==2:raise
   time.sleep(2**n)
def run(c):
 key=c["id"]
 if not re.fullmatch(r"[A-Za-z0-9_-]+",key):raise ValueError("invalid job id")
 raw=(ROOT/c["raw"]).resolve(); assert raw.is_relative_to(ROOT/"data/raw"),"invalid raw path"; out=ROOT/"data/provisional/source_first"/(key+".jsonl")
 audit=ROOT/"data/audits/source_first"/(key+".json")
 result={"id":key,"recorded_at_jst":now(),"research_qa":"HOLD","analysis":"NOT_RUN","formal_adoption":False}
 try:
  b,mode,at=acquire(c,raw)
  if c.get("require_resume"):assert mode=="RESUMED","expected persisted checkpoint"
  result.update(source_url=c["url"],source_sha256=sha(b),acquired_at_jst=at,acquisition=mode,raw_path=c["raw"])
  if c["format"]=="ocr":
   import pymupdf,subprocess,tempfile
   doc=pymupdf.open(stream=b,filetype="pdf"); records=[]
   assert len(doc)==c["expected_pages"]
   with tempfile.TemporaryDirectory() as d:
    for i,page in enumerate(doc):
     outputs=[]
     for dpi in (250,350):
      path=Path(d)/("page-"+str(i)+"-"+str(dpi)+".png")
      page.get_pixmap(dpi=dpi).save(path)
      t=subprocess.run(["tesseract",str(path),"stdout","-l","jpn+eng","--psm","6"],capture_output=True,check=True,timeout=90).stdout.decode("utf-8")
      outputs.append(t)
     norm=lambda s:re.sub(r"\s+","",s)
     checks={term:[term in norm(t) for t in outputs] for term in c["expected_terms"]}
     records.append(dict(page=i+1,text_250=outputs[0],text_350=outputs[1],term_checks=checks,source_sha256=sha(b)))
   payload="".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in records).encode();put(out,payload)
   result.update(technical="PASS" if all(all(v) for x in records for v in x["term_checks"].values()) else "HOLD",verification_scope="OCR_TWO_RESOLUTIONS_TERM_CHECK_ONLY",independent_engine=False,full_cell_comparison=False,pages=len(records),output=str(out.relative_to(ROOT)),output_sha256=sha(payload))
   dump(audit,result);return result
  if c["format"]=="html":
   from bs4 import BeautifulSoup
   from lxml import html
   s=b.decode(c["encoding"],errors="strict")
   soup=BeautifulSoup(s,"html.parser"); tree=html.fromstring(s,parser=html.HTMLParser(encoding=c["encoding"]))
   for term in c["expected_terms"]:
    assert term in soup.get_text() and term in tree.text_content(),"HTML term mismatch"
   records=[]
   for i,table in enumerate(soup.find_all("table"),1):
    for j,row in enumerate(table.find_all("tr"),1):
     for k,cell in enumerate(row.find_all(["th","td"],recursive=False),1):
      records.append(dict(table=i,row=j,column=k,raw_value=cell.get_text(),rowspan=cell.get("rowspan","1"),colspan=cell.get("colspan","1"),source_sha256=sha(b)))
   links=[dict(kind="link",position=i,raw_value=a.get_text(),href=a["href"],source_sha256=sha(b)) for i,a in enumerate(soup.find_all("a",href=True),1)]
   from collections import Counter
   left=[x["href"] for x in links]; right=tree.xpath("//a[@href]/@href")
   normalized=lambda v:v.replace("\r\n","\n").replace("\r","\n")
   result["link_line_ending_differences"]=sum(a!=z for a,z in zip(left,right))
   if [normalized(v) for v in left]!=[normalized(v) for v in right]:
    result["link_diagnostics"]={"bs4_count":len(left),"lxml_count":len(right),"bs4_only":list((Counter(left)-Counter(right)).items())[:30],"lxml_only":list((Counter(right)-Counter(left)).items())[:30],"first_difference":next((i for i,(a,z) in enumerate(zip(left,right)) if a!=z),None)}
    raise ValueError("HTML link mismatch; diagnostics recorded")
   records+=links
   payload="".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in records).encode();put(out,payload)
   result.update(technical="PASS",verification_scope="TERMS_AND_LINKS",full_cell_comparison=False,links=len(links),records=len(records),output=str(out.relative_to(ROOT)),output_sha256=sha(payload))
   dump(audit,result);return result
  if c["format"]=="pdf":
   import pymupdf
   from pypdf import PdfReader
   doc=pymupdf.open(stream=b,filetype="pdf"); other=PdfReader(io.BytesIO(b))
   assert len(doc)==len(other.pages)>0
   if "expected_pages" in c:assert len(doc)==c["expected_pages"]
   records=[]; text1=[]; text2=[]
   for i,page in enumerate(doc):
    t=page.get_text(); u=other.pages[i].extract_text() or ""
    if not t.strip() or not u.strip():raise ValueError("OCR or manual review required")
    text1.append(t);text2.append(u)
    for block in page.get_text("blocks"):
     if block[6]==0:records.append(dict(page=i+1,bbox=list(block[:4]),raw_value=block[4],source_sha256=sha(b)))
   norm=lambda s:re.sub(r"\s+","",s)
   for term,expected in c["expected_terms"].items():
    assert (term in norm("".join(text1)))==expected and (term in norm("".join(text2)))==expected,"PDF term mismatch: "+term
   payload="".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in records).encode();put(out,payload)
   result.update(technical="PASS",verification_scope="PAGE_COUNT_AND_PREDECLARED_TERMS_ONLY",full_cell_comparison=False,pages=len(doc),blocks=len(records),output=str(out.relative_to(ROOT)),output_sha256=sha(payload))
   doc.close();dump(audit,result);return result
  if c["format"]=="api_wrapper":
   from source_first_r336_api import canonical_key,typed
   wrapper=json.loads(b)
   records=[]; seen=set()
   for spec in c["receipts"]:
    item=wrapper[spec["receipt"]]; prov=item["provenance"]; response=item["data"]["GET_STATS_DATA"]; data=response["STATISTICAL_DATA"]; vals=data["DATA_INF"]["VALUE"]
    if isinstance(vals,dict):vals=[vals]
    assert int(response["RESULT"]["STATUS"])==int(prov["upstreamStatus"])==0
    page=prov["pagination"]; assert int(page["FROM_NUMBER"])==1 and int(page["TO_NUMBER"])==int(page["TOTAL_NUMBER"])==len(vals)==spec["rows"]
    assert item["pageAudit"]["complete"] and item["pageAudit"]["rows"]==len(vals)
    table=str(data["TABLE_INF"]["@id"]); assert table==spec["table_id"]
    for i,v in enumerate(vals,1):
     k=canonical_key(table,v); assert k not in seen; seen.add(k)
     number,state=typed(v["$"]); records.append(dict(receipt=spec["receipt"],position=i,table_id=table,coordinates={k:z for k,z in v.items() if k.startswith("@")},raw_value=v["$"],numeric_value=number,value_state=state,source_bundle_sha256=sha(b)))
   payload="".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in records).encode(); put(out,payload)
   result.update(technical="PASS",verification_scope="WRAPPER_ONLY",upstream_raw_bytes_verified=False,cells=len(records),output=str(out.relative_to(ROOT)),output_sha256=sha(payload))
   dump(audit,result); return result
  if c["format"]=="xlsx":
   from source_first_r335_xlsx import inspect
   buf=io.StringIO()
   details=inspect(c["raw"],c["metadata"],buf)
   payload=buf.getvalue().encode()
   put(out,payload)
   result.update(technical="PASS",cells=details["cells"],mismatches=0,output=str(out.relative_to(ROOT)),output_sha256=sha(payload),details=details)
   dump(audit,result)
   return result
  if c["format"]!="csv":raise ValueError("format adapter not yet integrated")
  s=b.decode(c["encoding"],errors="strict")
  rows=list(csv.reader(io.StringIO(s,newline=""),strict=True))
  assert rows==independent(s),"independent CSV mismatch"
  assert len(rows)==c["expected_rows"] and sum(map(len,rows))==c["expected_cells"],"scope mismatch"
  if c.get("scope_profile"):
   from source_first_scope import scope_check
   result["bounded_scope"]=scope_check(rows,c["scope_profile"])
  records=[{"row":i,"column":j,"raw_value":v,"source_sha256":sha(b)} for i,row in enumerate(rows,1) for j,v in enumerate(row,1)]
  payload="".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in records).encode()
  put(out,payload)
  assert [json.loads(x) for x in out.read_text().splitlines()]==records
  result.update(technical="PASS",cells=len(records),mismatches=0,output=str(out.relative_to(ROOT)),output_sha256=sha(payload),qa_conditions={"register":"HOLD","required_scope":"HOLD","granularity":"HOLD","source_url":"PASS","acquisition_date":"PASS","evidence":"PENDING_REMOTE","readback":"PENDING_REMOTE"})
 except Exception as e:
  result.update(technical="HOLD",error=type(e).__name__+": "+str(e))
 dump(audit,result)
 return result
def run_batch(config):
 jobs=config["jobs"]
 if len({job["id"] for job in jobs}) != len(jobs):
  raise ValueError("duplicate job id")
 results={}
 for job in jobs:
  parent=job.get("catalog_job")
  try:
   if parent:
    catalog=results[parent]
    if catalog["technical"]!="PASS":
     raise ValueError("catalog verification required")
    data=(ROOT/catalog["output"]).read_bytes()
    if sha(data)!=catalog["output_sha256"]:
     raise ValueError("catalog extraction integrity mismatch")
    matches=[]
    for line in data.splitlines():
     record=json.loads(line)
     if record.get("kind")=="link" and urllib.parse.urljoin(catalog["source_url"],record["href"])==job["url"]:
      matches.append(record["position"])
    if len(matches)!=1:
     raise ValueError("expected unique source in verified catalog")
   result=run(job)
   if parent:
    result["catalog_evidence"]={"job":parent,"link_position":matches[0],"sha256":catalog["source_sha256"]}
    dump(ROOT/"data/audits/source_first"/(job["id"]+".json"),result)
  except (KeyError,ValueError) as exc:
   result={"id":job["id"],"technical":"HOLD","error":str(exc),"analysis":"NOT_RUN"}
  results[job["id"]]=result
  dump(ROOT/"data/audits/source_first/batch.json",{"recorded_at_jst":now(),"results":list(results.values()),"analysis":"NOT_RUN"})
 return list(results.values())


if __name__=="__main__":
 import sys
 from source_first_scope import prepare
 config=json.loads(Path(sys.argv[1]).read_text())
 config["jobs"].extend(prepare())
 run_batch(config)
