import csv,json,hashlib,subprocess,os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
def sha(b):return hashlib.sha256(b).hexdigest()
def remote(path):
 return subprocess.check_output(["git","show","origin/"+os.environ["GITHUB_REF_NAME"]+":"+path])
register="data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
ledger="data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
rb=Path(register).read_bytes(); lb=Path(ledger).read_bytes()
rows=list(csv.DictReader(rb.decode("utf-8-sig").splitlines()))
items=json.loads(lb)["items"]
assert len(items)==109 and len({x["id"] for x in items})==109
assert len(rows)==109 and len({x["変数ID"] for x in rows})==109
assert {x["変数ID"] for x in rows}=={x["id"] for x in items}
batch=json.loads(Path("data/audits/source_first/batch.json").read_text())
results=[]
for x in batch["results"]:
 checks={}
 for field in ("raw_path","output"):
  p=x.get(field)
  checks[field]=bool(p and Path(p).is_file() and Path(p).read_bytes()==remote(p))
 if checks["raw_path"]:checks["raw_sha"]=sha(Path(x["raw_path"]).read_bytes())==x["source_sha256"]
 if checks["output"]:checks["output_sha"]=sha(Path(x["output"]).read_bytes())==x["output_sha256"]
 conditions={str(i):"HOLD" for i in range(1,8)}
 conditions["4"]="PASS_BOUNDED" if x.get("source_url","") and x["source_url"].startswith("https://") else "HOLD"
 conditions["5"]="PASS_BOUNDED" if x.get("acquired_at_jst") else "HOLD"
 conditions["6"]="PASS_BOUNDED" if checks["output"] else "HOLD"
 conditions["7"]="PASS_BOUNDED" if all(checks.values()) else "HOLD"
 results.append({"job":x["id"],"item_id":None,"conditions":conditions,"checks":checks,"decision":"HOLD","reason":"No verified research-item mapping, scope or granularity; technical evidence only"})
out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"register_sha256":sha(rb),"ledger_sha256":sha(lb),"items":len(items),"existing_counts":json.loads(lb)["item_qa_counts"],"results":results,"main_register_mutated":False,"analysis":"NOT_RUN"}
Path("data/audits/source_first/research_gate.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
assert all(x["decision"]=="HOLD" for x in results)
