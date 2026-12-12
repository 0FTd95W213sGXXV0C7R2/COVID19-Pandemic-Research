import copy,json,tempfile,hashlib
from pathlib import Path
from source_first_pipeline import acquire,ROOT,now,dump
receipt=ROOT/"data/audits/R356_JPSRE_MULTICHUNK_RECEIPT.json"
original=json.loads(receipt.read_text())
cfg=next(x for x in json.loads((ROOT/"data/requests/r340_pipeline.json").read_text())["jobs"] if x["id"]=="r357_jpsre_multichunk")
expected=(ROOT/cfg["raw"]).read_bytes()
results=[]
def check(name,mutate,valid=False,archive=None):
 obj=copy.deepcopy(original);mutate(obj)
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/"raw.csv"; q=Path(d)/"receipt.json";q.write_text(json.dumps(obj))
  if archive is not None:p.write_bytes(archive)
  before=p.read_bytes() if p.exists() else None
  try:
   b,mode,_=acquire(dict(cfg,jpsre_receipt=str(q)),p)
  except (ValueError,AssertionError,KeyError,TypeError) as e:
   if valid:raise
   assert (p.read_bytes() if p.exists() else None)==before
   results.append(dict(name=name,result="PASS",rejected=True,error=type(e).__name__))
  else:
   assert valid and b==expected and p.read_bytes()==expected and mode=="JPSRE_RECEIPT_VERIFIED",name
   results.append(dict(name=name,result="PASS",rejected=False,sha256=hashlib.sha256(b).hexdigest()))
def change(i,k,v):return lambda x:x["chunks"][i].__setitem__(k,v)
check("real_three_chunks",lambda x:None,True,expected)
check("new_archive",lambda x:None,True)
check("missing_middle",lambda x:x["chunks"].pop(1))
check("missing_last",lambda x:x["chunks"].pop())
check("duplicate",lambda x:x["chunks"].insert(1,copy.deepcopy(x["chunks"][0])))
check("reordered",lambda x:x["chunks"].reverse())
check("empty",lambda x:x["chunks"].clear())
check("offset",change(1,"chunkOffset",257))
check("next_offset",change(0,"nextOffset",255))
check("premature_end",change(0,"complete",True))
check("missing_end",change(2,"complete",False))
check("invalid_base64",change(0,"base64","!"))
check("chunk_hash",change(0,"chunkSha256","0"*64))
check("original_hash",change(1,"originalSha256","0"*64))
check("provenance",change(1,"provenanceSha256","0"*64))
check("chunk_size",change(0,"chunkBytes",255))
check("total_size",change(1,"originalBytes",659))
check("archive_conflict",lambda x:None,False,b"conflicting archive")
dump(ROOT/"data/audits/source_first/r358_multichunk_tests.json",dict(recorded_at_jst=now(),tests=results,passed=len(results),analysis="NOT_RUN",research_qa="UNCHANGED"))
print(json.dumps(results))
