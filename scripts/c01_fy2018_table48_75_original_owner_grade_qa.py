#!/usr/bin/env python3
"""C01 2018 source-only arithmetic of e-Stat table48 and table75, no adoption.

Verify archived original SHA256 bytes and the recorded source-cell preview
against ZIP/XML originals before arithmetic. Do not treat school-only counts as
absence-survey denominators: compulsory and secondary stages remain incomplete.
"""
import csv, hashlib, io, json, re, zipfile, xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
REG=json.loads((M/"c01_fy2017_2018_school_basic_four_official_source_identity_audit_20261201.json").read_text(encoding="utf-8").removesuffix("\\n"))
OUT=M/"c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2018_TABLE48_75_SOURCE_OWNER_GRADE_QA_20261201.md"
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
errors=[];checks=0;records=[];denominator=[]
def test(ok,desc):
    global checks
    checks+=1
    if not ok:errors.append(desc)
def num(c,k,where):
    s=c.get(k)
    test(s is not None and str(s).isdecimal(),where+":"+k+" missing nonnegative integer")
    return int(s) if s is not None and str(s).isdecimal() else None
def parse_first10(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        test(z.testzip() is None,"XLSX ZIP archive integrity")
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[v.get("name") for v in book.findall(NS+"sheets/"+NS+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in si.iter(NS+"t")) for si in root.findall(NS+"si")]
        result=[]
        for idx,name in enumerate(names,1):
            root=ET.fromstring(z.read(f"xl/worksheets/sheet{idx}.xml"))
            cells={}
            for c in root.iter(NS+"c"):
                a=c.get("r","")
                hit=re.search(r"\d+$",a)
                if not hit or int(hit.group())>10:continue
                v=c.find(NS+"v"); value=v.text if v is not None else None
                if c.get("t")=="inlineStr":value="".join(x.text or "" for x in c.iter(NS+"t"))
                if c.get("t")=="s" and value is not None:value=shared[int(value)]
                if value is not None:cells[a]=str(value)[:200]
            result.append({"sheet":name,"first10":cells})
        return result
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    published={(int(r["fiscal_year"]),r["school_type"],r["school_ownership"]):int(r["enrolled_original_headcount"]) for r in csv.DictReader(f)}
for item in REG["entries"]:
    if item["fiscal_year"]!=2018 or item["school"] not in ("elementary","junior_high"):continue
    school=item["school"];table=item["table_number"]
    test(item["status"].startswith("ORIGINAL_XLSX_VERIFIED"),school+": original status not verified")
    path=ROOT/item["archive_path"]
    test(path.is_file(),school+": source missing")
    if not path.is_file():continue
    blob=path.read_bytes()
    test(hashlib.sha256(blob).hexdigest()==item["original_sha256"],school+": SHA256 mismatch")
    sheetdata=parse_first10(blob)
    test(sheetdata==item["first10_sheets"],school+": source cells disagree with archived preview")
    owners=("all","national","public","private") if school=="elementary" else ("all","national","private")
    test(len(sheetdata)==len(owners),school+": unexpected source worksheet count")
    totals={}; male={};female={};grades={}
    pairs=[("I","J"),("K","L"),("M","N"),("O","P"),("Q","R"),("S","T")] if school=="elementary" else [("I","J"),("K","L"),("M","N")]
    for i,(sheet,owner) in enumerate(zip(sheetdata,owners),1):
        c=sheet["first10"];scope=f"{school}/{owner}";tag=f"{table}({len(owners)}-{i})"
        test(sheet["sheet"]==tag,scope+": wrong worksheet")
        test("30" in c.get("B9",""),scope+": FY2018 row9 label invalid")
        test("29" in c.get("B7",""),scope+": previous-year row7 invalid")
        n=num(c,"F9",scope);m=num(c,"G9",scope);f=num(c,"H9",scope)
        totals[owner]=n;male[owner]=m;female[owner]=f
        test(None not in (n,m,f) and n==m+f,scope+": sex totals mismatch")
        ps=[(num(c,a+"9",scope),num(c,b+"9",scope)) for a,b in pairs]
        if n is not None and all(None not in p for p in ps):
            test(sum(x+y for x,y in ps)==n,scope+": grade totals mismatch")
            test(sum(x for x,y in ps)==m and sum(y for x,y in ps)==f,scope+": grade-sex sum mismatch")
        grades[owner]=ps
        records.append({"school":school,"owner":owner,"source_sheet":sheet["sheet"],"F9":n,"G9":m,"H9":f,"grade_sex_pairs_row9":ps,"official_file_id":item["official_file_id"],"sha256":item["original_sha256"]})
    if school=="junior_high" and all(totals[o] is not None for o in owners):
        for collection,name in ((totals,"F9"),(male,"G9"),(female,"H9")):
            collection["public"]=collection["all"]-collection["national"]-collection["private"]
            test(collection["public"]>=0,school+": derived public "+name+" negative")
        for k in range(3):
            grades.setdefault("public",[])
            grades["public"].append(tuple(grades["all"][k][i]-grades["national"][k][i]-grades["private"][k][i] for i in (0,1)))
        test(sum(sum(z) for z in grades["public"])==totals["public"],school+": derived public grade mismatch")
        records.append({"school":school,"owner":"public","source_sheet":"DERIVED_ALL_MINUS_NATIONAL_MINUS_PRIVATE","F9":totals["public"],"G9":male["public"],"H9":female["public"],"grade_sex_pairs_row9":grades["public"],"official_file_id":item["official_file_id"],"sha256":item["original_sha256"]})
    if school=="elementary":
        for collection,name in ((totals,"F9"),(male,"G9"),(female,"H9")):
            test(collection["all"]==sum(collection[o] for o in ("national","public","private")),school+": owner total "+name+" mismatch")
    for owner in ("all","national","public","private"):
        src=totals.get(owner);p=published[(2018,school,owner)]
        missing=p-src if src is not None else None
        test(missing is None or missing>=0,school+"/"+owner+": original published less than school-only source")
        denominator.append({"school":school,"owner":owner,"published_C01_enrollment":p,"school_only_source_F9":src,
                            "missing_stage_components_needed":missing,"stage_reconciled":False,
                            "status":"HOLD_COMPULSORY_EARLY_OR_LATE_AND_SECONDARY_EARLY_STAGE_NOT_FULLY_VERIFIED"})
test(len(records)==8 and len(denominator)==8,"Expected 8 owner rows")
out={"schema":"c01_fy2018_table48_75_direct_source_arithmetic_v1","recorded_at_jst":NOW,
     "source_books":2,"owner_source_records":records,"published_comparison_not_adopted":denominator,
     "checks_total":checks,"errors":errors,"passed":not errors,
     "coverage_gate":"30_OF_64_UNCHANGED","no_rate_calculation":True,
     "analysis_status":"HOLD_DEFINITIONS_AND_STAGE_SOURCE_CROSSWALK"}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01・2018年度学校基本調査 表48・75 原セル算術監査","",
       "記録日時（日本時間）："+NOW,"",
       f"原本2件、設置者8行、検査{checks}件、エラー{len(errors)}件。","",
       "| 学校 | 設置者 | 学校単独F9 | C01原公表在籍 | 未照合課程分 |",
       "|---|---|---:|---:|---:|"]
for q in denominator:
    lines.append(f"| {q['school']} | {q['owner']} | {q['school_only_source_F9']:,} | {q['published_C01_enrollment']:,} | {q['missing_stage_components_needed']:,} |")
lines+=["","学校単独人数は義務教育学校（前期/後期）と中等教育学校前期の人数を含まないため、差分は算術上の必要量であり独立原本照合を意味しない。",
        "中学校表75は全国・国立・私立の3シートで、公立は差から算出した非直接セル。",
        "2017～2024年度の在籍分母64区分のうち30区分照合済み、34区分HOLDを維持。",
        "2020～2022年度の欠席判定基準差および基準日整合性が未解決のため、率や因果推定に採用しない。",
        "監査JSON: "+str(OUT.relative_to(ROOT))]
if errors:lines+=["","不一致:"]+["- "+x for x in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"checks":checks,"errors":errors,"source_records":len(records),"no_gate_promotion":True},ensure_ascii=False))
if errors:raise SystemExit("C01 source arithmetic did not pass")
