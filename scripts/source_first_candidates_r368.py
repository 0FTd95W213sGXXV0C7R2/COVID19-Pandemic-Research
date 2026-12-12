import json,collections,urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_evidence_r360 import ROOT
def main():
 ledger=json.loads((ROOT/"data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json").read_bytes())
 matrix=json.loads((ROOT/"data/audits/source_first/r366_condition_matrix.json").read_bytes())
 import hashlib
 assert matrix["ledger_sha256"]==hashlib.sha256((ROOT/"data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json").read_bytes()).hexdigest()
 items={x["id"]:x for x in ledger["items"]}
 existing=json.loads((ROOT/"data/requests/r340_pipeline.json").read_bytes())["jobs"]
 known=collections.defaultdict(list)
 for j in existing:known[j["url"]].append(j["id"])
 jobs={}; blocked=[]
 for row in matrix["items"]:
  ids=[c["id"] for c in row["conditions"] if c["evidence_state"]=="NO_HISTORICAL_REFERENCE"]
  if not ids:continue
  item=items[row["id"]]
  urls=[]
  for url in item.get("source_urls",[]):
   if not isinstance(url,str):continue
   u=urllib.parse.urlsplit(url)
   if u.scheme!="https" or not u.hostname or u.username or u.password:continue
   urls.append(urllib.parse.urlunsplit(u._replace(fragment="")))
  for url in sorted(set(urls)):
   j=jobs.setdefault(url,{"url":url,"existing_job_ids":known.get(url,[]),"targets":[],"decision":"REUSE_CONFIGURED_JOB" if known.get(url) else "HOLD_SOURCE_SCOPE_CONFIRMATION"})
   j["targets"].append({"item":row["id"],"conditions":ids,"period":item.get("period"),"granularity":item.get("granularity"),"remaining":item.get("remaining")})
  if not urls:blocked.append({"item":row["id"],"conditions":ids,"reason":"NO_HTTPS_SOURCE"})
 out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"jobs":list(jobs.values()),"blocked":blocked,"counts":dict(collections.Counter(j["decision"] for j in jobs.values())),"new_original_acquisitions":0,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r368_acquisition_candidates.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
