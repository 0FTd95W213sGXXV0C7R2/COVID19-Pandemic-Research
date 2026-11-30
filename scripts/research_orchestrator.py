"""Initial offline audit runner; success does not imply dataset acceptance."""
import argparse, concurrent.futures, datetime, hashlib, json, pathlib, subprocess, sys, tempfile, os
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.chdir(ROOT)
STATE=ROOT/"data/metadata/research_execution_state.json"
def now(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def digest(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1048576),b""): h.update(b)
    return h.hexdigest()
def hashes(paths): return {p:digest(p) for p in sorted(set(paths))}
def save(data):
    STATE.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=STATE.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2); name=f.name
    os.replace(name,STATE)
def manifest_paths(obj):
    if isinstance(obj,dict):
        for k,v in obj.items():
            if k=="local_path" and isinstance(v,str): yield v
            else: yield from manifest_paths(v)
    elif isinstance(obj,list):
        for v in obj: yield from manifest_paths(v)
def run(t,old,force):
    d={"id":t["id"],"started_jst":now(),"acceptance":"not_evaluated"}
    try:
        paths=[t["script"],*t["inputs"]]
        if t.get("manifest"):
            extra=list(manifest_paths(json.loads(pathlib.Path(t["inputs"][0]).read_text())))
            if not extra: raise ValueError("No manifest source paths")
            paths+=extra
        d["inputs"]=hashes(paths)
        if not force and old.get("status") in ("executed","cached") and old.get("inputs")==d["inputs"] and old.get("outputs")==hashes(t["outputs"]):
            d.update(status="cached",outputs=old["outputs"]);return d
        log=ROOT/"artifacts/research_execution"/(t["id"]+".log")
        log.parent.mkdir(parents=True,exist_ok=True)
        with log.open("w",encoding="utf-8") as f:
            p=subprocess.run([sys.executable,t["script"]],stdout=f,stderr=subprocess.STDOUT,timeout=1800)
        d.update(returncode=p.returncode,log=str(log.relative_to(ROOT)))
        if p.returncode: raise RuntimeError("Nonzero exit; inspect log")
        d.update(status="executed",outputs=hashes(t["outputs"]))
    except Exception as e: d.update(status="failed",error=repr(e))
    finally: d["finished_jst"]=now()
    return d
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--force",action="store_true")
    parser.add_argument("--workers",type=int,default=3)
    args=parser.parse_args()
    tasks=json.loads((ROOT/"config/research_tasks.json").read_text())["tasks"]
    old=json.loads(STATE.read_text()).get("tasks",{}) if STATE.exists() else {}
    state={"recorded_jst":now(),"tasks":dict(old),"scope":"initial_four_audits","status":"running"}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(args.workers,4))) as ex:
        futures={ex.submit(run,t,old.get(t["id"],{}),args.force):t["id"] for t in tasks}
        for f in concurrent.futures.as_completed(futures):
            d=f.result();state["tasks"][d["id"]]=d;state["recorded_jst"]=now();save(state);print(d["id"],d["status"],flush=True)
    state["status"]="failed_tasks_present" if any(state["tasks"][t["id"]]["status"]=="failed" for t in tasks) else "execution_complete"
    save(state)
    return int(state["status"]=="failed_tasks_present")
if __name__=="__main__": sys.exit(main())
