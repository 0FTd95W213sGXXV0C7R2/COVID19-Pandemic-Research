import json,collections
from datetime import datetime
from zoneinfo import ZoneInfo
from source_first_evidence_r360 import ROOT
def load(n):return json.loads((ROOT/"data/audits/source_first"/n).read_bytes())
def main():
 m=load("r361_evidence_manifest.json"); h=load("r364_historical_hashes.json"); v=load("r365_hash_completion.json")
 assert h["snapshot"]==v["snapshot"]
 verified={(r["path"],r["expected_sha256"]):r["status"] for r in v["results"]}
 index=collections.defaultdict(list)
 for r in h["references"]:
  index[(r["item"],r["condition"])].append({**r,"status":verified.get((r["path"],r["expected_sha256"]),"HOLD_UNVERIFIED")})
 rows=[]; used=set()
 for item in m["items"]:
  conditions=[]
  for c in item["conditions"]:
   key=(item["id"],c["id"]); used.add(key); refs=index.get(key,[])
   state="NO_HISTORICAL_REFERENCE" if not refs else "HASH_VERIFIED_SCOPE_HOLD" if all(r["status"]=="VERIFIED_BYTES" for r in refs) else "HASH_HOLD"
   conditions.append({"id":c["id"],"criterion":c["criterion"],"existing_status":c["existing_status"],"evidence_state":state,"references":refs,"new_qa_pass":False})
  rows.append({"id":item["id"],"existing_qa":item["existing_qa"],"conditions":conditions})
 assert len(rows)==109 and sum(len(x["conditions"]) for x in rows)==763
 orphan=[r for k,rs in index.items() if k not in used for r in rs]
 counts=collections.Counter(c["evidence_state"] for x in rows for c in x["conditions"])
 assert sum(counts.values())==763
 assert sum(len(c["references"]) for x in rows for c in x["conditions"])+len(orphan)==len(h["references"])
 out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"snapshot":h["snapshot"],"ledger_sha256":m["ledger_sha256"],"condition_counts":dict(counts),"items":rows,"orphan_references":orphan,"full_condition_passes":0,"formal_adoption_mutated":False,"analysis":"NOT_RUN"}
 (ROOT/"data/audits/source_first/r366_condition_matrix.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
if __name__=="__main__":main()
