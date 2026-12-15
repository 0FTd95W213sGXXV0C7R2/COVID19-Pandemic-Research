import json,csv,io,collections
from source_first_pipeline import ROOT,sha,put,dump,now
from source_first_r334_batch import independent
def main():
 d=json.loads((ROOT/"data/audits/CODEX_ISSUE20_PHASE1_3_CHECKPOINT.json").read_bytes())
 results=[]
 for r in d["official_responses"]:
  a=r.get("archive")
  if not a or not a["path"].endswith(".csv"):continue
  p=(ROOT/a["path"]).resolve()
  assert p.is_relative_to(ROOT/"data/raw")
  b=p.read_bytes();assert sha(b)==r["sha256"]==a["sha256"]
  s=b.decode("utf-8-sig",errors="strict")
  rows=list(csv.reader(io.StringIO(s,newline=""),strict=True))
  assert rows==independent(s)
  key="r369_"+r["ids"][0]
  records=[{"row":i,"column":j,"raw_value":v,"source_sha256":sha(b)} for i,row in enumerate(rows,1) for j,v in enumerate(row,1)]
  payload="".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in records).encode()
  out=ROOT/"data/provisional/source_first"/(key+".jsonl");put(out,payload)
  assert [json.loads(x) for x in out.read_text().splitlines()]==records
  results.append({"id":key,"items":r["ids"],"source_url":r["url"],"source_sha256":sha(b),"acquired_at_jst":r["retrieved_at_jst"],"raw_path":a["path"],"rows":len(rows),"cells":len(records),"mismatches":0,"output":str(out.relative_to(ROOT)),"output_sha256":sha(payload),"technical":"PASS","scope":"ALL_ARCHIVED_CSV_CELLS_NOT_RESEARCH_SCOPE","research_qa":"HOLD"})
 assert results
 dump(ROOT/"data/audits/source_first/r369_archive_csv.json",{"recorded_at_jst":now(),"results":results,"new_downloads":0,"analysis":"NOT_RUN"})
if __name__=="__main__":main()
