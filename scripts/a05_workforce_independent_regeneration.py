"""A05 independent reconstruction strictly from preserved official CSV bytes.
Does not use existing integrated candidate for extraction, ordering, or labels.
All comparisons are performed after the independently generated dataset exists.
"""
import csv
import hashlib
import json
import pathlib
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal

ROOT = pathlib.Path("data/metadata/a05")
OUT = ROOT / "workforce_independent_regenerated.csv"
AUDIT = ROOT / "workforce_independent_regeneration_audit.json"
PREF = ("全国 北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 "
        "新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 "
        "和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 "
        "大分県 宮崎県 鹿児島県 沖縄県").split()
JOBS = ["保健師", "助産師", "看護師", "准看護師"]
PHYSICIAN = {
    2018: ("000031889120", "data/raw/a05/workforce/recovery/physician2018_000031889120_1.raw", (2, 3, 4, 11)),
    2020: ("000032179746", "data/raw/a05/workforce/physician_workplace/2020_000032179746.csv", (4, 5, 6, 13)),
    2022: ("000040155753", "data/raw/a05/workforce/physician_workplace/2022_000040155753.csv", (4, 5, 6, 13)),
    2024: ("000040383754", "data/raw/a05/workforce/physician_workplace/2024_000040383754.csv", (4, 5, 6, 13)),
}
NURSING = {
    2018: ("000031860656", "data/raw/a05/workforce/nursing_totals/000031860656.csv"),
    2020: ("000032156320", "data/raw/a05/workforce/official_sources/000032156320.csv"),
    2022: ("000040125252", "data/raw/a05/workforce/nursing2022/000040125252.csv"),
    2024: ("000040298297", "data/raw/a05/workforce/nursing_totals/000040298297.csv"),
}
def norm(s):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s))
def region(raw, expected, physician=False):
    name = norm(raw)
    if physician:
        if expected == 0:
            assert "全国" in name, ("physician national", raw)
            return
        assert name.startswith(f"{expected:02}"), ("physician code", expected, raw)
        name = name[2:]
    if expected == 0:
        assert name == "全国", ("national", raw)
    else:
        canonical = PREF[expected]
        assert name in {canonical, canonical[:-1]} if canonical[-1] in "都府県" else name == canonical, (expected, raw, canonical)
def decimal(s):
    n = norm(s).replace(",", "")
    assert re.fullmatch(r"\d+(?:\.\d+)?", n), ("not numeric", s)
    return Decimal(n)
def load(path, source_id):
    p = pathlib.Path(path)
    b = p.read_bytes()
    rows = list(csv.reader(b.decode("cp932").splitlines()))
    meta = {"path": path, "source_id": source_id, "sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    return rows, meta

generated = []
sources = []
for year, (sid, path, cols) in PHYSICIAN.items():
    rows, meta = load(path, sid)
    assert "医師" in "".join(rows[1])
    if year == 2018:
        start = next(i for i, r in enumerate(rows) if r and "全国" in norm(r[0]))
    else:
        start = next(i for i, r in enumerate(rows) if len(r)>1 and norm(r[1])=="全国")
    assert start < 12
    counts = defaultdict(dict)
    for code in range(48):
        pos = start + code
        r = rows[pos]
        region(r[0] if year==2018 else r[0] if code else r[1], code, physician=code != 0)
        nums = [decimal(r[c-1]) for c in cols]
        assert nums[1] == nums[2] + nums[3], ("hospital+clinic", year, code)
        counts[code] = dict(zip(["physician_total","medical_facility","hospital","clinic"],nums))
        for name, value, col in zip(["physician_total","medical_facility","hospital","clinic"],nums,cols):
            generated.append({"year":str(year),"region_code":f"{code:02}","domain":"physician","indicator":name,
                              "measure":"count","value":str(value),"unit":"人","source_id":sid,
                              "source_path":path,"source_row":str(pos+1),"source_column":str(col)})
    for name in counts[0]:
        assert sum(counts[i][name] for i in range(1,48)) == counts[0][name], ("physician national",year,name)
    sources.append({**meta,"domain":"physician","year":year,"region_rows":48,"numeric_cells":192})
for year, (sid, path) in NURSING.items():
    rows, meta = load(path, sid)
    assert "衛生行政報告例" in "".join(rows[0])
    assert "人口" in "".join("".join(x) for x in rows[:5]) and "保健師" in "".join(rows[2])
    assert "第1表" in norm("".join(rows[2]))
    assert "2020" in "".join(rows[0]) if year==2020 else True
    start = next(i for i,r in enumerate(rows) if len(r)>=9 and norm(r[0])=="全国")
    assert start < 10
    counts = defaultdict(dict)
    for code in range(48):
        pos = start + code
        r = rows[pos]
        region(r[0],code)
        for idx in range(8):
            job = JOBS[idx%4]
            measure = "count" if idx<4 else "rate"
            value = decimal(r[idx+1])
            if idx<4: assert value == value.to_integral_value()
            counts[code][(job,measure)] = value
            generated.append({"year":str(year),"region_code":f"{code:02}","domain":"nursing","indicator":job,
                              "measure":measure,"value":str(value),"unit":"人" if idx<4 else "人/10万人",
                              "source_id":sid,"source_path":path,"source_row":str(pos+1),"source_column":str(idx+2)})
    for job in JOBS:
        assert sum(counts[i][(job,"count")] for i in range(1,48)) == counts[0][(job,"count")], ("nursing national",year,job)
    sources.append({**meta,"domain":"nursing","year":year,"region_rows":48,"numeric_cells":384})

generated.sort(key=lambda r:(int(r["year"]),r["domain"],int(r["region_code"]),r["indicator"],r["measure"]))
fields = list(generated[0])
with OUT.open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields)
    writer.writeheader()
    writer.writerows(generated)

def key(r): return (r["year"],r["region_code"],r["domain"],r["indicator"],r["measure"])
new_index={key(r):r for r in generated}
assert len(new_index)==len(generated)==2304
old_index={}
for r in csv.DictReader((ROOT/"physician_workplace_integrated_candidate.csv").open(encoding="utf-8",newline="")):
    for name in ("physician_total","medical_facility","hospital","clinic"):
        k=(r["year"],r["prefecture_code"],"physician",name,"count")
        assert k not in old_index
        old_index[k]={"value":r[name],"source_id":r["stat_inf_id"],"source_path":r["source_path"],
                      "source_row":r["source_row"],"source_column":r[{"physician_total":"total_col","medical_facility":"facility_col",
                       "hospital":"hospital_col","clinic":"clinic_col"}[name]]}
for r in csv.DictReader((ROOT/"nursing_integrated_candidate.csv").open(encoding="utf-8",newline="")):
    k=(r["year"],r["region_code"],"nursing",r["profession"],r["measure"])
    assert k not in old_index
    old_index[k]= {"value":r["value"],"source_id":r["source_id"],
                   "source_path":r["source_path"],"source_row":r["source_row_or_cell"],
                   "source_column":r["source_column"]}
assert len(old_index)==2304
checks=[]
for k,r in new_index.items():
    prev=old_index.get(k)
    numeric=prev is not None and decimal(prev["value"])==decimal(r["value"])
    if prev is not None and k[2]=="nursing" and k[0]=="2020":
        api=json.loads(prev["source_row"])
        tab=str(250+10*JOBS.index(k[3])+(40 if k[4]=="rate" else 0)).zfill(4)
        provenance=(prev["source_id"]=="0004026841" and r["source_id"]=="000032156320"
                    and prev["source_path"]=="data/metadata/a05/nursing_2020_candidate.csv"
                    and api["@tab"]==tab and api["@area"]==k[1]+"000"
                    and api["@time"]=="2020000000" and decimal(api["$"])==decimal(r["value"]))
    else:
        provenance=(prev is not None and prev["source_id"]==r["source_id"]
                    and prev["source_path"]==r["source_path"]
                    and prev["source_row"]==r["source_row"] and prev["source_column"]==r["source_column"])
    checks.append({"key":list(k),"value_equal":numeric,"provenance_equal":provenance} if numeric and provenance else
                  {"key":list(k),"value_equal":numeric,"provenance_equal":provenance,"new":r,"existing":prev})
summary={"rows":len(checks),"value_matches":sum(c["value_equal"] for c in checks),
         "provenance_matches":sum(c["provenance_equal"] for c in checks),
         "mismatches":[c for c in checks if not c["value_equal"] or not c["provenance_equal"]]}
audit={"recorded_jst":datetime.now(timezone(timedelta(hours=9))).isoformat(),
       "method":"Fresh reconstruction from eight raw official CP932 CSVs, fixed official column structures and independently verified row labels; integrated candidates used only after regeneration",
       "sources":sources,"independent_csv":str(OUT),"independent_csv_sha256":hashlib.sha256(OUT.read_bytes()).hexdigest(),
       "summary":summary,"limitations":["Fixed table layouts are audited for these four survey vintages; semantic comparability across vintages still requires separate acceptance review",
                                    "2020 API archive and official CSV are distinct official channels; only official CSV is used to reconstruct here"],
       "acceptance":"hold"}
AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"recorded_jst":audit["recorded_jst"],"source_tables":len(sources),
                  "rows":len(checks),"value_matches":summary["value_matches"],
                  "provenance_matches":summary["provenance_matches"],
                  "mismatches":len(summary["mismatches"]),"acceptance":"hold"},ensure_ascii=False))
assert summary["value_matches"]==summary["provenance_matches"]==2304
