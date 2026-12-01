#!/usr/bin/env python3
"""Source-only P02 Figshare v1 XLSX schema audit: keys, dates, fields, no modeling."""
import hashlib,json
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
root=Path(__file__).resolve().parents[1]
src=root/"data/behavior/raw/covid19_japan.xlsx"
expected_sha="d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61"
data=src.read_bytes()
assert hashlib.sha256(data).hexdigest()==expected_sha and len(data)==731879,"original binary mismatch"
wb=load_workbook(src,read_only=True,data_only=True)
assert wb.sheetnames==["covid19_japan"]
ws=wb.active
rows=ws.iter_rows(values_only=True)
headers=list(next(rows))
assert len(headers)==20 and len(set(headers))==20
for field in ["date","prefectural name","id","time","stayhome","infections","infectons_total"]:
    assert field in headers,field
idx={v:i for i,v in enumerate(headers)}
dates=Counter();prefs=Counter();seen=set();identifiers=defaultdict(set)
types=defaultdict(Counter);missing=Counter();rowcount=0
for row in rows:
    if not any(v is not None for v in row):continue
    rowcount+=1
    d=row[idx["date"]]
    if isinstance(d,datetime):d=d.date()
    elif isinstance(d,str):d=date.fromisoformat(d[:10])
    assert isinstance(d,date)
    p=row[idx["prefectural name"]]
    assert isinstance(p,str) and p
    assert (d,p) not in seen,"duplicate prefecture/date"
    seen.add((d,p));dates[d.isoformat()]+=1;prefs[p]+=1
    identifiers[p].add(row[idx["id"]])
    for i,h in enumerate(headers):
        v=row[i] if i<len(row) else None
        types[h][type(v).__name__]+=1
        if v is None:missing[h]+=1
wb.close()
expect_dates={(date(2020,1,6)+timedelta(days=i)).isoformat() for i in range(175)}
problems=[]
if rowcount!=8225:problems.append("row count unexpected "+str(rowcount))
if len(prefs)!=47:problems.append("prefecture count unexpected")
if len(dates)!=175 or set(dates)!=expect_dates:problems.append("date coverage unexpected")
if any(n!=47 for n in dates.values()):problems.append("non-complete dates")
if any(n!=175 for n in prefs.values()):problems.append("non-complete prefectures")
if any(len(s)!=1 for s in identifiers.values()):problems.append("unstable prefecture id")
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
stem="p02_figshare_v1_schema_integrity_20261201"
summary={
 "schema":"p02_figshare_v1_original_schema_v1","recorded_at_jst":at,
 "source":"https://doi.org/10.6084/m9.figshare.14658618.v1",
 "source_path":str(src.relative_to(root)),"source_sha256":expected_sha,"bytes":len(data),
 "sheet":"covid19_japan","rows":rowcount,"columns":len(headers),
 "unique_prefectures":len(prefs),"unique_dates":len(dates),"start":min(dates),"end":max(dates),
 "duplicate_pairs":0,"complete_prefecture_date_coverage":not problems,
 "fields":[{"name":h,"missing_cells":missing[h],"type_counts":dict(types[h])} for h in headers],
 "errors":problems,"statistical_analysis":False,"source_unchanged":True,
 "adoption":"HOLD_PENDING_MODEL_DUMMY_AND_STAYHOME_DEFINITION_REVIEW"
}
out=root/"data/metadata/p02";out.mkdir(parents=True,exist_ok=True)
(out/(stem+".json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=(
 "# P02 Figshare v1原本：スキーマ監査\n\n記録日時（日本時間）："+at+
 "\n\n一次出典：https://doi.org/10.6084/m9.figshare.14658618.v1\n\n"+
 "原本731879バイトのSHA256照合済み。データ行"+str(rowcount)+"、20列、"+
 str(len(prefs))+"都道府県、"+str(len(dates))+"日（"+min(dates)+"〜"+max(dates)+"）。"+
 "重複ペア0、カバレッジ異常"+str(len(problems))+"件。\n\n"+
 "元の列名（例: infectons_total）は誤字を含めて一切変更しない。"+
 "モデル用ダミー・stayhomeの意味は原著コードで照合するまで未確定。"+
 "欠測補間・推定・分析は行っていない。正式採用保留。\n\n"+
 "検証JSON：data/metadata/p02/"+stem+".json\n"
)
(root/"docs/P02_FIGSHARE_V1_SOURCE_SCHEMA_CHECK_20261201.md").write_text(report,encoding="utf-8")
print(json.dumps({"at":at,"rows":rowcount,"prefectures":len(prefs),"days":len(dates),"problems":problems},ensure_ascii=False))
if problems:raise SystemExit("source structure discrepancy")
