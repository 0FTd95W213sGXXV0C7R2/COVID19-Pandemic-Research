#!/usr/bin/env python3
"""R476: direct source-cell audit of 2021 and 2024 official Table11 XLSX.

Uses previously archived publisher workbooks. Table11 has one
(geography,population) row and 18 sex-by-broad-age value columns. It also
contains the NATIONAL row, which must not be inferred from prefecture sums.
Never force rounded group totals to add or alter formal QA.
"""
from __future__ import annotations
import csv, hashlib, json, re, unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

ROOT=Path(__file__).resolve().parents[2]
SOURCES={2021:"000032191052",2024:"000040268919"}
JAPANESE=ROOT/"data/provisional/R475_A05_2_JAPANESE_47PREF_2017_2024_T10_21432.csv"
T11_API=ROOT/"data/audits/R264_A05_2_2021_2024_T10_T11_1692_CROSSWALK.jsonl"
NATIONAL=ROOT/"data/processed/demography/national_population_2017_2024.csv"
JAPANESE_2024=ROOT/"data/curated/public_source_transcriptions/h01_statjp_2024_japanese_population_0_4_100plus_and_allage_14_rounded_cells_20261203.csv"
OUT=ROOT/"data/provisional/R476_A05_2_2021_2024_T11_TOTAL_JAPANESE_SOURCE_CELLS.csv"
AUDIT=ROOT/"data/audits/R476_A05_2_2021_2024_T11_DIRECT_XLSX_JAPANESE_TOTAL_QA.json"
FIELDS=("year","area_code","area","sex_code","group_code","group_label",
        "population","raw_published_value","unit","reference_date","source_xlsx",
        "source_sheet","source_cell","source_sha256")
GROUPS={"000":"総数","008":"15歳未満","002":"15～64歳","003":"65歳以上",
        "006":"65～74歳","007":"75歳以上"}
def stamp():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()
def norm(v):
    s=unicodedata.normalize("NFKC",str(v if v is not None else ""))
    return re.sub(r"\s+","",s).replace("〜","~").replace("～","~").replace("−","-")
def sex(v):
    return {"男女計":"000","男女":"000","男":"001","女":"002",
            "男性":"001","女性":"002"}.get(norm(v))
def code_area(v):
    s=norm(v)
    if re.fullmatch(r"\d{1,5}(?:\.0)?",s):
        n=int(float(s))
        if n==0 or (n%1000==0 and 1000<=n<=47000):return f"{n:05d}"
    return None
def population(v):
    s=norm(v)
    if s=="総人口":return "総人口"
    if s=="日本人人口":return "日本人人口"
    return None
def age(v):
    s=norm(v).replace("歳","")
    return {"総数":"000","15未満":"008","0~14":"008","0-14":"008",
            "15~64":"002","15-64":"002","65以上":"003",
            "65~74":"006","65-74":"006","75以上":"007"}.get(s)
def number(v):
    if isinstance(v,bool):return None
    if isinstance(v,int):return str(v)
    if isinstance(v,float) and v.is_integer():return str(int(v))
    s=norm(v).replace(",","")
    return s if re.fullmatch(r"-?\d+",s) else None
def header(sheet):
    rows=list(sheet.iter_rows(max_row=24,values_only=True))
    for ridx in range(1,len(rows)):
        this=rows[ridx];prior=rows[ridx-1]
        if "都道府県コード" not in this or "人口区分" not in this or "単位" not in this:
            continue
        base={norm(v):i for i,v in enumerate(this) if v is not None}
        if not all(k in base for k in ("時点","人口区分","都道府県コード","地域","単位")):
            continue
        measures={}
        for idx,v in enumerate(this):
            g=age(v)
            sx=sex(prior[idx]) if idx<len(prior) else None
            if g is None or sx is None:continue
            pair=(sx,g)
            assert pair not in measures,("duplicate sex-age header",sheet.title,pair,idx)
            measures[pair]=idx
        expected={(s,g) for s in ("000","001","002") for g in GROUPS}
        if set(measures)==expected:
            return ridx+1,base,measures
    preview=[]
    for rn,row in enumerate(rows[:12],1):
        preview.append({"row":rn,"values":[[i+1,str(v)[:55]] for i,v in enumerate(row) if v is not None][:34]})
    raise ValueError("Publisher Table11 has an unrecognized 2-level header: "+json.dumps(preview,ensure_ascii=False))
def baselines():
    table10_jp={}
    with JAPANESE.open(encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            year=int(r["year"])
            if year not in SOURCES or r["age_code"]!="01000":continue
            k=(year,r["prefecture_code"],r["sex_code"])
            assert k not in table10_jp,k
            table10_jp[k]=int(r["raw_published_value"])
    assert len(table10_jp)==282,len(table10_jp)
    table11_api={}
    with T11_API.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():continue
            r=json.loads(line)
            k=(int(r["year"]),r["area_code"],r["sex_code"],r["group_code"])
            assert k not in table11_api,k
            table11_api[k]=int(r["table11_direct"])
    assert len(table11_api)==1692,len(table11_api)
    national={}
    with NATIONAL.open(encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            if int(r["year"]) in SOURCES:
                national[int(r["year"])]=int(r["population_thousands"])
    assert set(national)==set(SOURCES)
    jp2024=[]
    with JAPANESE_2024.open(encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            if r["age_group"]=="ALL_AGES":
                jp2024.append(int(r["published_both_sexes_thousand_persons"]))
    assert len(jp2024)==2 and len(set(jp2024))==1
    return table10_jp,table11_api,national,jp2024[0]
def run():
    jp,table11_api,national,jp2024=baselines()
    originals={}
    receipts=[]
    discovered={}
    for year,stat_id in SOURCES.items():
        path=ROOT/f"data/raw/a05/estat/{stat_id}_fileKind0.xlsx"
        assert path.exists(),path
        digest=sha256(path)
        wb=load_workbook(path,read_only=True,data_only=True)
        found=[]
        for sheet in wb.worksheets:
            try:found.append((sheet,header(sheet)))
            except ValueError:continue
        assert len(found)==1,(path.name,wb.sheetnames)
        sheet,(header_row,base,measures)=found[0]
        seen_rows=set()
        row_count=Counter()
        for rn,vals in enumerate(sheet.iter_rows(min_row=header_row+1,values_only=True),start=header_row+1):
            if not vals or len(vals)<=max([*base.values(),*measures.values()]):continue
            area=code_area(vals[base["都道府県コード"]])
            if area is None:continue
            pop=population(vals[base["人口区分"]])
            if pop is None:continue
            date=norm(vals[base["時点"]])
            assert str(year) in date,(path.name,rn,date)
            assert norm(vals[base["単位"]]) in ("千人","千人単位"),(path.name,rn,"unit")
            key=(year,area,pop)
            assert key not in seen_rows,("duplicate area/pop row",key)
            seen_rows.add(key)
            row_count[pop]+=1
            for (sx,g),idx in measures.items():
                raw=number(vals[idx])
                assert raw is not None,("non-numeric source value",path.name,rn,sx,g,vals[idx])
                k=(year,area,sx,g,pop)
                assert k not in originals,k
                originals[k]={
                    "year":str(year),"area_code":area,"area":str(vals[base["地域"]]).strip(),
                    "sex_code":sx,"group_code":g,"group_label":GROUPS[g],
                    "population":pop,"raw_published_value":raw,"unit":"千人",
                    "reference_date":f"{year}-10-01",
                    "source_xlsx":str(path.relative_to(ROOT)),
                    "source_sheet":sheet.title,
                    "source_cell":f"{get_column_letter(idx+1)}{rn}",
                    "source_sha256":digest}
        wb.close()
        assert row_count=={"総人口":48,"日本人人口":48},(path.name,row_count)
        receipts.append({"year":year,"source":str(path.relative_to(ROOT)),
                        "official_download_url":f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={stat_id}&fileKind=0",
                        "sha256":digest,"sheet":sheet.title,
                        "rows":dict(row_count),"cells":1728})
        discovered[str(year)]={"header_row":header_row,
            "base_columns":{k:get_column_letter(v+1) for k,v in base.items()},
            "measure_columns":{f"{sex}-{group}":get_column_letter(idx+1) for (sex,group),idx in measures.items()}}
    assert len(originals)==3456,len(originals)
    expected={(year,area,sx,g,pop)
      for year in SOURCES for area in (["00000"]+[f"{i*1000:05d}" for i in range(1,48)])
      for sx in ("000","001","002") for g in GROUPS for pop in ("総人口","日本人人口")}
    assert set(originals)==expected,("missing",list(expected-set(originals))[:12],"extra",list(set(originals)-expected)[:12])
    total_same=0
    jp_same=0
    nat_same=0
    differences=[]
    for (year,area,sx,g,pop),v in originals.items():
        n=int(v["raw_published_value"])
        if area!="00000" and pop=="総人口":
            k=(year,area,sx,g)
            assert k in table11_api,k
            if n==table11_api[k]:total_same+=1
            elif len(differences)<30:differences.append({"source":"R264_API_T11","key":list(k),"excel":n,"archived_api":table11_api[k]})
        if area!="00000" and pop=="日本人人口" and g=="000":
            k=(year,area,sx)
            assert k in jp,k
            if n==jp[k]:jp_same+=1
            elif len(differences)<30:differences.append({"source":"R475_T10_Japanese","key":list(k),"table11":n,"table10":jp[k]})
        if area=="00000" and pop=="総人口" and sx=="000" and g=="000":
            if n==national[year]:nat_same+=1
            elif len(differences)<30:differences.append({"source":"national_2017_2024_candidate","year":year,"table11":n,"candidate":national[year]})
        if area=="00000" and pop=="日本人人口" and sx=="000" and g=="000" and year==2024:
            if n!=jp2024 and len(differences)<30:
                differences.append({"source":"2024_publisher_Japanese_population","table11":n,"previous_publisher_transcription":jp2024})
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(FIELDS),lineterminator="\n")
        w.writeheader();w.writerows(originals[k] for k in sorted(originals))
    with OUT.open("r",encoding="utf-8",newline="") as f:
        saved=list(csv.DictReader(f))
    assert len(saved)==len(originals)
    assert all(dict(row)==originals[k] for row,k in zip(saved,sorted(originals)))
    results={
        "audit_id":"R476","item_id":"A05-2","recorded_at_jst":stamp(),
        "decision":"TABLE11_2021_2024_FIRST_PARTY_NATIONAL_AND_PREFECTURAL_TOTAL_JAPANESE_SOURCE_SAVED; RESEARCH_ITEM_HOLD",
        "official_archived_sources":receipts,
        "two_level_source_headers":discovered,
        "candidate_file":str(OUT.relative_to(ROOT)),"candidate_sha256":sha256(OUT),
        "source_cells":3456,"total_population_cells":1728,"Japanese_population_cells":1728,
        "national_original_cells":72,"prefecture_original_cells":3384,
        "2021_2024_prefecture_total_vs_R264_API_compared":1692,
        "2021_2024_prefecture_total_vs_R264_API_matched":total_same,
        "2021_2024_prefecture_Japanese_allage_vs_R475_T10_compared":282,
        "2021_2024_prefecture_Japanese_allage_vs_R475_T10_matched":jp_same,
        "2021_2024_national_total_direct_vs_existing_annual_compared":2,
        "2021_2024_national_total_direct_vs_existing_annual_matched":nat_same,
        "2021_national_total_official_thousand":int(originals[(2021,"00000","000","000","総人口")]["raw_published_value"]),
        "2024_national_total_official_thousand":int(originals[(2024,"00000","000","000","総人口")]["raw_published_value"]),
        "2021_national_Japanese_official_thousand":int(originals[(2021,"00000","000","000","日本人人口")]["raw_published_value"]),
        "2024_national_Japanese_official_thousand":int(originals[(2024,"00000","000","000","日本人人口")]["raw_published_value"]),
        "2024_national_Japanese_previous_published_transcription_thousand":jp2024,
        "bounded_original_differences":differences,
        "R264_crosswalk_sha256":sha256(T11_API),
        "R475_japanese_panel_sha256":sha256(JAPANESE),
        "national_annual_candidate_sha256":sha256(NATIONAL),
        "limitations":[
          "Direct Table11 XLSX source verified only for years 2021 and 2024; do not claim remaining six years.",
          "Published rounded thousand-person direct age bands cannot be rebuilt by summing independently rounded Table10 age bins.",
          "No independent verification yet of national Japanese broad-age original Table11 for 2017-20, 2022-23.",
          "Full longitudinal census revision regime and research denominator usage remain unverified.",
          "No interpolation, invented coordinates, study analysis, official QA promotion or reinterpretation of population vintages."
        ],"formal_item_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"R476":"SAVED","all_cells":len(originals),
        "2021_2024_national_total":nat_same,"api_t11_matches":total_same,
        "Japanese_T10_same":jp_same,"differences":len(differences),
        "JST":results["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":run()
