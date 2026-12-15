"""Publish only explicitly approved, policy-screened figures; fail closed."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import hashlib,json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from methodology_v12_confirmed_batch import ROOT,SOURCE,OUTPUT

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    screen=OUTPUT/"figure_screen.csv"
    f=pd.read_csv(screen,dtype={"candidate_id":str})
    obs=pd.read_csv(SOURCE/"observations.csv",dtype={"candidate_id":str})
    dest=ROOT/"figures"/"approved_generated"
    dest.mkdir(parents=True,exist_ok=True)
    # Approval must be explicitly recorded by research QA, never inferred from q.
    approval=ROOT/"management"/"FIGURE_FORMAL_APPROVALS.json"
    approved=json.loads(approval.read_text()) if approval.exists() else []
    if not isinstance(approved,list):
        raise ValueError("Approval register must be a list")
    records=[]
    for a in approved:
        cid=str(a["candidate_id"])
        d=f[f.candidate_id==cid]
        if len(d)!=1 or a.get("screen_sha256")!=digest(screen) or a.get("observations_sha256")!=digest(SOURCE/"observations.csv"):
            raise ValueError("Approval snapshot mismatch: "+cid)
        row=d.iloc[0]
        if row.formal_adoption!="PASS" or a.get("source_qa")!="PASS" or a.get("analysis_permission")!="APPROVED" or a.get("hypothesis_review")!="PASS" or a.get("sensitivity_review")!="PASS" or a.get("family_review")!="PASS":
            raise ValueError("Formal adoption gates not satisfied: "+cid)
        if row.classification not in ("STRONG","BOUNDED_NEAR_ZERO"):
            raise ValueError("Unsupported automatic figure class: "+cid)
        if not cid.isdigit():
            raise ValueError("Invalid candidate ID")
        points=obs[obs.candidate_id==cid]
        fig,ax=plt.subplots(figsize=(6,4),layout="constrained")
        ax.scatter(points.x_value,points.y_value,s=18,alpha=.75)
        ax.set(xlabel=row.x_id,ylabel=row.y_id,title=f"Candidate {cid} | {row.classification}")
        for ext in ("png","pdf"):
            fig.savefig(dest/f"candidate_{cid}.{ext}",dpi=400)
        plt.close(fig)
        records.append(cid)
    # Remove stale generated figures only, not legacy figures.
    for p in dest.glob("candidate_*"):
        if p.stem.removeprefix("candidate_") not in records and p.suffix in (".png",".pdf"):
            p.unlink()
    now=datetime.now(timezone(timedelta(hours=9))).isoformat()
    lines=["# 正式採用グラフ","",f"更新日時（JST）：{now}","",f"正式掲載図：{len(records)}件","", "[選定方針](../../management/FIGURE_SELECTION_POLICY_20261215.md)",""]
    if not records:
        lines.append("正式採用条件を満たす図は未登録です。探索結果は掲載しません。")
    for cid in records:
        lines.extend([f"## 候補 {cid}",f"![候補 {cid}](candidate_{cid}.png)",f"[PDF](candidate_{cid}.pdf)",""])
    (dest/"README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (dest/"manifest.json").write_text(json.dumps({"recorded_at_jst":now,"formal_figures":records,"screen_sha256":digest(screen)},indent=2),encoding="utf-8")
    print(json.dumps({"formal_figures":len(records),"recorded_at_jst":now}))

if __name__=="__main__":
    main()
