"""M01/M02 descriptive analysis of newly confirmed inputs; no inferential promotion."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import pandas as pd
import numpy as np
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"data/analysis_confirmed"
OUT=ROOT/"data/analysis_results/methodology_v12_additional"
SPECS={
"bankruptcy_descriptive.csv":(["candidate_id","industry"],"period",["x_value","y_value"]),
"respiratory_annual_descriptive.csv":(["candidate_id","y_unit"],"year",["x_value","y_value"]),
"outpatient_annual_descriptive.csv":(["candidate_id"],"year",["x_value","y_value"]),
"mobility_emergency_interval_descriptive.csv":(["candidate_id","estat_area_code"],"date",["stayhome"]),
"c_group_prefecture_year.csv":(["candidate_id","region_code"],"year",["x_value","y_value"]),
"c_group_adopted_source_descriptive_candidates.csv":(["candidate_id","y_series","y_unit"],"year",["x_value","y_value"]),
"c_group_bounded_source_candidates.csv":(["candidate_id","y_series","y_unit"],"period",["x_value","y_value"]),
"d_group_child_checkup_prefecture_fy.csv":(["candidate_id","region_code","age_group"],"fiscal_year",["policy_lower_share","policy_upper_share","derived_rate_percent","known_target","known_attending","excluded_municipalities"]),
"d_group_gmis_priority_snapshot_20261216.csv":(["policy_id","prefecture_code"],"date",["policy_lower","policy_upper","report_rate","reported_ready_beds","reported_inpatients","missing_listed_beds","missing_listed_patients"])
}
def run():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=[]; audit=[]
    for name,(keys,time,metrics) in SPECS.items():
        p=SRC/name
        d=pd.read_csv(p,dtype=str,keep_default_na=False)
        if not set(keys+[time]+metrics).issubset(d.columns):
            raise ValueError("Schema changed: "+name)
        duplicates=int(d.duplicated(keys+[time],keep=False).sum())
        audit.append(dict(file=name,rows=len(d),duplicate_key_rows=duplicates,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),candidate_ids=sorted(d.candidate_id.unique()) if "candidate_id" in d else [],status="DESCRIPTIVE_HOLD" if not duplicates else "DUPLICATE_KEYS_HOLD"))
        if duplicates: continue
        for key,g in d.groupby(keys,dropna=False):
            key=key if isinstance(key,tuple) else (key,)
            g=g.sort_values(time)
            for m in metrics:
                v=pd.to_numeric(g[m],errors="coerce").replace([np.inf,-np.inf],np.nan)
                a=v.dropna()
                rows.append(dict(file=name,group=json.dumps(dict(zip(keys,key)),ensure_ascii=False),metric=m,n=len(a),missing=len(v)-len(a),period_start=g[time].iloc[0],period_end=g[time].iloc[-1],mean=a.mean(),median=a.median(),sd=a.std(),minimum=a.min(),maximum=a.max(),first=v.iloc[0],last=v.iloc[-1],endpoint_difference=v.iloc[-1]-v.iloc[0] if len(v)>1 else np.nan,adoption="HOLD"))
    pd.DataFrame(rows).to_csv(OUT/"descriptive_results.csv",index=False)
    summary=dict(recorded_at_jst=datetime.now(timezone(timedelta(hours=9))).isoformat(),files=audit,summary_rows=len(rows),formal_adoption="NONE",note="M01 descriptive statistics and endpoint differences only; no causal or significance claims, no imputation.")
    (OUT/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":run()
