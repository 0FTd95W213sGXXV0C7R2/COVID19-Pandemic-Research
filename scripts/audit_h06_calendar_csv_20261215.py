import csv,json,datetime as d,pathlib,re,collections
D=pathlib.Path("data/analysis_items")
official={}
for period in ["2017_2019","2020_2022"]:
 j=json.loads((D/f"H06_calendar_{period}_tokyo_comparison_20261215.json").read_text())
 for r in j["rows"]:
  assert r["match"]
  official[(r["year"],r["week"])]=d.date.fromisoformat(r["iso_start"])
for y in [2023,2024]:
 for line in pathlib.Path(f"data/raw/h06/calendar/{y}_0.txt").read_text().splitlines():
  v=re.sub(r"^\s*\d+月\s*","",line).split()
  if len(v)!=8 or not all(x.isdigit() for x in v):continue
  w,*days=map(int,v);start=d.date.fromisocalendar(y,w,1)
  assert days==[(start+d.timedelta(days=i)).day for i in range(7)]
  official[y,w]=start
assert len(official)==417
out={}
for id in ["H06-1","H06-2"]:
 counts=collections.Counter();errors=[]
 with (D/f"{id}.csv").open(encoding="utf-8-sig") as f:
  for r in csv.DictReader(f):
   if r["時間粒度"]!="週次":continue
   counts["weekly"]+=1
   try:
    a,b=map(d.date.fromisoformat,r["観測期間"].split("/"))
    y,w,_=a.isocalendar()
    assert official[y,w]==a and b==a+d.timedelta(days=6)
    m=re.search(r"疫学年週=(\d{4})-W(\d+)",r["研究上の注意点"])
    if m:assert tuple(map(int,m.groups()))==(y,w)
    counts["matched"]+=1
    counts[f"year_{y}"]+=1
   except Exception as e:errors.append({"period":r["観測期間"],"position":r["原本内位置"],"error":str(e)})
 out[id]={"counts":dict(counts),"errors":errors}
(D/"H06_calendar_csv_direct_audit_20261215.json").write_text(json.dumps({"recorded_at_jst":d.datetime.now(d.timezone(d.timedelta(hours=9))).isoformat(),"reference_weeks":len(official),"items":out,"limitation":"2017–2022 end dates derived from seven-day interval; source transcription independence not reverified"},ensure_ascii=False,indent=2))
