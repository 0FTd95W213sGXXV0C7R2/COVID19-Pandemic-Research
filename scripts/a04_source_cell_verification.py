#!/usr/bin/env python3
"""A04 raw-source, cell-provenance and facility-coverage audit. No statistical analysis."""
import csv, hashlib, json, re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/metadata/a04"
MAN_W = ROOT / "data/metadata/mhlw/weekly_inpatient_survey_manifest.json"
MAN_G = ROOT / "data/metadata/mhlw/gmis_all_snapshots_manifest.json"
AUD_W = ROOT / "data/audits/mhlw/weekly_inpatient_survey_audit.json"
AUD_G = ROOT / "data/audits/mhlw/gmis_all_snapshots_audit.json"
PREFS = ("北海道","青森県","岩手県","宮城県","秋田県","山形県","福島県","茨城県","栃木県","群馬県",
"埼玉県","千葉県","東京都","神奈川県","新潟県","富山県","石川県","福井県","山梨県","長野県",
"岐阜県","静岡県","愛知県","三重県","滋賀県","京都府","大阪府","兵庫県","奈良県","和歌山県",
"鳥取県","島根県","岡山県","広島県","山口県","徳島県","香川県","愛媛県","高知県","福岡県",
"佐賀県","長崎県","熊本県","大分県","宮崎県","鹿児島県","沖縄県")
PREF_SET = set(PREFS)
# Historical schema IDs are from the original workbook structural audit, not inferred across years.
# These are COLUMN ADDRESSES only; longitudinal definition comparability is never asserted.
MAP = {
"6745ac0f25": {"hospitalized":5,"severe":10},
"5ff08f9bbd": {"hospitalized":5,"severe":10},
"f3472b74b1": {"hospitalized":5,"severe":10},
"9bf2552d51": {"hospitalized":5,"severe":10},
"72624e14af": {"hospitalized":5,"severe":12},
"534cb4f6b8": {"hospitalized":3,"severe":12},
"ac15de1f12": {"hospitalized":3,"severe":12},
"910a6b6ca1": {"hospitalized":2,"severe":9},
"5cf78895c1": {"hospitalized":2,"severe":15,"moderate_II":9},
}
def norm_pref(v):
    x=re.sub(r"[\s　]","",str(v or ""))
    return re.sub(r"^\d{1,2}","",x)
def raw(v):
    return "" if v is None else str(v).strip()
def category(v):
    x=raw(v)
    if not x:return "blank"
    if isinstance(v,(int,float)) and not isinstance(v,bool):return "numeric"
    if re.fullmatch(r"[+-]?\d+(?:,\d{3})*(?:\.\d+)?",x):return "numeric"
    return "original_non_numeric"
def verify(item):
    p=ROOT / item["local_path"]
    if not p.is_file():raise FileNotFoundError(str(p))
    blob=p.read_bytes()
    sh=hashlib.sha256(blob).hexdigest()
    if sh!=item["sha256"]:raise AssertionError(f"SHA256 mismatch {p}")
    return p,blob
def audit_weekly():
    manifest=json.loads(MAN_W.read_text(encoding="utf-8"))
    previous=json.loads(AUD_W.read_text(encoding="utf-8"))
    old={s["snapshot_date"]:s for s in previous["snapshots"]}
    sources=[s for s in manifest["results"] if s["status"]=="downloaded"]
    source_audit=[]
    totals=Counter()
    samples=defaultdict(Counter)
    filepath=OUT/"weekly_original_cells.csv"
    with filepath.open("w",newline="",encoding="utf-8") as fo:
        wr=csv.writer(fo)
        wr.writerow(["snapshot_date","prefecture","indicator","schema_id","sheet","source_row_1based","source_col_1based","original_token","token_category","source_file","source_sha256","source_url","acceptance"])
        for item in sorted(sources,key=lambda x:x["snapshot_date"]):
            p,blob=verify(item)
            old_item=old.get(item["snapshot_date"])
            if not old_item:raise AssertionError("Missing archived weekly schema audit")
            sid=old_item["schema_id"]
            if sid not in MAP:raise AssertionError(f"Unknown weekly schema: {sid}")
            wb=load_workbook(p,read_only=False,data_only=True)
            ws=wb.worksheets[0]
            header=None
            for row in ws.iter_rows(min_row=1,max_row=min(20,ws.max_row)):
                for cell in row:
                    if raw(cell.value) in ("都道府県名","都道府県"):
                        header=(cell.row,cell.column);break
                if header:break
            if not header:raise AssertionError("Missing prefecture header "+str(p))
            rows=[]
            for row in ws.iter_rows(min_row=header[0]+1):
                cell=row[header[1]-1]
                pref=norm_pref(cell.value)
                if pref in PREF_SET:rows.append((cell.row,pref))
            if len(rows)!=47 or len({x[1] for x in rows})!=47:raise AssertionError(f"Coverage mismatch {p}: {len(rows)}")
            if old_item["data_row_count"]!=47:raise AssertionError("Legacy row discrepancy")
            merged=[str(r) for r in ws.merged_cells.ranges if r.min_row<=header[0]+3 and r.max_row>=max(1,header[0]-4)]
            # Keep real cell coordinates and literal notes; blank cells in a merged group remain blank.
            header_cells=[]
            for row in ws.iter_rows(min_row=1,max_row=min(ws.max_row,header[0]+3)):
                for cell in row:
                    if cell.value is None:continue
                    val=raw(cell.value)
                    if val:
                        header_cells.append({"cell":cell.coordinate,"text":val[:600]})
            # Capture text outside the 47 prefecture rows without treating those as observations.
            data_row_set={j for j,_ in rows}
            notes=[]
            for row in ws.iter_rows(min_row=header[0]+1):
                if row[0].row in data_row_set:continue
                vals=[{"cell":cell.coordinate,"text":raw(cell.value)[:750]} for cell in row if cell.value is not None and raw(cell.value)]
                if vals:notes.extend(vals[:9])
            local=Counter()
            for rid,pref in rows:
                for ind,col in MAP[sid].items():
                    v=ws.cell(rid,col).value
                    token=raw(v);kind=category(v)
                    wr.writerow([item["snapshot_date"],pref,ind,sid,ws.title,rid,col,token,kind,item["local_path"],item["sha256"],item["source_url"],"hold_not_adopted"])
                    local[f"{ind}:{kind}"]+=1;totals[f"{ind}:{kind}"]+=1
                    if kind=="original_non_numeric":samples[ind][token]+=1
            wb.close()
            source_audit.append({"date":item["snapshot_date"],"schema_id":sid,"source":item["local_path"],"sha256":item["sha256"],"verified_bytes":len(blob),"sheet":ws.title,"header_row":header[0],"prefecture_column":header[1],"prefecture_count":len(rows),"cell_counts":dict(local),"merged_header_ranges":merged,"original_header_cells":header_cells,"unclassified_note_cells":notes[:80],"note_cells_total":len(notes)})
    return {"source_count":len(sources),"date_range":[source_audit[0]["date"],source_audit[-1]["date"]],"cell_inventory":"data/metadata/a04/weekly_original_cells.csv","total_cell_categories":dict(totals),"literal_non_numeric_token_counts":{k:dict(v.most_common(50)) for k,v in samples.items()},"sources":source_audit,"limits":["Raw values preserve nonnumeric symbol and source row/column; no zero replacement.","A source-specific header and notes snapshot is stored; labels are not asserted equivalent across periods.","Published spreadsheet only, not any preceding PDF-only period.","No statistical analysis conducted."]}
def audit_gmis():
    manifest=json.loads(MAN_G.read_text(encoding="utf-8"))
    previous=json.loads(AUD_G.read_text(encoding="utf-8"))
    archived={x["snapshot_date"]:x for x in previous["snapshots"]}
    items=sorted([s for s in manifest["results"] if s["status"]=="downloaded"],key=lambda x:x["snapshot_date"])
    dates={}
    coverage=[]
    deltas=[]
    prev=None
    raw_path=OUT/"gmis_prefecture_source_coverage.csv"
    with raw_path.open("w",newline="",encoding="utf-8") as fo:
        wr=csv.writer(fo)
        wr.writerow(["snapshot_date","prefecture","source_facilities","reported","unreported","secured_numeric","secured_blank","immediate_numeric","immediate_blank","inpatient_numeric","inpatient_blank","source_file","source_sha256","acceptance"])
        for item in items:
            p,blob=verify(item)
            entry=archived[item["snapshot_date"]]
            rows=list(csv.reader(blob.decode(item.get("encoding") or "cp932").splitlines()))
            hi=item["header_line_1based"]-1;head=[x.strip() for x in rows[hi]];pos={n:i for i,n in enumerate(head)}
            name={"secured":"確保病床数","immediate":item["immediate_bed_column"],"inpatient":item["inpatient_column"]}
            required=["医療機関コード","都道府県","報告状況"]+list(name.values())
            if any(col not in pos for col in required):raise AssertionError(f"Column missing {p}")
            stat=defaultdict(Counter)
            coded=defaultdict(set)
            overall=Counter()
            for row in rows[hi+1:]:
                if not any(str(x).strip() for x in row):
                    continue
                # The archived structural auditor counts every non-empty data row,
                # padding short rows to header width. Mirror it exactly, but flag
                # incomplete records as unknown rather than silently dropping them.
                row = row + [""] * max(0, len(head) - len(row))
                pref=row[pos["都道府県"]].strip() or "(missing prefecture)"
                code=row[pos["医療機関コード"]].strip()
                if code:
                    coded[pref].add(code)
                z=stat[pref];z["total"]+=1
                status=row[pos["報告状況"]].strip()
                if status=="報告済み":z["reported"]+=1
                elif status=="未報告":z["unreported"]+=1
                else:z["other_status"]+=1
                for key,col in name.items():
                    token=row[pos[col]].strip().replace(",","")
                    if re.fullmatch(r"-?\d+",token):z[key+"_numeric"]+=1
                    elif not token:z[key+"_blank"]+=1
                    else:z[key+"_other"]+=1
            if sum(x["total"] for x in stat.values())!=entry["facility_records"]:raise AssertionError(f"Count mismatch {p}")
            if sum(x["unreported"] for x in stat.values())!=entry["report_status_counts"].get("未報告",0):raise AssertionError("Unreported mismatch")
            for pref in sorted(stat):
                z=stat[pref]
                wr.writerow([item["snapshot_date"],pref,z["total"],z["reported"],z["unreported"],z["secured_numeric"],z["secured_blank"],z["immediate_numeric"],z["immediate_blank"],z["inpatient_numeric"],z["inpatient_blank"],item["local_path"],item["sha256"],"hold_not_adopted"])
            if prev is not None:
                fromdate,fromcodes=prev
                if fromdate=="2023-09-06" and item["snapshot_date"]=="2023-11-01":
                    for pref in sorted(set(fromcodes)|set(coded)):
                        old=fromcodes.get(pref,set());new=coded.get(pref,set())
                        deltas.append({"prefecture":pref,"previous_facilities":len(old),"current_facilities":len(new),"common":len(old&new),"previous_only":len(old-new),"current_only":len(new-old)})
            prev=(item["snapshot_date"],coded)
            coverage.append({"date":item["snapshot_date"],"prefectures_present":len(stat),"facility_rows":sum(x["total"] for x in stat.values()),"reported":sum(x["reported"] for x in stat.values()),"unreported":sum(x["unreported"] for x in stat.values()),"unknown_status":sum(x["other_status"] for x in stat.values()),"source_sha256":item["sha256"]})
    if len(coverage)!=43:raise AssertionError(f"Expected 43 G-MIS sources, got {len(coverage)}")
    return {"sources_verified":len(coverage),"source_coverage_csv":"data/metadata/a04/gmis_prefecture_source_coverage.csv","per_source":coverage,"coverage_discontinuity_2023_09_to_11":{"from":"2023-09-06","to":"2023-11-01","by_prefecture":deltas,"previous_only_total":sum(x["previous_only"] for x in deltas),"current_only_total":sum(x["current_only"] for x in deltas)},"limits":["No interpretation of facility closure from source appearance/disappearance.","Missing and unreported values remain distinct.","No occupancy rate or continuity correction calculated."]}
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    w=audit_weekly();g=audit_gmis()
    recorded=datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Tokyo")).isoformat()
    result={"recorded_jst":recorded,"status":"raw_sources_sha256_verified_cells_extracted_not_adopted","weekly":w,"gmis":g,"acceptance":{"weekly":"hold","gmis":"hold","icu":"not_verified","ecmo":"not_verified","ventilator":"not_verified"}}
    path=OUT/"source_cell_verification_audit.json"
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"recorded_jst":recorded,"weekly_sources":w["source_count"],"weekly_cells":sum(w["total_cell_categories"].values()),"gmis_sources":g["sources_verified"],"gmis_records":sum(x["facility_rows"] for x in g["per_source"]),"source_audit":str(path),"status":result["status"]},ensure_ascii=False))
if __name__=="__main__":main()
