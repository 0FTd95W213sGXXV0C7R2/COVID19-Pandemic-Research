import csv,json,pathlib,hashlib,datetime,collections
d=pathlib.Path("data/analysis_items")
stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
header="項目ID,指標名,変数分類,観測期間,時間粒度,地域粒度,地域コード,属性,実測値,単位,分母,出典,原本内位置,品質判定,研究上の注意点,記録日時".split(",")
with open("data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv",encoding="utf-8-sig",newline="") as f:
    ids={r["変数ID"] for r in csv.DictReader(f) if r["変数ID"].startswith("H")}
assert len(ids)==19
assert {p.stem for p in d.glob("H*.csv")}==ids
prior=json.loads((d/"H_large_migration_audit_20261215.json").read_text())["files"]
out={}
for id in sorted(ids):
    p=d/(id+".csv")
    sha=hashlib.sha256(p.read_bytes()).hexdigest()
    with p.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.reader(f);assert next(reader)==header
        rows=list(reader)
    assert all(len(r)==16 and r[0]==id for r in rows)
    keys=collections.Counter(tuple(r[i] for i in (1,3,4,5,6,7,9)) for r in rows)
    blanks={header[i]:sum(not r[i].strip() for r in rows) for i in range(16)}
    out[id]={"rows":len(rows),"sha256":sha,"large_migration_hash_match":sha==prior[id]["sha256"] if id in prior else None,"duplicate_observation_keys":sum(v-1 for v in keys.values() if v>1),"blank_fields":blanks,"classes":dict(collections.Counter(r[2] for r in rows)),"quality":dict(collections.Counter(r[13] for r in rows)),"units":dict(collections.Counter(r[9] for r in rows))}
    if id in prior: assert len(rows)==prior[id]["rows"]
    assert not out[id]["duplicate_observation_keys"],id
report={"recorded_at_jst":stamp,"scope":"structural readback only; not formal research adoption","items":out,"total_rows":sum(x["rows"] for x in out.values()),"item_count":len(out)}
(d/"H_final_structure_audit_20261215.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))
