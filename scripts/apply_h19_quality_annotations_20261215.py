"""Apply pinned H19 annotations; run from repository root. No automatic commit."""
# Trigger GitHub Actions runner; updates only prevalidated quality annotation cells.
import csv, json, hashlib, pathlib, datetime, re
from collections import defaultdict
base=pathlib.Path("data/analysis_items")
def load(name): return json.loads((base/name).read_text(encoding="utf-8"))
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
overlay=load("H19_quality_annotation_batch02_overlay_20261215.json")
cross=load("H01_12_WHO_72_coordinate_crosswalk_20261215.json")
entries=defaultdict(list)
for e in overlay["entries"]:
    if e["id"] in ("H06-1","H06-2"): entries[e["id"]].append(e)
for r in cross["results"]:
    if r["match"] and len(r["bands"])==1:
        entries["H01-12"].append(dict(line=r["lines"][0],csv_blob=cross["csv_blob"],period="2019-01-01/2019-12-31",attribute="TOTAL;"+r["sex"]+";COVID-19",value=str(r["sum"]),old="HOLD（最新正式QA未照合）",new="HOLD（限定原典QA対応済；正式未採用；分析未許可）",metric=r["metric"]+" COUNT_NUMERIC"))
assert {k:len(v) for k,v in entries.items()}=={"H06-1":24,"H06-2":23,"H01-12":9}
planned={}
for item, es in entries.items():
    p=base/(item+".csv")
    raw=p.read_bytes()
    lines=raw.decode("utf-8").splitlines(keepends=True)
    header=next(csv.reader([lines[0]]))
    assert header[13]=="品質判定"
    assert blob(raw)==es[0]["csv_blob"], (item,"unexpected source blob")
    for e in es:
        i=e["line"]-1
        row=next(csv.reader([lines[i]]))
        assert row[0]==item and row[3]==e["period"] and row[7]==e["attribute"]
        from decimal import Decimal
        assert Decimal(row[8])==Decimal(e["value"])
        assert row[13]==e["old"]
        if "metric" in e: assert row[1]==e["metric"]
        assert lines[i].count(e["old"])==1
        changed=lines[i].replace(e["old"],e["new"],1)
        expected=row.copy(); expected[13]=e["new"]
        assert next(csv.reader([changed]))==expected
        lines[i]=changed
    new="".join(lines).encode("utf-8")
    assert len(new.splitlines())==len(raw.splitlines())
    planned[p]=(raw,new,len(es))
# All files validated before any write.
for p,(raw,new,n) in planned.items(): assert p.read_bytes()==raw
for p,(raw,new,n) in planned.items(): p.write_bytes(new)
for p,(raw,new,n) in planned.items(): assert p.read_bytes()==new
report={"recorded_at_jst":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(),"analysis":"NOT_AUTHORIZED","files":[{"path":str(p),"before":blob(raw),"after":blob(new),"changed_rows":n} for p,(raw,new,n) in planned.items()]}
(base/"H19_annotation_execution_20261215.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))
