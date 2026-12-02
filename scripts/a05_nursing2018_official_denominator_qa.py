"""2018 nursing population-denominator reproducibility gate (pre-analysis only).
Reads preserved official source-derived tables. Never overwrites candidate data.
"""
import csv, json
from pathlib import Path
from datetime import datetime, timezone, timedelta
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256

ROOT=Path("data/metadata/a05")
WORKFORCE=ROOT/"workforce_independent_regenerated.csv"
POP=ROOT/"population2018_official_candidate.csv"
OUT=ROOT/"nursing2018_official_denominator_exact_rate_qa.json"
JST=timezone(timedelta(hours=9))
with WORKFORCE.open(encoding="utf-8",newline="") as f: work=list(csv.DictReader(f))
with POP.open(encoding="utf-8",newline="") as f: pop=list(csv.DictReader(f))
pops={}
for r in pop:
    assert r["year"]=="2018" and r["reference_date"]=="2018-10-01"
    k=r["prefecture_code"]
    assert k not in pops
    pops[k]=Decimal(r["population_thousands"])*1000
assert len(pops)==48
keys={}
for r in work:
    if r["year"]!="2018" or r["domain"]!="nursing": continue
    k=(r["region_code"],r["indicator"])
    keys.setdefault(k,{})[r["measure"]]=r
assert len(keys)==192
checks=[]
for (region,job),r in sorted(keys.items()):
    assert set(r)=={"count","rate"},(region,job)
    count=Decimal(r["count"]["value"])
    published=Decimal(r["rate"]["value"])
    calc=count*Decimal(100000)/pops[region]
    rounded=calc.quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)
    checks.append({"region_code":region,"profession":job,"count":int(count),
                   "denominator_population":int(pops[region]),
                   "published_rate":str(published),"reconstructed_rate":str(rounded),
                   "equal":rounded==published,
                   "original_count_csv_row":r["count"]["source_row"],
                   "original_rate_csv_row":r["rate"]["source_row"],
                   "original_source_id":r["count"]["source_id"]})
assert len(checks)==192
mis=[x for x in checks if not x["equal"]]
out={"recorded_jst":datetime.now(JST).isoformat(),"purpose":"Pre-analysis original published-rate reproducibility QA, not new research outcome","region_count":len(pops),
     "nursing_rate_cells":len(checks),"matches":len(checks)-len(mis),"mismatches":mis,
     "arithmetic":"ROUND_HALF_UP(count * 100000 / (population_thousands * 1000), one decimal place)",
     "source_files":[{"path":str(x),"sha256":sha256(x.read_bytes()).hexdigest()} for x in [WORKFORCE,POP]],
     "official_rate_denominator_source":"https://www.mhlw.go.jp/toukei/saikin/hw/eisei/18/dl/sanko2.pdf",
     "official_methodology_source":"https://www.mhlw.go.jp/toukei/saikin/hw/eisei/18/dl/gaiyo.pdf",
     "rate_uses_published_1000_person_population":True,
     "remarks":["The MHLW annex explicitly gives denominator values in persons, multiples of 1000.","The rate matches the published one-decimal rates using the cited denominator values, without estimating an unobserved person-level denominator.","This validation applies to 2018 nursing rates only, not cross-year comparability."],
     "acceptance":"2018_PUBLISHED_RATE_REPRODUCIBILITY_VERIFIED","cross_year_comparability":"hold","analysis_authorized":False}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:out[k] for k in ["recorded_jst","region_count","nursing_rate_cells","matches","mismatches","acceptance","analysis_authorized"]},ensure_ascii=False))
assert not mis,mis
