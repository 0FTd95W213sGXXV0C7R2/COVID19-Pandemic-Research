"""Read-only input audit; no inference authorization."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import pandas as pd
import json
ROOT=Path(__file__).resolve().parents[1]
def audit():
    m=pd.read_csv(ROOT/"data/analysis_items/ANALYSIS_MASTER_MANIFEST_850_20261216.csv",dtype=str,keep_default_na=False)
    if len(m)!=850 or m.candidate_id.duplicated().any():
        raise ValueError("Invalid manifest identity")
    cache={}
    rows=[]
    for a in m.to_dict("records"):
        p=a["input_path"]
        status="NO_INPUT_ROUTE"
        if p:
            f=(ROOT/p).resolve()
            if not f.is_relative_to(ROOT):
                status="UNSAFE_PATH"
            elif not f.is_file():
                status="MISSING_FILE"
            else:
                if f not in cache:
                    try:
                        cache[f]=set(pd.read_csv(f,nrows=0).columns)
                    except Exception:
                        cache[f]=set()
                required={a["x_field"],a["y_field"]}-{""}
                status="HEADER_MATCH_ONLY" if len(required)==2 and required<=cache[f] else "HEADER_UNVERIFIED"
        rows.append({"candidate_id":a["candidate_id"],"route":a["final_route"],"input_path":p,"input_status":status,"formal_adoption":a["formal_adoption"],"execution_permission":"NOT_GRANTED_BY_AUDIT"})
    d=pd.DataFrame(rows)
    out=ROOT/"data/analysis_results/methodology_v12_input_audit"
    out.mkdir(parents=True,exist_ok=True)
    d.to_csv(out/"audit.csv",index=False)
    summary={"recorded_at_jst":datetime.now(timezone(timedelta(hours=9))).isoformat(),"count":len(d),"status_counts":d.input_status.value_counts().to_dict(),"route_counts":d.route.value_counts().to_dict(),"scope":"Header audit only"}
    (out/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":
    audit()
