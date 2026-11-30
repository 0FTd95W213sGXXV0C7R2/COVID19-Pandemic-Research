import csv,json,pathlib,hashlib,datetime,collections
root=pathlib.Path("data/metadata/mhlw")
m=json.loads((root/"gmis_all_snapshots_manifest.json").read_text())
reports=[]
out=root/"gmis_bed_candidate_cells.csv"
with out.open("w",encoding="utf-8",newline="") as f:
 w=csv.writer(f);w.writerow(["snapshot","prefecture","facility_code","report_status","observation_date","indicator","raw_value","source_path","source_row","status"])
 for t in m["results"]:
  p=pathlib.Path(t["local_path"]);b=p.read_bytes()
  assert hashlib.sha256(b).hexdigest()==t["sha256"]
  with p.open(encoding=t["encoding"],newline="") as src: rows=list(csv.reader(src))
  h=rows[t["header_line_1based"]-1]
  pos={x.strip():i for i,x in enumerate(h)}
  def get(row,k):return row[pos[k]] if k in pos and pos[k]<len(row) else ""
  names={"secured":"確保病床数","immediate":t.get("immediate_bed_column"),"inpatient":t.get("inpatient_column")}
  missing=[k for k,v in names.items() if v not in pos]
  counts=collections.Counter();seen=set();dup=0
  for i,row in enumerate(rows[t["header_line_1based"]:],t["header_line_1based"]+1):
   code=get(row,"医療機関コード");pref=get(row,"都道府県")
   if not code or not pref:continue
   date=get(row,"実績日");key=(code,date)
   if key in seen:dup+=1
   seen.add(key)
   for k,name in names.items():
    if k in missing:continue
    v=get(row,name);counts[k]+=1
    w.writerow([t["snapshot_date"],pref,code,get(row,"報告状況"),date,k,v,str(p),i,"candidate_not_adopted"])
  reports.append({"date":t["snapshot_date"],"source":t["source_url"],"sha256":t["sha256"],"counts":dict(counts),"missing_columns":missing,"duplicate_facility_date":dup})
assert len(reports)==43
(root/"gmis_reuse_batch_audit.json").write_text(json.dumps({"recorded_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"reports":reports,"status":"candidate_not_adopted"},ensure_ascii=False,indent=2))
print("snapshots",len(reports),"cells",sum(sum(x["counts"].values()) for x in reports))
