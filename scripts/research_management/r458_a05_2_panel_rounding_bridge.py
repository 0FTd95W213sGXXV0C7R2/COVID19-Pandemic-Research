#!/usr/bin/env python3
"""R458: independent source-panel invariants and 2021/2024 Table10/Table11 bridge.

Read only archived R457 source panel and R264 source crosswalk. Never overwrite
the canonical dataset, canonical QA, another agent's branch, or adopted items.
No statistics are imputed or replaced with rounded-bin sums.
"""
from __future__ import annotations
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
PANEL=ROOT/"data/processed/R457_A05_2_47PREF_2017_2024_T10_ORIGINAL_21432.csv"
PANEL_RECEIPT=ROOT/"data/audits/R457_A05_2_21432_DIRECT_XLSX_SOURCE_BRIDGE.json"
CROSSWALK=ROOT/"data/audits/R264_A05_2_2021_2024_T10_T11_1692_CROSSWALK.jsonl"
R264=ROOT/"data/audits/R264_A05_2_2021_2024_T10_T11_VERIFICATION.json"
OUT=ROOT/"data/audits/R458_A05_2_21432_PANEL_AND_T10_T11_1692_INDEPENDENT_QA.json"
PER_CROSSWALK=ROOT/"data/audits/R458_A05_2_1692_TABLE10_TABLE11_CROSSWALK.jsonl"
AGEREF=("01000",)+tuple(f"010{x:02d}" for x in range(1,18))+("04018",)
GROUPS={"000":["01000"],"008":["01001","01002","01003"],
        "002":["01004","01005","01006","01007","01008","01009","01010","01011","01012","01013"],
        "003":["01014","01015","01016","01017","04018"],
        "006":["01014","01015"],
        "007":["01016","01017","04018"]}
BAND_GROUPS=tuple(x for x in GROUPS if x!="000")

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda: f.read(1048576),b""):
            h.update(c)
    return h.hexdigest()

def main():
    started=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
    receipt=json.loads(PANEL_RECEIPT.read_text("utf-8"))
    baseline=json.loads(R264.read_text("utf-8"))
    assert receipt["source_first_panel_sha256"]==sha256(PANEL), "R457 panel changed"
    assert receipt["extracted_original_cells"]==21432
    panel={}
    original_paths=Counter()
    columns=Counter()
    populations=Counter()
    years=Counter()
    marker_count=0
    with PANEL.open(encoding="utf-8",newline="") as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames and len(reader.fieldnames)==15
        for r in reader:
            year=int(r["year"]);area=r["prefecture_code"];sex=r["sex_code"];age=r["age_code"]
            key=(year,area,sex,age)
            assert key not in panel, ("duplicate",key)
            assert 2017<=year<=2024 and len(area)==5 and area.endswith("000")
            assert sex in ("000","001","002") and age in AGEREF
            assert r["population"]=="総人口" and r["unit"]=="千人"
            assert r["reference_date"]==f"{year}-10-01"
            assert r["value_thousand"]==r["raw_published_value"] and r["value_thousand"].lstrip("-").isdigit()
            val=int(r["value_thousand"])
            panel[key]=val
            years[year]+=1;original_paths[r["source_xlsx"]]+=1
            columns[(year,sex,age)]+=1
            populations[(area,year,sex)]+=1
    assert len(panel)==21432
    assert len(populations)==47*8*3
    assert all(n==19 for n in populations.values())
    assert all(years[y]==2679 for y in range(2017,2025))
    assert len(original_paths)==5
    for y in range(2017,2025):
        for age in AGEREF:
            for sex in ("000","001","002"):
                assert columns[(y,sex,age)]==47
    # These are *rounded* independently published values. Compute diagnostics
    # but never claim a mismatch means a wrong original or force a sum identity.
    sex_deltas=Counter()
    age_deltas=Counter()
    sex_absmax=0
    age_absmax=0
    examples=[]
    for y in range(2017,2025):
        for a in sorted({k[1] for k in panel if k[0]==y}):
            for age in AGEREF:
                total=panel[(y,a,"000",age)]
                split=panel[(y,a,"001",age)]+panel[(y,a,"002",age)]
                d=split-total
                sex_deltas[d]+=1
                sex_absmax=max(sex_absmax,abs(d))
                if d and len(examples)<20:examples.append({"type":"sex_total_vs_male_female","key":[y,a,age],"delta_thousand":d})
            for sex in ("000","001","002"):
                whole=panel[(y,a,sex,"01000")]
                by_age=sum(panel[(y,a,sex,age)] for age in AGEREF if age!="01000")
                d=by_age-whole
                age_deltas[d]+=1
                age_absmax=max(age_absmax,abs(d))
    # Every R264 crosswalk's Table10 values and coordinate keys are recalculated
    # directly from the R457 original XLSX-derived panel, not the R264 API source.
    rows={}
    cross_stats=Counter()
    cross_diff=Counter()
    by_year={}
    with CROSSWALK.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():continue
            c=json.loads(line)
            y=int(c["year"]);a=c["area_code"];sex=c["sex_code"];g=c["group_code"]
            key=(y,a,sex,g)
            assert key not in rows and y in (2021,2024)
            assert g in GROUPS and sex in ("000","001","002")
            ages=GROUPS[g]
            assert c["table10_age_codes"]==ages, ("wrong age bins",key)
            vals=[panel[(y,a,sex,age)] for age in ages]
            assert vals==c["table10_age_values"], ("independent source table10 mismatch",key,vals,c["table10_age_values"])
            summed=sum(vals)
            assert summed==c["table10_display_sum"],("reported summed mismatch",key)
            direct=c["table11_direct"]
            assert isinstance(direct,int)
            delta=summed-direct
            assert delta==c["delta_thousands"], ("crosswalk delta mismatch",key)
            if g=="000":assert delta==0,("all-age direct mismatch",key,delta)
            cross_stats["compared"]+=1
            cross_stats["table10_source_matches"]+=1
            if g=="000":cross_stats["all_age_direct_matches"]+=1
            else:
                cross_stats["broad_rounded_band_compared"]+=1
                cross_stats["rounded_band_different"]+=int(delta!=0)
            cross_diff[f"{y}:{delta}"]+=1
            rows[key]={"year":y,"area_code":a,"sex_code":sex,"group_code":g,
                       "table10_original_age_values":vals,"table10_published_bin_sum":summed,
                       "table11_direct_published_thousand":direct,"difference_thousand":delta,
                       "interpretation":"different published rounding routes; do not substitute sum for direct Table11"}
    assert len(rows)==1692
    assert cross_stats["all_age_direct_matches"]==282
    assert cross_stats["broad_rounded_band_compared"]==1410
    assert cross_stats["rounded_band_different"]==590
    assert baseline["checks"]["crosswalkCoordinates"]==len(rows)
    assert baseline["checks"]["ageBandAdditiveDifferent"]==cross_stats["rounded_band_different"]
    assert sex_absmax<=5 and age_absmax<=30,("unexpected rounded total differences",sex_absmax,age_absmax)
    PER_CROSSWALK.parent.mkdir(parents=True,exist_ok=True)
    with PER_CROSSWALK.open("w",encoding="utf-8") as f:
        for key in sorted(rows):
            f.write(json.dumps(rows[key],ensure_ascii=False,separators=(",",":"))+"\n")
    loaded={}
    with PER_CROSSWALK.open(encoding="utf-8") as f:
        for line in f:
            z=json.loads(line)
            key=(z["year"],z["area_code"],z["sex_code"],z["group_code"])
            assert key not in loaded
            loaded[key]=z
    assert loaded==rows
    record={
        "audit_id":"R458","recorded_at_jst":started,"scope":"A05-2 total population published thousand persons only",
        "source_from_r457":str(PANEL.relative_to(ROOT)),
        "source_sha256":sha256(PANEL),
        "source_r457_audit":str(PANEL_RECEIPT.relative_to(ROOT)),
        "source_r264_crosswalk":str(CROSSWALK.relative_to(ROOT)),
        "independent_crosswalk":str(PER_CROSSWALK.relative_to(ROOT)),
        "independent_crosswalk_sha256":sha256(PER_CROSSWALK),
        "source_original_total_cells":len(panel),"yearly_cells":dict(sorted(years.items())),
        "sex_age_coordinate_completeness":len(columns),
        "prefecture_year_sex_sets":len(populations),
        "original_workbooks":dict(original_paths),
        "sex_split_deltas_thousand":dict(sorted(sex_deltas.items())),
        "sum_five_year_to_total_deltas_thousand":dict(sorted(age_deltas.items())),
        "sex_split_max_absolute_thousand":sex_absmax,
        "sum_five_year_max_absolute_thousand":age_absmax,
        "rounding_examples":examples,
        "official_direct_crosswalk_checks":dict(cross_stats),
        "official_direct_delta_histogram":dict(cross_diff),
        "all_age_differences":0,
        "band_differences":cross_stats["rounded_band_different"],
        "source_validation":"PASS_SOURCE_PANEL_AND_TABLE10_AGAINST_ARCHIVED_R264_TABLE11",
        "formal_item_qa":"HOLD","formal_adoption":"NOT_ADOPTED",
        "limitations":[
            "Five official archived XLSX sources already verified by R457; this checks independent parsing and pre-existing official Table11 comparisons, not a fresh download.",
            "Table11 broad-age values are independently published and directly archived in R264, but upstream Table11 physical XLSX independent byte verification is not certified here.",
            "Source sheet cell values are rounded to thousands: adding male and female or five-year bins can differ from directly rounded totals.",
            "Never replace direct Table11 published broad-age totals with sums of rounded Table10 five-year values.",
            "Only 47 prefectures (not national total), total population (not Japanese population), annual October 1 values, no daily population denominators.",
            "2017-2019 bridged census revisions vs 2020 pivot vs 2021-2024 estimates remain separate publication vintages.",
            "No formal QA elevation or impact/causal analysis."
        ]
    }
    OUT.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":record["source_validation"],
                      "source_coordinates":len(panel),"table10_against_table11":cross_stats["compared"],
                      "table11_broad_rounded_differences":record["band_differences"],
                      "sex_max":sex_absmax,"age_max":age_absmax,
                      "audit_sha":sha256(OUT),"cross_sha":sha256(PER_CROSSWALK),
                      "recorded_at_jst":started},ensure_ascii=False))

if __name__=="__main__":
    main()
