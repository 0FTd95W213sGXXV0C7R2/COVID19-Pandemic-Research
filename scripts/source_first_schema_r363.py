import json,subprocess,collections
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_evidence_r360 import ROOT,verify
def inspect(d):
 if not isinstance(d,dict):return "UNSUPPORTED",None
 keys=("N","k","matched","mismatch","indeterminate")
 if all(type(d.get(k)) is int for k in keys):
  n,k,m,b,u=(d[x] for x in keys)
  if not (0<k<=n and min(m,b,u)>=0 and m+b+u==k):return "INVALID_COUNTS",None
  return "COUNT_SCHEMA",dict(population=n,sample=k,matched=m,mismatch=b,indeterminate=u,full_sample=k==n)
 return "UNSUPPORTED",None
def main():
 m=json.loads((ROOT/"data/audits/source_first/r361_evidence_manifest.json").read_bytes())
 cache={}; rows=[]
 for item in m["items"]:
  refs=[]
  for e in item["candidates"]:
   url=e["url"]
   if url not in cache:
    v=verify(url,e.get("sha256"))
    status="HOLD_INTEGRITY"; details=None
    if v["status"]=="VERIFIED_BYTES":
     try:
      d=json.loads(subprocess.check_output(["git","cat-file","blob",e["commit"]+":"+e["path"]],cwd=ROOT))
      status,details=inspect(d)
     except (ValueError,UnicodeError):status="UNSUPPORTED"
    cache[url]={"url":url,"integrity":v["status"],"schema":status,"counts":details}
   refs.append(url)
  rows.append({"id":item["id"],"candidate_urls":refs,"decision":"HOLD_SCOPE_MAPPING"})
 assert len(rows)==109
 assert inspect(dict(N=10,k=5,matched=5,mismatch=0,indeterminate=0))[0]=="COUNT_SCHEMA"
 assert inspect(dict(N=10,k=5,matched=6,mismatch=0,indeterminate=0))[0]=="INVALID_COUNTS"
 assert inspect(dict(N=10,k=True,matched=1,mismatch=0,indeterminate=0))[0]=="UNSUPPORTED"
 assert inspect([])[0]=="UNSUPPORTED"
 result={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"items":rows,"files":list(cache.values()),"schema_counts":dict(collections.Counter(x["schema"] for x in cache.values())),"synthetic_checks":4,"new_original_comparisons":0,"full_condition_passes":0,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r363_schema_audit.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
