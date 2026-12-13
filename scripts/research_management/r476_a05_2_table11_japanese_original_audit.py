#!/usr/bin/env python3
"""R476: independently parse pre-archived official Table 11 XLSX for 2021/2024.

No re-download, inferred denominators, interpolation, or formal QA promotion.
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
OUT=ROOT/"data/provisional/R476_A05_2_2021_2024_T11_TOTAL_JAPANESE_SOURCE_CELLS.csv"
AUDIT=ROOT/"data/audits/R476_A05_2_2021_2024_T11_DIRECT_XLSX_JAPANESE_TOTAL_QA.json"
FIELDS=("year","prefecture_code","prefecture","sex_code","group_code","group_label",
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
def clean(v):
    s=unicodedata.normalize("NFKC",str(v if v is not None else ""))
    return re.sub(r"\s+","",s).replace("〜","~").replace("～","~").replace("−","-").replace("ー","-")
def sex(v):
    s=clean(v)
    return {"男女計":"000","男女":"000","総数":"000","男":"001","女":"002",
            "男性":"001","女性":"002","000":"000","001":"001","002":"002"}.get(s)
def pref(v):
    s=clean(v)
    if re.fullmatch(r"\d{1,5}(?:\.0)?",s):
        n=int(float(s))
        if n%1000==0 and 1000<=n<=47000:return f"{n:05d}"
    return None
def pop(v):
    s=clean(v)
    if s in ("総人口","001","1") or "総人口" in s:return "総人口"
    if s in ("日本人人口","002","2") or "日本人人口" in s:return "日本人人口"
    return None
def age(v):
    s=clean(v).replace("歳","").replace("以上","以上").replace("未満","未満")
    if s in ("総数","総人口","合計"):return "000"
    if s in ("15未満","0~14","0-14","0~14才"):return "008"
    if s in ("15~64","15-64"):return "002"
    if s in ("65以上",):return "003"
    if s in ("65~74","65-74"):return "006"
    if s in ("75以上",):return "007"
    return None
def numeric(v):
    if isinstance(v,bool):return None
    if isinstance(v,int):return str(v)
    if isinstance(v,float) and v.is_integer():return str(int(v))
    s=clean(v).replace(",","")
    return s if re.fullmatch(r"-?\d+",s) else None
def find_header(sheet):
    for line,row in enumerate(sheet.iter_rows(max_row=20,values_only=True),start=1):
        vals=list(row)
        columns={}
        for idx,v in enumerate(vals):
            g=age(v)
            if g:
                if g in columns:
                    # Some header rows can repeat age labels for separate sections;
                    # only accept a single coherent unique mapping.
                    columns[g]=-1
                else:columns[g]=idx
        names={clean(v):idx for idx,v in enumerate(vals) if v is not None}
        if set(GROUPS).issubset(columns) and all(i>=0 for i in columns.values()):
            if "都道府県コード" in names and "性別" in names and "人口区分" in names:
                return line,names,columns
    preview=[]
    for rn, vals in enumerate(sheet.iter_rows(max_row=20, values_only=True), start=1):
        preview.append({"row":rn,"nonempty":[[i+1,str(v)[:70]] for i,v in enumerate(vals) if v is not None][:40]})
    raise ValueError(f"Cannot find unique Table11 header in {sheet.title}; first 20 rows: {json.dumps(preview,ensure_ascii=False)}")
def check_baseline():
    j={}
    with JAPANESE.open(encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            if int(r["year"]) not in SOURCES or r["age_code"]!="01000":continue
            k=(int(r["year"]),r["prefecture_code"],r["sex_code"])
            assert k not in j,k
            j[k]=int(r["raw_published_value"])
    assert len(j)==282,len(j)
    t={}
    with T11_API.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():continue
            r=json.loads(line)
            k=(int(r["year"]),r["area_code"],r["sex_code"],r["group_code"])
            assert k not in t,k
            t[k]=int(r["table11_direct"])
    assert len(t)==1692,len(t)
    return j,t
def main():
    j,t=check_baseline()
    derived={}
    files=[]
    header_info={}
    for year,pin in SOURCES.items():
        p=ROOT/f"data/raw/a05/estat/{pin}_fileKind0.xlsx"
        assert p.exists(),p
        digest=sha256(p)
        wb=load_workbook(p,read_only=True,data_only=True)
        # Explicitly reject competing sheets to prevent accidental double count.
        headers=[]
        header_errors=[]
        for s in wb.worksheets:
            try:headers.append((s,find_header(s)))
            except ValueError as err:header_errors.append(str(err))
        assert len(headers)==1,(p.name,wb.sheetnames,len(headers),header_errors)
        sheet,(header,cols,groups)=headers[0]
        header_info[year]={"sheet":sheet.title,"row":header,
                           "groups":{c:get_column_letter(n+1) for c,n in groups.items()}}
        required={x:cols[x] for x in ("人口区分","都道府県コード","地域","性別","単位")}
        if "時点" in cols: required["時点"]=cols["時点"]
        rows=Counter()
        skip=Counter()
        for rn,values in enumerate(sheet.iter_rows(min_row=header+1,values_only=True),start=header+1):
            if not values or len(values)<=max([*groups.values(),*required.values()]):continue
            area=pref(values[required["都道府県コード"]])
            if area is None:continue
            sx=sex(values[required["性別"]])
            if sx is None:
                skip["unknown_sex"]+=1
                continue
            population=pop(values[required["人口区分"]])
            if population is None:
                skip["other_population"]+=1
                continue
            unit=clean(values[required["単位"]])
            assert unit in ("千人","千人単位"),(p.name,rn,unit)
            if "時点" in required:
                label=clean(values[required["時点"]])
                if re.search(r"20\d\d",label):
                    assert str(year) in label,(p.name,rn,label)
            rows[population]+=1
            for gc,idx in groups.items():
                raw=numeric(values[idx])
                assert raw is not None,(p.name,sheet.title,rn,gc,values[idx])
                k=(year,area,sx,gc,population)
                assert k not in derived,("duplicate",k)
                derived[k]={
                    "year":str(year),"prefecture_code":area,
                    "prefecture":str(values[required["地域"]]).strip(),
                    "sex_code":sx,"group_code":gc,"group_label":GROUPS[gc],
                    "population":population,"raw_published_value":raw,
                    "unit":"千人","reference_date":f"{year}-10-01",
                    "source_xlsx":str(p.relative_to(ROOT)),
                    "source_sheet":sheet.title,
                    "source_cell":f"{get_column_letter(idx+1)}{rn}",
                    "source_sha256":digest}
        wb.close()
        files.append({"source":str(p.relative_to(ROOT)),"sha256":digest,
                      "year":year,"sheet":sheet.title,"header":header,
                      "population_rows":dict(rows),"other_rows":dict(skip)})
        assert rows["総人口"]==141 and rows["日本人人口"]==141,(p.name,rows,skip)
    assert len(derived)==3384,len(derived)
    mismatches=[]
    matched_api=0
    jp_allage=0
    for (year,area,sx,gc,population),record in derived.items():
        val=int(record["raw_published_value"])
        if population=="総人口":
            k=(year,area,sx,gc)
            assert k in t,k
            if val==t[k]: matched_api+=1
            else:
                if len(mismatches)<40:mismatches.append({"key":k,"official_excel":val,"archived_api":t[k]})
        if population=="日本人人口" and gc=="000":
            k=(year,area,sx)
            assert k in j,k
            if val==j[k]:jp_allage+=1
            else:
                if len(mismatches)<40:mismatches.append({"key":k,"source":"Japanese_all_age","official_excel":val,"table10":j[k]})
    # Never discard source cells just because two distinct publication vintages differ.
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with OUT.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(FIELDS),lineterminator="\n")
        w.writeheader();w.writerows(derived[k] for k in sorted(derived))
    with OUT.open("r",encoding="utf-8",newline="") as f:
        reread=list(csv.DictReader(f))
    assert len(reread)==len(derived)
    assert all(dict(row)==derived[k] for row,k in zip(reread,sorted(derived)))
    audit={
        "audit_id":"R476","item_id":"A05-2","recorded_at_jst":stamp(),
        "decision":"T11_TOTAL_AND_JAPANESE_ORIGINALS_SAVED; RESEARCH_ITEM_HOLD",
        "method":"two previously archived original e-Stat XLSX workbooks; first-party source cells with sheet/row/column; independent R264 API and R475 Table10 crosschecks",
        "official_source_files":files,"discovered_columns":header_info,
        "source_cells":len(derived),"by_year":{str(y):1692 for y in SOURCES},
        "total_population_cells":1692,"Japanese_population_cells":1692,
        "total_vs_archived_api_compared":1692,"total_vs_archived_api_matched":matched_api,
        "Japanese_allage_vs_table10_compared":282,
        "Japanese_allage_vs_table10_matched":jp_allage,
        "examples_of_version_or_source_differences":mismatches,
        "panel":str(OUT.relative_to(ROOT)),"panel_sha256":sha256(OUT),
        "R475_japanese_original_panel":str(JAPANESE.relative_to(ROOT)),
        "R475_panel_sha256":sha256(JAPANESE),
        "R264_archived_api_table11":str(T11_API.relative_to(ROOT)),
        "R264_crosswalk_sha256":sha256(T11_API),
        "limitations":[
            "Only 2021 and 2024 have archived original Table11 XLSX in this input set; no claim for 2017-20, 2022-23.",
            "Only 47 prefectures, no national published directly in these Table11 rows.",
            "Table11 published broad-age totals are not derived from rounded five-year Table10 bins.",
            "If distinct original-vs-API editions differ, preserve both; never silently change source values.",
            "Census revision boundaries, full research denominator requirements and national values unresolved."
        ],"formal_item_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"R476":"SOURCE_SAVED","rows":len(derived),
                      "api_matches":matched_api,"jp_allage_matches":jp_allage,
                      "audit_jst":audit["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":main()
