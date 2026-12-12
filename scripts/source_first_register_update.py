import csv,io,json,hashlib,copy,os,subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
def digest(row):return hashlib.sha256(json.dumps(row,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def apply(rows,proposals):
 result=copy.deepcopy(rows)
 by_id={r["変数ID"]:r for r in result}
 by_id_original={r["変数ID"]:r for r in rows}
 groups={}
 for p in proposals:groups.setdefault(p["item_id"],[]).append(p)
 for key,ps in groups.items():
  row=by_id[key]
  if any(digest(row)!=p["expected_row_sha256"] for p in ps):raise ValueError("concurrent row modification: "+key)
  for p in ps:
   assert p["decision"]=="HOLD" and p["existing_status"]=="HOLD"
   assert p["append_evidence"].startswith("data/provisional/source_first/")
   link="https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/"+p["append_evidence"]
   links=row["GitHub証拠リンク"].split("；")
   if link not in links:row["GitHub証拠リンク"]="；".join([*links,link])
  if row["GitHub証拠リンク"]!=by_id_original[key]["GitHub証拠リンク"]:row["台帳更新日時（JST）"]=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
 return result
def main():
 path=ROOT/"data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
 raw=path.read_bytes()
 reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""));rows=list(reader)
 gate=json.loads((ROOT/"data/audits/source_first/research_gate.json").read_text())
 assert hashlib.sha256(raw).hexdigest()==gate["register_sha256"]
 ps=gate["proposals"];assert ps
 updated=apply(rows,ps)
 updated_by_id={row["変数ID"]:row for row in updated}
 repeated=[{**p,"expected_row_sha256":digest(updated_by_id[p["item_id"]])} for p in ps]
 assert apply(updated,repeated)==updated,"evidence links must be idempotent"
 changed=[a["変数ID"] for a,b in zip(rows,updated) if a!=b]
 assert set(changed)<={p["item_id"] for p in ps}
 for a,b in zip(rows,updated):
  assert all(a[k]==b[k] for k in a if k not in ("GitHub証拠リンク","台帳更新日時（JST）"))
 conflict=copy.deepcopy(rows)
 next(x for x in conflict if x["変数ID"]==ps[0]["item_id"])["備考"]+=" concurrent test"
 try:apply(conflict,ps)
 except ValueError:blocked=True
 else:blocked=False
 assert blocked
 out=ROOT/"data/audits/source_first/register_update_preview.csv"
 with out.open("w",encoding="utf-8",newline="") as f:
  writer=csv.DictWriter(f,fieldnames=reader.fieldnames,quoting=csv.QUOTE_ALL);writer.writeheader();writer.writerows(updated)
 assert path.read_bytes()==raw
 commit_mode=os.environ.get("SOURCE_FIRST_APPLY")=="1"
 if commit_mode:
  rel=str(path.relative_to(ROOT))
  remote=subprocess.check_output(["git","show","origin/"+os.environ["GITHUB_REF_NAME"]+":"+rel],cwd=ROOT)
  assert remote==raw,"remote register changed"
  if changed:
   temp=path.with_suffix(".tmp");temp.write_bytes(out.read_bytes());os.replace(temp,path)
   assert path.read_bytes()==out.read_bytes()
 (out.parent/"register_update_test.json").write_text(json.dumps({"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"repeat_idempotent":True,"changed_ids":changed,"proposals":len(ps),"conflict_rejected":blocked,"main_register_mutated":bool(commit_mode and changed),"analysis":"NOT_RUN"},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
