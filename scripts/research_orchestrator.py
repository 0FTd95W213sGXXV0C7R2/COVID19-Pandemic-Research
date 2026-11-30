"""Initial offline audit runner; success does not imply dataset acceptance."""
import time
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
def existing_hashes(paths):
    try: return hashes(paths)
    except FileNotFoundError: return None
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
        if not force and old.get("status") in ("executed","cached") and old.get("inputs")==d["inputs"] and old.get("outputs") is not None and old.get("outputs")==existing_hashes(t["outputs"]):
            d.update(status="cached",outputs=old["outputs"]);return d
        log=ROOT/"artifacts/research_execution"/(t["id"]+".log")
        log.parent.mkdir(parents=True,exist_ok=True)
        for attempt in range(1,4):
            d["attempts"]=attempt
            try:
                with log.open("a",encoding="utf-8") as f:
                    p=subprocess.run([sys.executable,t["script"]],stdout=f,stderr=subprocess.STDOUT,timeout=1800)
                break
            except (subprocess.TimeoutExpired, BlockingIOError):
                if attempt==3: raise
                time.sleep(attempt*2)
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
    pending={t["id"]:t for t in tasks}
    if len(pending)!=len(tasks): raise ValueError("Duplicate task ID")
    known=set(pending)
    if any(set(t.get("depends_on",[]))-known for t in tasks): raise ValueError("Unknown dependency")
    done={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(args.workers,4))) as ex:
        while pending:
            ready=[t for t in pending.values() if set(t.get("depends_on",[]))<=done.keys()]
            if not ready: raise ValueError("Dependency cycle")
            futures={}
            for t in ready:
                k=t["id"];del pending[k]
                if any(done[x]["status"] not in ("executed","cached") for x in t.get("depends_on",[])):
                    done[k]={"id":k,"status":"blocked","finished_jst":now()}
                else: futures[ex.submit(run,t,old.get(k,{}),args.force)]=k
            for f in concurrent.futures.as_completed(futures):
                d=f.result();done[d["id"]]=d;state["tasks"].update(done);state["recorded_jst"]=now();save(state);print(d["id"],d["status"],flush=True)
            state["tasks"].update(done);save(state)
    state["status"]="execution_complete" if all(d["status"] in ("executed","cached") for d in done.values()) else "failed_tasks_present"
    save(state)
    return int(state["status"]=="failed_tasks_present")
if __name__=="__main__": sys.exit(main())
