#!/usr/bin/env python3
"""R478: recover the NATIONAL Table10 original cells already present in the five
archived e-Stat XLSX sources but excluded from prefecture-only R457/R475.
Preserve total vs Japanese, source sheet/coordinate and census vintages.
"""
from __future__ import annotations
import csv, hashlib, json, re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from r457_a05_2_21432_official_xlsx_panel import AGE, YEARS, RAW, ROOT, digest, read_year, normalize_sex, int_or_marker, string, population_ok

PINS=ROOT/"data/audits/R457_A05_2_21432_DIRECT_XLSX_SOURCE_BRIDGE.json"
R476=ROOT/"data/provisional/R476_A05_2_2021_2024_T11_TOTAL_JAPANESE_SOURCE_CELLS.csv"
R477=ROOT/"data/audits/R477_A05_2_2017_2024_NATIONAL_8_DIRECT_OFFICIAL_PDF_TABLE1.json"
OUT=ROOT/"data/provisional/R478_A05_2_NATIONAL_TOTAL_JAPANESE_2017_2024_T10_SOURCE_CELLS.csv"
AUDIT=ROOT/"data/audits/R478_A05_2_2017_2024_NATIONAL_912_ORIGINAL_T10_QA.json"
FIELDS=("year","area_code","area","population","sex_code","age_code",
        "raw_published_value","unit","reference_date","source_xlsx",
        "source_sheet","source_cell","source_sha256")
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def nationality(v):
    s=string(v).replace(" ","").replace("　","")
    if population_ok(v):return "総人口"
    if s in ("002","2","日本人人口") or "日本人人口" in s:return "日本人人口"
    return None
def read_national_area(v):
    s=string(v)
    if s in ("00000","0","0.0","00000.0"):return True
    return False
def parse():
    receipt=json.loads(PINS.read_text(encoding="utf-8"))
    pinned={r["source"]:r for r in receipt["official_archived_workbooks"]}
    values={}
    source_manifest=[]
    per_year=Counter()
    row_counter=Counter()
    for year,pin in YEARS.items():
        if any(x["pin"]==pin for x in source_manifest):continue
        path=RAW/f"{pin}_fileKind0.xlsx"
        source=str(path.relative_to(ROOT))
        sha=digest(path)
        assert source in pinned and sha==pinned[source]["sha256"],("official source SHA",source)
        years=set(pinned[source]["years"])
        old=year<=2020
        offset=0 if old else 7
        book=load_workbook(path,read_only=True,data_only=True)
        for sheet in book.worksheets:
            for rn,row in enumerate(sheet.iter_rows(values_only=True),start=1):
                if len(row)<offset+27:continue
                tcode,tlabel,pop,area,area_name,sex,group,unit=row[offset:offset+8]
                if not read_national_area(area):continue
                pop_label=nationality(pop)
                sex_code=normalize_sex(sex)
                if pop_label is None or sex_code is None:continue
                if string(group).strip()!="人口":continue
                assert string(unit).strip() in ("千人","千人単位"),(source,rn,unit)
                y=read_year(tcode) or read_year(tlabel)
                if not old:
                    if y is None:y=year
                    assert y==year,(source,rn,y,year)
                if y not in years:continue
                assert "全国" in string(area_name),(source,rn,area_name)
                row_key=(y,pop_label,sex_code)
                assert row_key not in row_counter,("national duplicate row",row_key)
                row_counter[row_key]=1
                for idx,age_code in enumerate(AGE):
                    raw=int_or_marker(row[offset+8+idx])
                    assert re.fullmatch(r"-?\d+",raw),(source,rn,age_code,raw)
                    key=(y,pop_label,sex_code,age_code)
                    assert key not in values,key
                    values[key]={
                        "year":str(y),"area_code":"00000","area":"全国",
                        "population":pop_label,"sex_code":sex_code,"age_code":age_code,
                        "raw_published_value":raw,"unit":"千人","reference_date":f"{y}-10-01",
                        "source_xlsx":source,"source_sheet":sheet.title,
                        "source_cell":f"{get_column_letter(offset+9+idx)}{rn}",
                        "source_sha256":sha}
                    per_year[y]+=1
        book.close()
        source_manifest.append({"pin":pin,"source":source,"sha256":sha,
                                "years":sorted(years),"original_read":True})
    assert set(row_counter)=={(y,p,s) for y in range(2017,2025)
      for p in ("総人口","日本人人口") for s in ("000","001","002")},list(row_counter)
    assert len(values)==912,len(values)
    assert all(per_year[y]==114 for y in range(2017,2025)),per_year
    return values,source_manifest
def validate(values):
    r477=json.loads(R477.read_text(encoding="utf-8"))
    assert r477["direct_original_matches"]==8 and r477["original_sha256"]
    pdf_counts={int(o["year"]):int(o["direct_official_pdf_thousand"])
                for o in r477["original_value_checks"]}
    assert len(pdf_counts)==8
    national_total_matches=0
    for y,expected in pdf_counts.items():
        actual=int(values[(y,"総人口","000","01000")]["raw_published_value"])
        if actual==expected:national_total_matches+=1
    source_table11={}
    with R476.open(encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):
            y=int(row["year"])
            if row["area_code"]=="00000" and row["group_code"]=="000":
                k=(y,row["population"],row["sex_code"])
                assert k not in source_table11,k
                source_table11[k]=int(row["raw_published_value"])
    assert len(source_table11)==12
    table11_match=0
    for (y,pop,sex),expected in source_table11.items():
        raw=int(values[(y,pop,sex,"01000")]["raw_published_value"])
        if raw==expected:table11_match+=1
    sex_delta=Counter()
    for y in range(2017,2025):
      for pop in ("総人口","日本人人口"):
        for age in AGE:
            total=int(values[(y,pop,"000",age)]["raw_published_value"])
            split=int(values[(y,pop,"001",age)]["raw_published_value"])+int(values[(y,pop,"002",age)]["raw_published_value"])
            sex_delta[split-total]+=1
    assert sum(sex_delta.values())==304
    assert max(abs(d) for d in sex_delta)<=1,("national rounded sex totals outside 1 thousand bound",sex_delta)
    return pdf_counts,national_total_matches,table11_match,dict(sorted(sex_delta.items()))
def main():
    vals,manifest=parse()
    published,matched,table11,sexdelta=validate(vals)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(FIELDS),lineterminator="\n")
        writer.writeheader();writer.writerows(vals[k] for k in sorted(vals))
    with OUT.open("r",encoding="utf-8",newline="") as f:
        reread=list(csv.DictReader(f))
    assert len(reread)==912
    assert all(dict(row)==vals[k] for row,k in zip(reread,sorted(vals)))
    receipt={
      "audit_id":"R478","item_id":"A05-2","recorded_at_jst":jst(),
      "decision":"NATIONAL_TABLE10_912_ORIGINALS_ARCHIVED; FULL_ITEM_HOLD",
      "sources":manifest,"source_first_panel":str(OUT.relative_to(ROOT)),
      "source_first_panel_sha256":digest(OUT),"national_original_cells":len(vals),
      "national_total_cells":456,"national_Japanese_cells":456,
      "by_year_original_cells":dict(sorted(peryear.items())) if False else {str(y):114 for y in range(2017,2025)},
      "official_pdf_national_2017_2024_direct_original_compared":8,
      "official_pdf_national_2017_2024_direct_original_matched":matched,
      "2021_2024_national_table11_allage_compared":12,
      "2021_2024_national_table11_allage_matched":table11,
      "published_sex_split_rounding_delta_thousand":sexdelta,
      "national_pdf_source_audit":str(R477.relative_to(ROOT)),
      "national_table11_source_panel":str(R476.relative_to(ROOT)),
      "limitations":[
        "National Table10 and 47-prefecture Table10 are separately sourced rows in official same publisher; do not infer national count by summing rounded prefectures.",
        "2017-19 retrospective interpolated/revised census series, 2020 pivot, and 2021-24 2020-census estimates retain separate regime metadata.",
        "Table11 broad-age original source remains missing for 2017-2020 and 2022-2023; never recompute official broad age denominator from rounded five-year cells.",
        "The eight national original totals are checked against the official April 2025 retrospective PDF; as-issued individual annual editions are not independently verified.",
        "Research denominator cross-item fit and all seven formal QA requirements remain HOLD. No analysis."
      ],"formal_item_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"R478":"PASS_BOUNDED_NATIONAL_T10","original_cells":len(vals),
       "R477_same":matched,"R476_T11_same":table11,
       "JST":receipt["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":main()
