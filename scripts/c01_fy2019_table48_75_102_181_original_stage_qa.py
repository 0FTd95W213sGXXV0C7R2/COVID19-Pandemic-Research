#!/usr/bin/env python3
"""C01 FY2019 direct sources 48/75/102/181, original grade and owner audit.

The three new statInfIds have been identified from exact corresponding table
rows on e-Stat's official 2019 category pages (with cycle=0), not interpolated.
Only all/public elementary and junior-high owner-stage cases can be promoted:
national/private compulsory-school stages are not individually exposed by
the table102 two-sheet original. No statistical/causal analysis or rates.
"""
import csv,hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests

ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
OUT=M/"c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2019_TABLE48_75_102_181_DIRECT_SOURCE_QA_20261201.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
IDS={48:"000031893723",75:"000031893750",102:"000031893777"}
LEAVES={48:"000001135789",75:"000001135790",102:"000001135791"}
LABEL={48:"学年別児童数",75:"学年別生徒数",102:"学年別児童生徒数"}
SCHOOL={48:"elementary",75:"junior_high",102:"compulsory_education"}
BASE="https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&page=1&tclass1=000001135783&tclass2=000001135784&tclass3=000001135785&tclass4="
NS_OWNER={"all":0,"national":1,"public":2,"private":3}
checks=0;errors=[];originals=[];originals_by_table={};owner_data={}
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def numeric(c,ref,who):
    x=c.get(ref)
    check(x is not None and x.isdecimal(),f"{who}: expected numeric source {ref} {x!r}")
    return int(x) if x is not None and x.isdecimal() else None
def parse_xlsx(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None,"Official XLSX ZIP CRC")
        doc=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.get("name") for x in doc.findall(NS+"sheets/"+NS+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            r=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(v.text or "" for v in si.iter(NS+"t")) for si in r.findall(NS+"si")]
        data=[]
        for i,name in enumerate(names,1):
            sheet=ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            cells={}
            for el in sheet.iter(NS+"c"):
                addr=el.get("r","")
                m=re.search(r"\d+$",addr)
                if not m or int(m.group())>10:continue
                v=el.find(NS+"v")
                value=v.text if v is not None else None
                if el.get("t")=="inlineStr":
                    value="".join(t.text or "" for t in el.iter(NS+"t"))
                if el.get("t")=="s" and value is not None:
                    value=shared[int(value)]
                if value is not None:cells[addr]=str(value)
            data.append({"sheet":name,"cells":cells})
        return data
def verify_sheet(sh,table,owner,grade_count,scope):
    c=sh["cells"]; name=sh["sheet"]
    check(name.startswith(f"{table}("),scope+": original sheet number wrong")
    title="".join(v for k,v in c.items() if k.endswith("2"))
    check(str(table) in title,scope+": source numbered title missing")
    check("令和元年度" in c.get("B9",""),scope+": 2019 row9 label missing")
    check("30" in c.get("B7",""),scope+": 2018 previous-year row7 invalid")
    total=numeric(c,"F9",scope)
    male=numeric(c,"G9",scope);female=numeric(c,"H9",scope)
    grade_pairs=[]
    for x in range(grade_count):
        m=numeric(c,chr(ord("I")+x*2)+"9",scope)
        f=numeric(c,chr(ord("J")+x*2)+"9",scope)
        grade_pairs.append([m,f])
    if None not in [total,male,female] and all(None not in p for p in grade_pairs):
        check(male+female==total,scope+": total sex mismatch")
        check(sum(v[0]+v[1] for v in grade_pairs)==total,scope+": grade total mismatch")
        check(sum(v[0] for v in grade_pairs)==male,scope+": grade male total mismatch")
        check(sum(v[1] for v in grade_pairs)==female,scope+": grade female total mismatch")
    return {"owner":owner,"table":table,"sheet":name,"total":total,
            "male":male,"female":female,"grades":grade_pairs}

secondary=json.loads((M/"c01_fy2017_2019_secondary_181_original_short_archive_20261201.json").read_text(encoding="utf-8"))
s181=next(x for x in secondary["entries"] if x["fiscal_year"]==2019)
s181file=ROOT/s181["archive_path"]
check(s181file.is_file(),"FY2019 table181 original XLSX missing")
if s181file.is_file():
    check(hashlib.sha256(s181file.read_bytes()).hexdigest()==s181["original_source_sha256"],
          "FY2019 table181 original XLSX SHA mismatch")
check(s181["official_file_id"]=="000031893856","FY2019 table181 official original ID mismatch")
s181s=s181["sheets"]
check(len(s181s)==2,"FY2019 table181 original sheet count not two")
sec={}
if len(s181s)==2:
    sec={"all":int(s181s[0]["first_10_rows"]["F9"]),
         "national":int(s181s[0]["first_10_rows"]["W9"]),
         "public":int(s181s[1]["first_10_rows"]["F9"]),
         "private":int(s181s[1]["first_10_rows"]["W9"])}
    check(sec["all"]==sec["national"]+sec["public"]+sec["private"],
          "FY2019 table181 all/owner total mismatch")

s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0 (educational primary-source original audit)",
                  "Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
for table in (48,75,102):
    ident=IDS[table];who=SCHOOL[table]
    item={"year":2019,"table":table,"school":who,"official_stat_infid":ident,
          "official_category":BASE+LEAVES[table]+"&toukei=00400001&tstat=000001011528",
          "official_title":LABEL[table],
          "official_metadata_url":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+ident,
          "identity_evidence":"EXACT_ESTAT_2019_CATEGORY_ROW_TABLE_TITLE_STATINFID",
          "source_status":"HOLD","original_sha256":None,"archive_path":None,"sheets":[]}
    try:
        url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ident}&fileKind=0"
        r=s.get(url,timeout=(6,15))
        item["download_http"]=r.status_code
        r.raise_for_status()
        blob=r.content
        sheets=parse_xlsx(blob)
        expected_len={48:4,75:3,102:2}[table]
        check(len(sheets)==expected_len,who+": original XLSX sheet count mismatch")
        if len(sheets)!=expected_len: raise ValueError("Unexpected sheet count")
        check(all(z["sheet"].startswith(f"{table}(") for z in sheets),who+": original sheet number mismatch")
        item["sheets"]=[{"name":z["sheet"],"first_10_rows":z["cells"]} for z in sheets]
        owners={48:("all","national","public","private"),
                75:("all","national","private"),
                102:("all","public")}[table]
        grade_num={48:6,75:3,102:9}[table]
        parsed=[verify_sheet(sh,table,owner,grade_num,f"{who}/{owner}") for sh,owner in zip(sheets,owners)]
        owner_data[table]={x["owner"]:x for x in parsed}
        if table==48:
            for field in ("total","male","female"):
                check(owner_data[48]["all"][field]==sum(owner_data[48][o][field] for o in ("national","public","private")),
                      "2019 elementary four-owner "+field+" mismatch")
        if table==75:
            dat=owner_data[75]
            dat["public"]={"owner":"public","table":75,"sheet":"DERIVED_ALL_MINUS_NATIONAL_PRIVATE",
                           "total":dat["all"]["total"]-dat["national"]["total"]-dat["private"]["total"],
                           "male":dat["all"]["male"]-dat["national"]["male"]-dat["private"]["male"],
                           "female":dat["all"]["female"]-dat["national"]["female"]-dat["private"]["female"],
                           "grades":[[dat["all"]["grades"][i][j]-dat["national"]["grades"][i][j]-dat["private"]["grades"][i][j] for j in (0,1)] for i in range(3)]}
            check(dat["public"]["total"]>=0,"2019 junior public inferred negative")
            check(dat["public"]["male"]+dat["public"]["female"]==dat["public"]["total"],"2019 junior public inferred sex mismatch")
            check(sum(sum(p) for p in dat["public"]["grades"])==dat["public"]["total"],"2019 junior public inferred grades mismatch")
        if errors:raise ValueError("Prior source checks failed; do not promote new originals")
        RAW.mkdir(parents=True,exist_ok=True)
        target=RAW/f"2019_{who}_statInfId_{ident}_original.xlsx"
        target.write_bytes(blob)
        item["archive_path"]=str(target.relative_to(ROOT))
        item["original_sha256"]=hashlib.sha256(blob).hexdigest()
        item["original_bytes"]=len(blob)
        item["source_status"]="ORIGINAL_XLSX_VERIFIED_TABLE_AND_YEAR_SOURCE_ONLY"
        originals_by_table[table]=item
    except Exception as exc:
        errors.append(type(exc).__name__+": "+who+" "+str(exc)[:250])
    originals.append(item)
    print(json.dumps({"table":table,"id":ident,"status":item["source_status"],"error_count":len(errors)},ensure_ascii=False),flush=True)

with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    published={(int(r["fiscal_year"]),r["school_type"],r["school_ownership"]):int(r["enrolled_original_headcount"])
               for r in csv.DictReader(f)}
reconciled=[]
if all(t in originals_by_table for t in (48,75,102)) and not errors:
    for owner in ("all","public"):
        comp=owner_data[102][owner]
        early=sum(sum(p) for p in comp["grades"][:6])
        late=sum(sum(p) for p in comp["grades"][6:])
        check(early+late==comp["total"],owner+": compulsory stages do not sum original total")
        for school,table,components in (("elementary",48,[owner_data[48][owner]["total"],early]),
                                         ("junior_high",75,[owner_data[75][owner]["total"],late,sec[owner]])):
            pub=published[(2019,school,owner)]
            check(sum(components)==pub,school+"/"+owner+": direct independent original school stages differ C01")
            reconciled.append({"year":2019,"school_type":school,"ownership":owner,
                               "school_only_source":components[0],
                               "compulsory_stage_source":components[1],
                               "secondary_school_early_source":components[2] if school=="junior_high" else None,
                               "C01_original_enrollment":pub,
                               "independently_direct_source_matched":sum(components)==pub,
                               "source_status":"DIRECT_ORIGINALS_TABLE48_75_102_181"
                                            if sum(components)==pub else "HOLD"})
check(len(reconciled)==4 and all(r["independently_direct_source_matched"] for r in reconciled),
      "Expected exactly four source-direct FY2019 all/public elementary/junior cases")
result={"schema":"c01_fy2019_table48_75_102_181_source_direct_owner_stage_v1",
        "recorded_at_jst":NOW,"individually_grounded_original_ids":IDS,
        "originals":originals,"table181":{"official_stat_infid":s181["official_file_id"],
             "sha256":s181["original_source_sha256"],"archive_path":s181["archive_path"]},
        "verified_direct_owner_school_cases":len(reconciled),
        "source_reconciliations":reconciled,"integrity_checks":checks,"errors":errors,
        "passed":not errors and len(reconciled)==4,
        "national_private_stage_status":"HOLD_NO_INDIVIDUAL_COMPULSORY_STAGE_OWNER_SHEETS",
        "school_stage_coverage_not_updated_in_this_job":True,
        "analysis_status":"HOLD_FY2020_22_ABSENCE_THRESHOLD_AND_NO_STATISTICAL_ANALYSIS"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01・2019年度学校基本調査表48・75・102・181原表直接照合",
       "",f"記録日時（日本時間）：{NOW}","",
       "2019年の政府統計e-Stat公式カテゴリーの表48・75・102の同一行から個別statInfIdとダウンロードURLを確定。番号の近傍推定はしていない。",
       "表181は既存保存原本からSHA256再検証。","",
       f"監査検査：{checks}件、不一致：{len(errors)}件。源データから直接照合した学校種×設置者の区分：{len(reconciled)}件。",
       "", "| 表番号 | 学校区分 | 原本e-Stat ID | SHA256 |",
       "|---|---|---|---|"]
for r in originals:
    lines.append(f"| {r['table']} | {r['school']} | {r['official_stat_infid']} | {r['original_sha256'] or 'HOLD'} |")
lines+=["", "| 学校種 | 設置者 | 学校単独 | 義務教育学校該当課程 | 中等教育学校前期 | C01公表在籍 |",
        "|---|---|---:|---:|---:|---:|"]
for r in reconciled:
    lines.append(f"| {r['school_type']} | {r['ownership']} | {r['school_only_source']:,} | {r['compulsory_stage_source']:,} | {r['secondary_school_early_source'] or 0:,} | {r['C01_original_enrollment']:,} |")
lines+=["","国立・私立個別の義務教育学校課程は2枚の表102原表に独立シートが無いためHOLD。公立中学校表75は原本3枚の全国計－国立－私立で算出。",
        "本ジョブ単体では学校段階分母の64件ゲートを昇格しない。別の全64件ソースゲートで判定。",
        "不登校率の算定・因果推定・年度横断分析を行わない。",
        "原本一覧と検査結果："+str(OUT.relative_to(ROOT))]
if errors: lines+=["","未解決:"]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"passed":result["passed"],"checks":checks,"errors":errors,
                  "verified_direct":len(reconciled)},ensure_ascii=False))
if not result["passed"]:raise SystemExit("2019 table48/75/102/181 original-stage source verification failed")
