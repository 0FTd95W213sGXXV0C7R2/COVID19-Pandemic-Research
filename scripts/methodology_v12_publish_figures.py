"""Publish only explicitly approved, policy-screened figures; fail closed."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import hashlib,json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm
from matplotlib.ticker import MaxNLocator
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
    # Exploratory previews: labels are grounded in the research manifest.
    preview=OUTPUT/"render_test"
    preview.mkdir(parents=True,exist_ok=True)
    metadata=pd.read_csv(ROOT/"data/analysis_items/ANALYSIS_MASTER_MANIFEST_850_20261216.csv",dtype={"candidate_id":str}).set_index("candidate_id")
    names={"P01-2":"感染症対策の厳格度指数","E00-1":"新規陽性者報告数","E00-7":"重症者数","E00-8":"死亡報告数・増分","C04-9":"飲食店売上高","A02-2":"新入院患者数","H02-11":"自殺死亡数","H01-1":"全死因死亡者数"}
    for row in f[f.classification.isin(["STRONG","BOUNDED_NEAR_ZERO"])].itertuples():
        points=obs[obs.candidate_id==row.candidate_id].sort_values("period")
        x,y=points.x_value.to_numpy(float),points.y_value.to_numpy(float)
        meta=metadata.loc[row.candidate_id]
        xl=names.get(row.x_id,meta.x_title)
        yl=names.get(row.y_id,meta.y_title)
        with plt.rc_context({"font.family":["Times New Roman","Noto Serif CJK JP","Liberation Serif"],"font.size":12,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42}):
            fig,ax=plt.subplots(figsize=(7.5,5.5))
            fig.subplots_adjust(left=.16,right=.95,top=.85,bottom=.29)
            model=sm.OLS(y,sm.add_constant(x)).fit(cov_type="HAC",cov_kwds={"maxlags":3})
            grid=np.linspace(x.min(),x.max(),150)
            pred=model.get_prediction(sm.add_constant(grid)).summary_frame()
            ax.scatter(x,y,s=32,alpha=.65,color="#245575",edgecolors="white",linewidth=.4)
            ax.plot(grid,pred["mean"],color="#17354d",label="回帰直線")
            ax.fill_between(grid,pred["mean_ci_lower"].to_numpy(),pred["mean_ci_upper"].to_numpy(),alpha=.15,color="#245575",label="95%信頼帯")
            ax.set(xlabel=xl,ylabel=yl)
            ax.grid(axis="y",alpha=.15)
            ax.legend(frameon=False,fontsize=10)
            fig.suptitle(f"{xl}と{yl}の関連",fontsize=16,y=.96)
            fig.text(.5,.89,"全国・月次／探索分析（論文採用未承認）",ha="center",fontsize=10)
            fig.text(.16,.18,f"標準化回帰係数：{row.beta:.3f}　95%信頼区間：[{row.lo95:.3f}, {row.hi95:.3f}]",fontsize=10)
            fig.text(.16,.13,f"90%信頼区間：[{row.lo90:.3f}, {row.hi90:.3f}]　補正後q値：{row.q_exploratory:.3g}",fontsize=10)
            fig.text(.16,.08,f"観測期間：{points.period.min()} ～ {points.period.max()}　観測月数：{len(points)}",fontsize=10)
            fig.text(.16,.035,f"研究台帳：{row.x_id} / {row.y_id}　候補{row.candidate_id}　HAC（ラグ3）",fontsize=9)
            for ext in ("png","pdf","svg"):
                fig.savefig(preview/f"candidate_{row.candidate_id}.{ext}",dpi=400)
            plt.close(fig)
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
        # Require reviewed labels, units and source rather than guessing metadata.
        labels=[a.get(k) for k in ("x_label","y_label","source_label")]
        if not all(isinstance(v,str) and v.strip() for v in labels):
            raise ValueError("Reviewed labels and source required")
        x,y=points.x_value.to_numpy(float),points.y_value.to_numpy(float)
        with plt.rc_context({"font.family":["Times New Roman","Noto Serif CJK JP","Liberation Serif"],"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"}):
            fig,(ax,ef)=plt.subplots(1,2,figsize=(10,4.8),gridspec_kw={"width_ratios":[1.6,1]},layout="constrained")
            xy=pd.DataFrame({"x":x,"y":y}).value_counts().reset_index(name="count")
            ax.scatter(xy.x,xy.y,s=24+18*np.sqrt(xy["count"]),color="#245575",alpha=.72,edgecolors="white",linewidth=.5)
            model=sm.OLS(y,sm.add_constant(x)).fit(cov_type="HAC",cov_kwds={"maxlags":3})
            grid=np.linspace(x.min(),x.max(),150)
            pred=model.get_prediction(sm.add_constant(grid)).summary_frame(alpha=.05)
            ax.plot(grid,pred["mean"],color="#17354d",lw=1.6)
            ax.fill_between(grid,pred["mean_ci_lower"].to_numpy(),pred["mean_ci_upper"].to_numpy(),color="#245575",alpha=.15)
            ax.set(xlabel=labels[0],ylabel=labels[1],title="A　観測値と回帰直線")
            ax.xaxis.set_major_locator(MaxNLocator(6))
            ax.grid(axis="y",alpha=.15)
            ef.axvspan(-.30,.30,color="#dce5e9",alpha=.8)
            ef.axvline(0,color="#66747d",lw=.8)
            ef.hlines(0,row.lo95,row.hi95,color="#245575",lw=1.2)
            ef.hlines(0,row.lo90,row.hi90,color="#245575",lw=3)
            ef.scatter([row.beta],[0],color="#17354d",s=40,zorder=3)
            ef.set(yticks=[],ylim=(-.7,.7),xlabel="標準化回帰係数",title="B　HAC信頼区間")
            ef.text(.02,.06,f"90% / 95% CI | BH q = {row.q_exploratory:.3g}",transform=ef.transAxes,fontsize=9)
            fig.suptitle(f"{labels[0]} × {labels[1]}",fontsize=14,fontweight="bold")
            fig.supxlabel(f"n = {len(points)} | {points.period.min()} – {points.period.max()} | {labels[2]}",fontsize=9)
            for ext in ("png","pdf","svg"):
                fig.savefig(dest/f"candidate_{cid}.{ext}",dpi=400,facecolor="white")
            plt.close(fig)
        records.append(cid)
    # Remove stale generated figures only, not legacy figures.
    for p in dest.glob("candidate_*"):
        if p.stem.removeprefix("candidate_") not in records and p.suffix in (".png",".pdf",".svg"):
            p.unlink()
    now=datetime.now(timezone(timedelta(hours=9))).isoformat()
    lines=["# 正式採用グラフ","",f"更新日時（JST）：{now}","",f"正式掲載図：{len(records)}件","", "[選定方針](../../management/FIGURE_SELECTION_POLICY_20261215.md)",""]
    if not records:
        lines.append("正式採用条件を満たす図は未登録です。探索結果は掲載しません。")
    for cid in records:
        lines.extend([f"## 候補 {cid}",f"![候補 {cid}](candidate_{cid}.png)",f"[PDF](candidate_{cid}.pdf) · [SVG](candidate_{cid}.svg)",""])
    (dest/"README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (dest/"manifest.json").write_text(json.dumps({"recorded_at_jst":now,"formal_figures":records,"screen_sha256":digest(screen)},indent=2),encoding="utf-8")
    print(json.dumps({"formal_figures":len(records),"recorded_at_jst":now}))

if __name__=="__main__":
    main()
