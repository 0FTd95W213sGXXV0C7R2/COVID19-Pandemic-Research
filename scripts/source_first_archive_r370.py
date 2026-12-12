import json,io
from source_first_pipeline import ROOT,sha,put,dump,now
from source_first_r335_xlsx import inspect
from openpyxl import load_workbook
def main():
 d=json.loads((ROOT/"data/audits/CODEX_ISSUE20_PHASE1_3_CHECKPOINT.json").read_bytes())
 results=[]
 for r in d["official_responses"]:
  a=r.get("archive")
  if not a or not a["path"].endswith((".xlsx",".xls",".pdf")):continue
  p=(ROOT/a["path"]).resolve()
  result={"items":r["ids"],"raw_path":a["path"],"source_url":r["url"],"acquired_at_jst":r["retrieved_at_jst"],"research_qa":"HOLD"}
  try:
   assert p.is_relative_to(ROOT/"data/raw")
   b=p.read_bytes();assert sha(b)==r["sha256"]==a["sha256"]
   result["source_sha256"]=sha(b)
   if p.suffix==".xlsx":
    book=load_workbook(p,read_only=True,data_only=True)
    sheets=[{"name":w.title,"rows":w.max_row,"columns":w.max_column,"preview":[]} for w in book.worksheets];book.close()
    meta={"id":r["ids"][0],"url":r["url"],"sha256":sha(b),"bytes":len(b),"sheets":sheets}
    buf=io.StringIO();details=inspect(a["path"],meta,buf)
    for sheet in details["sheets"]:sheet["legacy_preview"]="NOT_AVAILABLE"
    payload=buf.getvalue().encode()
    result.update(technical="PASS",scope="PHYSICAL_XML_CELLS_ONLY",details=details,cells=details["cells"],mismatches=0)
   elif p.suffix==".pdf":
    import pymupdf
    from pypdf import PdfReader
    with pymupdf.open(stream=b,filetype="pdf") as doc:
     other=PdfReader(io.BytesIO(b));assert len(doc)==len(other.pages)
     records=[{"page":i+1,"text_mupdf":page.get_text(),"text_pypdf":other.pages[i].extract_text() or ""} for i,page in enumerate(doc)]
    payload="".join(json.dumps(x,ensure_ascii=False)+"\n" for x in records).encode()
    result.update(technical="HOLD",scope="PAGE_COUNT_ONLY_TEXT_NOT_RECONCILED",pages=len(records))
   else:
    result.update(technical="HOLD",scope="LEGACY_XLS_ADAPTER_REQUIRED");results.append(result);continue
   out=ROOT/"data/provisional/source_first"/("r370_"+r["ids"][0]+".jsonl")
   put(out,payload);result.update(output=str(out.relative_to(ROOT)),output_sha256=sha(payload))
  except Exception as e:result.update(technical="HOLD",error=type(e).__name__+": "+str(e))
  results.append(result)
 assert len(results)==7
 dump(ROOT/"data/audits/source_first/r370_archives.json",{"recorded_at_jst":now(),"results":results,"new_downloads":0,"analysis":"NOT_RUN"})
if __name__=="__main__":main()
