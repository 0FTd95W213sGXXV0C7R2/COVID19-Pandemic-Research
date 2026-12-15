import json,io,collections,re,unicodedata
import pymupdf,pdfplumber
from source_first_pipeline import ROOT,sha,put,dump,now
def norm(s):return unicodedata.normalize("NFC",s or "").strip()
def main():
 d=json.loads((ROOT/"data/audits/CODEX_ISSUE20_PHASE1_3_CHECKPOINT.json").read_bytes())
 results=[]
 for r in d["official_responses"]:
  a=r.get("archive")
  if not a or not a["path"].endswith(".pdf"):continue
  result={"items":r["ids"],"source_url":r["url"],"research_qa":"HOLD"}
  try:
   b=(ROOT/a["path"]).read_bytes();assert sha(b)==r["sha256"]==a["sha256"]
   result.update(source_sha256=sha(b),acquired_at_jst=r["retrieved_at_jst"])
   records=[]
   with pymupdf.open(stream=b,filetype="pdf") as doc,pdfplumber.open(io.BytesIO(b)) as other:
    assert len(doc)==len(other.pages)
    for i,(p,q) in enumerate(zip(doc,other.pages),1):
     # Compare numeric word tokens by text and spatial overlap, not reading order.
     def numeric(s):return bool(re.fullmatch(r"[+−-]?[0-9０-９][0-9０-９,.，．%％]*",s))
     aa=[(norm(w[4]),tuple(w[:4])) for w in p.get_text("words") if numeric(norm(w[4]))]
     bb=[(norm(w["text"]),(w["x0"],w["top"],w["x1"],w["bottom"])) for w in q.extract_words() if numeric(norm(w["text"]))]
     used=set()
     for text,box in aa:
      candidates=[j for j,(t,z) in enumerate(bb) if j not in used and t==text and min(box[2],z[2])>max(box[0],z[0]) and min(box[3],z[3])>max(box[1],z[1])]
      status="MATCH" if len(candidates)==1 else "AMBIGUOUS" if candidates else "UNMATCHED"
      if len(candidates)==1:used.add(candidates[0])
      records.append({"page":i,"text":text,"bbox":box,"status":status,"other_bbox":bb[candidates[0]][1] if len(candidates)==1 else None})
     for j,(t,z) in enumerate(bb):
      if j not in used:records.append({"page":i,"text":t,"bbox":z,"status":"OTHER_UNMATCHED"})
   counts=dict(collections.Counter(x["status"] for x in records))
   payload="".join(json.dumps(x,ensure_ascii=False)+"\n" for x in records).encode()
   out=ROOT/"data/provisional/source_first"/("r373_"+r["ids"][0]+".jsonl");put(out,payload)
   result.update(technical="HOLD",scope="NUMERIC_WORD_SPATIAL_COMPARISON_NOT_TABLE_CELL_CERTIFICATION",counts=counts,output=str(out.relative_to(ROOT)),output_sha256=sha(payload))
  except Exception as e:result.update(technical="HOLD",error=type(e).__name__+": "+str(e))
  results.append(result)
 assert len(results)==2
 dump(ROOT/"data/audits/source_first/r373_pdf.json",{"recorded_at_jst":now(),"results":results,"analysis":"NOT_RUN"})
if __name__=="__main__":main()
