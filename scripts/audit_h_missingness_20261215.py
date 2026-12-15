import csv,json,pathlib,collections,datetime
D=pathlib.Path("data/analysis_items")
out={}
for p in sorted(D.glob("H*.csv")):
 with p.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
 for field in ["実測値","地域コード"]:
  missing=[r for r in rows if not r[field].strip()]
  if not missing:continue
  groups=collections.Counter((r["指標名"],r["時間粒度"],r["地域粒度"],r["研究上の注意点"]) for r in missing)
  out.setdefault(p.stem,{})[field]={"count":len(missing),"groups":[{"indicator":k[0],"grain":k[1],"geography":k[2],"caution":k[3],"count":v} for k,v in groups.items()],"examples":[{k:r[k] for k in ["観測期間","属性","出典","原本内位置","研究上の注意点"]} for r in missing[:5]]}
(D/"H_missingness_audit_20261215.json").write_text(json.dumps({"recorded_at_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"scope":"classify existing missingness without imputation or formal adoption","items":out},ensure_ascii=False,indent=2))
