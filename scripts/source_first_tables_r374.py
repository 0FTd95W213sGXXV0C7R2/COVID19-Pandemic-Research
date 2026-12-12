import json,io,collections,unicodedata
import pymupdf,pdfplumber
from source_first_pipeline import ROOT,sha,put,dump,now
def norm(v):return None if v is None else unicodedata.normalize("NFC",v).strip()
def close(a,b):return all(abs(x-y)<=3 for x,y in zip(a,b))
def main():
 d=json.loads((ROOT/"data/audits/CODEX_ISSUE20_PHASE1_3_CHECKPOINT.json").read_bytes())
 results=[]
 for r in d["official_responses"]:
  a=r.get("archive")
  if not a or not a["path"].endswith(".pdf"):continue
  result={"items":r["ids"],"source_url":r["url"],"technical":"HOLD","research_qa":"HOLD"}
  try:
   b=(ROOT/a["path"]).read_bytes();assert sha(b)==r["sha256"]==a["sha256"]
   records=[];pages=[]
   with pymupdf.open(stream=b,filetype="pdf") as doc,pdfplumber.open(io.BytesIO(b)) as other:
    assert len(doc)==len(other.pages)
    for i,(p,q) in enumerate(zip(doc,other.pages),1):
     aa=p.find_tables().tables;bb=q.find_tables();used=set()
     pages.append({"page":i,"mupdf_tables":len(aa),"pdfplumber_tables":len(bb)})
     for t in aa:
      candidates=[j for j,z in enumerate(bb) if j not in used and close(t.bbox,z.bbox)]
      if len(candidates)!=1:
       records.append({"page":i,"bbox":t.bbox,"status":"TABLE_UNMATCHED_OR_AMBIGUOUS"});continue
      j=candidates[0];used.add(j);z=bb[j];x=t.extract();y=z.extract()
      for row in range(max(len(x),len(y))):
       u=x[row] if row<len(x) else [];v=y[row] if row<len(y) else []
       for col in range(max(len(u),len(v))):
        present=col<len(u) and col<len(v)
        left=u[col] if col<len(u) else None;right=v[col] if col<len(v) else None
        box1=t.rows[row].cells[col] if row<len(t.rows) and col<len(t.rows[row].cells) else None
        box2=z.rows[row].cells[col] if row<len(z.rows) and col<len(z.rows[row].cells) else None
        geom=(box1 is None and box2 is None) or (box1 is not None and box2 is not None and close(box1,box2))
        records.append({"page":i,"table_bbox":t.bbox,"row":row+1,"column":col+1,"left":left,"right":right,"left_bbox":box1,"right_bbox":box2,"status":"MATCH" if present and geom and norm(left)==norm(right) else "CELL_HOLD"})
     for j,z in enumerate(bb):
      if j not in used:records.append({"page":i,"bbox":z.bbox,"status":"OTHER_TABLE_UNMATCHED"})
   payload="".join(json.dumps(x,ensure_ascii=False)+"\n" for x in records).encode()
   out=ROOT/"data/provisional/source_first"/("r374_"+r["ids"][0]+".jsonl");put(out,payload)
   result.update(source_sha256=sha(b),pages=pages,counts=dict(collections.Counter(x["status"] for x in records)),output=str(out.relative_to(ROOT)),output_sha256=sha(payload),scope="DETECTED_TABLE_CANDIDATES_SHARED_ALGORITHM_LINEAGE_NOT_FULL_INDEPENDENCE")
  except Exception as e:result["error"]=type(e).__name__+": "+str(e)
  results.append(result)
 assert len(results)==2
 dump(ROOT/"data/audits/source_first/r374_tables.json",{"recorded_at_jst":now(),"results":results,"analysis":"NOT_RUN"})
if __name__=="__main__":main()
