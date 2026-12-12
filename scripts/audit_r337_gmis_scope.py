import csv,json,re
from collections import Counter,defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
from audit_r327_gmis_direct import ROOT,MANIFEST,reader,header,col,METRICS,digest
m=json.loads(MANIFEST.read_text())
out=[]
for x in m["results"]:
 p=ROOT/x["local_path"]
 assert digest(p)==x["sha256"]
 rows,enc=reader(p); hi,h=header(rows)
 notes="\n".join(" ".join(c for c in row if c.strip()) for row in rows[:hi])
 idx={k:col(h,v) for k,v in METRICS}
 status=col(h,"報告状況"); date=col(h,"実績日"); pref=col(h,"都道府県")
 counts=Counter(); regions=defaultdict(Counter); values=defaultdict(Counter)
 for row in rows[hi+1:]:
  if not row or not re.fullmatch(r"\d+",row[0].strip()):continue
  row+=[""]*max(0,len(h)-len(row))
  s=row[status].strip(); counts[s]+=1; regions[row[pref]][s]+=1
  for k,i in idx.items():
   v=row[i].strip()
   cls="blank" if not v else "numeric" if re.fullmatch(r"[0-9]+",v) else "other"
   values[k][s+"_"+cls]+=1
 assert sum(counts.values())==x["data_record_count"]
 assert dict(counts)==x["report_status_counts"]
 out.append(dict(date=x["snapshot_date"],url=x["source_url"],sha256=x["sha256"],labels={k:h[i] for k,i in idx.items()},notes=notes,counts=dict(counts),regions={k:dict(v) for k,v in regions.items()},value_classes={k:dict(v) for k,v in values.items()}))
assert len(out)==43
result=dict(recorded_at_jst=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),snapshots=len(out),facility_rows=sum(sum(x["counts"].values()) for x in out),results=out,research_qa="HOLD",scope="Source definitions and reporting coverage inventory; no national population equivalence or adoption claimed")
(ROOT/"data/audits/R337_GMIS_DEFINITION_COVERAGE.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(result["snapshots"],result["facility_rows"])
