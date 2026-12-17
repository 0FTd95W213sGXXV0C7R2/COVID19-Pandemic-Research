"""Stage, but do not publish, the two RH10 G-MIS coverage repairs."""
import csv,gzip,hashlib,io,json,sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HASH={
"A04-1.csv.gz":"8d938ab4beebafac54e89e34e7f25de658d21586a9b6b14396ab8783100520f5",
"A04-3.csv.gz":"a831d249312216f08793d7fc2c134f5599a8b7495d4638b238ac941ed87815ae",
"gmis_bed_candidate_cells_r330.csv":"c5a9ab3f5fc6ee349dcdf777fddb5e7a8de2e7612b25015dcf26eb0c7e73739c",
"DOT_GMIS_MISSING_FACILITY_CODE_ACCEPTANCE_20261212.json":"0d7b5e92532469a34215f5a60a1e9afaa7e3b67170b8465fa1e894a7011fee63",
}
R="https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/c7b8d7e87cde862167f0ab066e4cb2cc3ce824b6/"
DATE_FILE="2022-01-05_000893241.csv"
DATES=[2309,2310,2311,2312,2313,2314,2315,2316,2317,2318,2319,2320,2321,2322]
DATE_FIELDS=("period_start","period_end","time_grain","calendar_basis")
NEW=("2022-01-05","2022-01-05","snapshot","calendar")

def need(ok,msg):
    if not ok: raise ValueError(msg)
def hash_file(p,compressed=False):
    with (gzip.open(p,"rb") if compressed else p.open("rb")) as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def coord(r):
    return (r["source_url"].split(";")[0].rsplit("/",1)[-1],int(r["source_locator"].split(";")[0]))
def csv_key(r):
    return (Path(r["source_path"]).name,int(r["source_row"]))
def nowrow(src, template, item, jst):
    status=src["report_status"]
    raw=src["raw_value"]
    v=src["value"]
    need(status in ("報告済み","未報告"),"unexpected report status")
    need((status=="未報告" and v=="") or (status=="報告済み" and v.isascii() and v.isdecimal()
          and int(v)==int(raw)),"unusable or changed source value")
    k=csv_key(src)
    scope=f'{k[0]}:{k[1]}'
    category=f'{src["prefecture"]};施設コード=;{status};原本行限定={scope}'
    definition="UNVERIFIED:"+hashlib.sha256((R+src["source_path"]+"|"+category).encode()).hexdigest()
    x=dict(template,period_start=src["snapshot"],period_end=src["snapshot"],time_grain="snapshot",calendar_basis="calendar",
        region_code="",category_code=category,numerator="",denominator="",value=v,unit=src["unit"],missing_reason="" if v else "not_reported",
        definition_version=definition,source_id=src["source_sha256"],
        source_url=R+src["source_path"]+";"+R+"data/metadata/mhlw/gmis_bed_candidate_cells_r330.csv",
        source_locator=f'{k[1]}; R330:{src["indicator"]}',
        quality_status="HOLD（原典照合済み候補・正式採用未確定）",analysis_permission="NOT_AUTHORIZED",
        recorded_jst=jst,notes=json.dumps({"source_raw":src,"official_facility_code":"","identity_scope":"source row only; never longitudinal"},ensure_ascii=False,sort_keys=True))
    x["series_id"]=hashlib.sha256(json.dumps([x[a] for a in ("item_id","indicator","category_code","unit","definition_version","time_grain")],ensure_ascii=False).encode()).hexdigest()
    need(x["item_id"]==item,"template item mismatch")
    return x

def build(base,out,jst,expected_dates):
    need(datetime.fromisoformat(jst).utcoffset().total_seconds()==32400,"use an actual JST timestamp")
    for p,expected in HASH.items(): need(hash_file(base/p)==expected,f"input SHA mismatch: {p}")
    fixture={csv_key(r):r for r in json.loads((base/list(HASH)[3]).read_text())["rows"]}
    need(len(fixture)==50,"bad fixture size")
    cand={m:{} for m in ("inpatient","immediate")}
    with (base/list(HASH)[2]).open(newline="",encoding="utf-8") as f:
        for r in csv.DictReader(f,strict=True):
            if r["indicator"] in cand:
                d=cand[r["indicator"]]; k=csv_key(r)
                need(k not in d,"duplicate candidate coordinate"); d[k]=r
    out.mkdir(exist_ok=False)
    result={}
    for item,metric,zero in (("A04-1","inpatient",40),("A04-3","immediate",21)):
        d=cand.pop(metric)
        need(len(d)==116214 and {k for k,v in d.items() if not v["facility_code"]}==set(fixture),"R330 scope mismatch")
        filename=item+".csv.gz"
        hit=set(); changed=set(); stats=Counter()
        with gzip.open(base/filename,"rt",newline="",encoding="utf-8-sig") as f, (out/filename).open("xb") as raw:
            rd=csv.DictReader(f,strict=True)
            need(len(rd.fieldnames)==len(set(rd.fieldnames))==27,"unexpected RH10 header")
            with gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0) as z, io.TextIOWrapper(z,encoding="utf-8",newline="") as g:
                wr=csv.DictWriter(g,rd.fieldnames);wr.writeheader()
                template=None
                for x in rd:
                    need(None not in x and None not in x.values(),"row width")
                    k=coord(x); need(k in d and k not in hit and k not in fixture,"unexpected current coordinate")
                    r=d[k];hit.add(k)
                    need(x["item_id"]==item and x["analysis_permission"]=="NOT_AUTHORIZED" and x["value"]==r["value"]
                         and x["unit"]==r["unit"] and x["category_code"]==f'{r["prefecture"]};施設コード={r["facility_code"]};{r["report_status"]}',"existing row semantic mismatch")
                    datefields=tuple(x[n] for n in DATE_FIELDS)
                    if datefields!=(r["snapshot"],r["snapshot"],"snapshot","calendar"):
                        need(item=="A04-1" and k in expected_dates and x["category_code"].startswith("沖縄県;")
                             and "44566" in x["notes"] and not x["period_start"] and not x["period_end"],"unexpected date difference")
                        x=dict(x,**dict(zip(DATE_FIELDS,NEW)));changed.add(k)
                    if template is None: template=x
                    wr.writerow(x)
                need(len(hit)==116164 and set(d)-hit==set(fixture),"unexpected difference")
                need(changed==(expected_dates if item=="A04-1" else set()),"wrong date set")
                for k in sorted(fixture):
                    r=d[k]; a=fixture[k]
                    need(not r["facility_code"] and r["raw_value"].strip()==a[metric] and r["report_status"]==a["report_status"]
                         and r["facility_name"]==a["facility_name"] and r["snapshot"]==a["snapshot"],"fixture mismatch")
                    x=nowrow(r,template,item,jst);stats[r["report_status"]]+=1;stats["explicit_zero"]+=x["value"]=="0";wr.writerow(x)
        need(dict(stats)=={"報告済み":45,"未報告":5,"explicit_zero":zero},"wrong new row semantics")
        # Read back both files independently. Old rows may differ only on the fixed date coordinates.
        with gzip.open(base/filename,"rt",encoding="utf-8-sig",newline="") as a, gzip.open(out/filename,"rt",encoding="utf-8",newline="") as b:
            left,right=csv.DictReader(a),csv.DictReader(b)
            for x in left:
                y=next(right)
                need(y==(dict(x,**dict(zip(DATE_FIELDS,NEW))) if coord(x) in changed else x),"unexpected readback delta")
            added=set()
            for y in right:
                k=coord(y); r=d[k]
                need(k in fixture and k not in added and y["region_code"]=="" and y["value"]==r["value"]
                     and y["period_start"]==y["period_end"]==r["snapshot"] and y["analysis_permission"]=="NOT_AUTHORIZED"
                     and json.loads(y["notes"])["source_raw"]==r,"added row readback mismatch")
                added.add(k)
            need(added==set(fixture),"incomplete readback")
        result[item]={"rows":116214,"unchanged":116164-len(changed),"changed_date":len(changed),"added":dict(stats),
                      "csv_sha256":hash_file(out/filename,True),"stored_sha256":hash_file(out/filename),"bytes":(out/filename).stat().st_size}
    return result

if __name__=="__main__":
    base,out=map(Path,sys.argv[1:3])
    expected={(DATE_FILE,n) for n in DATES}
    print(json.dumps(build(base,out,sys.argv[3],expected),ensure_ascii=False,indent=2))
