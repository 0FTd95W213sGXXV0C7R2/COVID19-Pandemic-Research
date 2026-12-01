#!/usr/bin/env python3
"""Reconcile FY2017, 2020, 2021 original School Basic survey source cells.

Legacy FY2017/2020 original XLSX has current fiscal year in row NINE (row7
is previous fiscal year); FY2021 uses row SIX. Historical junior-high books
have 3 worksheets (all/national/private), not four (public is a subtraction).
Only FY2020 and FY2021 elementary all/public stage counts are source-direct.
"""
import csv,hashlib,json,re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
SOURCES=json.loads((M/"c01_fy2017_2021_school_basic_seven_exact_id_original_sha_archive_20261201.json").read_text(encoding="utf-8"))
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    MEXT=list(csv.DictReader(f))
errors=[];checks=0;records=[];confirmed=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def val(sheet,key,desc):
    x=sheet["first10"].get(key)
    check(x is not None and x.isdecimal(),f"{desc}: original {sheet['name']}!{key} missing/integer invalid {x!r}")
    return int(x) if x is not None and x.isdecimal() else None
def mext(year,school,owner):
    xs=[r for r in MEXT if int(r["fiscal_year"])==year and
        r["school_type"]==school and r["school_ownership"]==owner]
    check(len(xs)==1,f"{year}/{school}/{owner}: MEXT original enrolment not unique")
    return int(xs[0]["enrolled_original_headcount"]) if len(xs)==1 else None
def grade_cols(year,count):
    # Older MEXT workbook begins per-grade sex pair I/J, K/L,...; new begins F/G.
    beginning=ord("I") if year<2021 else ord("F")
    if year<2021:
        return [chr(beginning+i) for i in range(2*count)] # 9-grade ends Z
    return [chr(beginning+i) for i in range(2*count)]
def original_grade_sum(sheet,year,count,desc):
    row=9 if year<2021 else 6
    cols=grade_cols(year,count)
    ns=[val(sheet,col+str(row),desc) for col in cols]
    return sum(ns) if all(x is not None for x in ns) else None
check(SOURCES["all_complete"] and SOURCES["archived_count"]==7,
      "Seven source originals must be verified by source XLSX identity and SHA")
lookup={(r["fiscal_year"],r["school"]):r for r in SOURCES["entries"]}
check(len(lookup)==7,"Seven distinct year/school original XLSX sources expected")
for (year,school),entry in lookup.items():
    file=ROOT/entry["archive_path"]
    check(file.is_file(),f"{year}/{school}: original workbook archived bytes missing")
    if file.is_file():
        check(hashlib.sha256(file.read_bytes()).hexdigest()==entry["original_sha256"],
              f"{year}/{school}: original workbook SHA differs from registered source")
    check(entry["status"]=="ORIGINAL_XLSX_ARCHIVED__GOVERNMENT_ID_A1_AND_SHA_VERIFIED",
          f"{year}/{school}: original workbook source title not verified")
    first=entry["sheets"][0]["first10"]
    check((year==2017 and "29" in first.get("B9","")) or
          (year==2020 and "令和2年度" in first.get("B9","")) or
          (year==2021 and "令和3年度" in first.get("A6","")),
          f"{year}/{school}: current fiscal-year original row label invalid (must not adopt previous-year row7)")
    row=9 if year<2021 else 6
    total_cell=("F" if year<2021 else "C")+str(row)
    sex_pair=("G","H") if year<2021 else ("D","E")
    for sheet in entry["sheets"]:
        n=val(sheet,total_cell,f"{year}/{school}")
        male=val(sheet,sex_pair[0]+str(row),f"{year}/{school}")
        female=val(sheet,sex_pair[1]+str(row),f"{year}/{school}")
        check(n is not None and male is not None and female is not None and n==male+female,
              f"{year}/{school}/{sheet['name']}: current-year source sex sum not equal to total")
        gradecount=9 if school=="compulsory_education" else 6 if school=="elementary" else 3
        grades=original_grade_sum(sheet,year,gradecount,f"{year}/{school}/{sheet['name']}")
        check(n is not None and grades==n,
              f"{year}/{school}/{sheet['name']}: current-year grade sum not equal total")
    if school=="elementary":
        check(len(entry["sheets"])==4,f"{year}: 4 elementary ownership sheets required")
        names=("all","national","public","private")
        totals={o:val(entry["sheets"][i],total_cell,f"{year}/{o}") for i,o in enumerate(names)}
        check(all(x is not None for x in totals.values()) and
              sum(totals[o] for o in names[1:])==totals["all"],
              f"{year}/elementary: owner school original arithmetic mismatch")
        for owner,school_only in totals.items():
            published=mext(year,"elementary",owner)
            records.append({"year":year,"school_type":"elementary","ownership":owner,
                            "source_school_only":school_only,"C01_enrolled_original":published,
                            "source_compulsory_early_direct":None,
                            "unconfirmed_compulsory_needed":published-school_only if published is not None else None,
                            "direct_source_stage_reconciled":False})
    elif school=="junior_high":
        check(len(entry["sheets"])==3,f"{year}: legacy junior-high original must have 3 (not 4) sheets")
        total=val(entry["sheets"][0],total_cell,f"{year}/junior_all")
        national=val(entry["sheets"][1],total_cell,f"{year}/junior_national")
        private=val(entry["sheets"][2],total_cell,f"{year}/junior_private")
        public=total-national-private if None not in (total,national,private) else None
        check(public is not None and public>=0,f"{year}/junior: original owner subtraction invalid")
        for owner,school_only in (("all",total),("national",national),("public",public),("private",private)):
            published=mext(year,"junior_high",owner)
            records.append({"year":year,"school_type":"junior_high","ownership":owner,
                            "source_school_only":school_only,"C01_enrolled_original":published,
                            "public_school_original_source_scope":"ALL_MINUS_NATIONAL_MINUS_PRIVATE" if owner=="public" else "DIRECT_ORIGINAL_SHEET",
                            "source_compulsory_and_secondary_stage":"HOLD_SECONDARY_EARLY_SOURCE_MISSING",
                            "direct_source_stage_reconciled":False})
    else:
        check(len(entry["sheets"])==2,f"{year}: compulsory school all/public source requires 2 sheets")
        stage={}
        for i,owner in enumerate(("all","public")):
            sh=entry["sheets"][i];row=9 if year<2021 else 6
            gradecells=grade_cols(year,9)
            six=[val(sh,x+str(row),f"{year}/{owner} first-six-stage") for x in gradecells[:12]]
            late=[val(sh,x+str(row),f"{year}/{owner} last-three-stage") for x in gradecells[12:]]
            early=sum(six) if all(x is not None for x in six) else None
            late=sum(late) if all(x is not None for x in late) else None
            total=val(sh,("F" if year<2021 else "C")+str(row),f"{year}/{owner} full-stage")
            check(early is not None and late is not None and early+late==total,
                  f"{year}/{owner}: compulsory school original 1–9 grade stage sum unequal")
            stage[owner]={"early":early,"late":late,"total":total,"source_sheet":sh["name"],
                          "source_original_sha256":entry["original_sha256"]}
        confirmed.append({"year":year,"school_type":"compulsory_education","direct_stage_values":stage})
# Reconcile only where both independent source original elementary and compulsory are available.
src={(x["year"],x["school_type"],x["ownership"]):x for x in records}
for x in confirmed:
    year=x["year"]
    for owner in ("all","public"):
        row=src[(year,"elementary",owner)]
        original=x["direct_stage_values"][owner]["early"]
        check(row["source_school_only"]+original==row["C01_enrolled_original"],
              f"{year}/elementary/{owner}: original school-only+compulsory early != C01 published")
        row["source_compulsory_early_direct"]=original
        row["unconfirmed_compulsory_needed"]=None
        row["direct_source_stage_reconciled"]=(
            row["source_school_only"]+original==row["C01_enrolled_original"])
        row["source_component_sha256"]=x["direct_stage_values"][owner]["source_original_sha256"]
check(len(confirmed)==2,"Need FY2020 and FY2021 source compulsory-stage originals")
test_rows=[r for r in records if r["direct_source_stage_reconciled"]]
check(len(test_rows)==4,
      "Must have exactly 2020 and 2021 elementary × all/public four newly direct stage cases")
out={"schema":"c01_fy2017_2020_2021_seven_original_source_school_stage_qa_v1",
"recorded_at_jst":NOW,"source_workbooks":len(lookup),
"verified_direct_elementary_owner_cases":len(test_rows),
"original_school_only_and_direct_compulsory_scope":records,
"direct_compulsory_stage_records":confirmed,
"integrity_checks":checks,"errors":errors,"passed":not errors,
"historical_layout":"FY2017_2020_ROW9_CURRENT_AND_F_TOTAL__FY2021_ROW6_CURRENT_AND_C_TOTAL",
"junior_school_legacy_ownership":"3_ORIGINAL_SHEETS__PUBLIC_IS_ALL_MINUS_NATIONAL_PRIVATE",
"analysis_status":"HOLD_CROSS_YEAR_ABSENCE_THRESHOLD"}
p=M/"c01_fy2017_2020_2021_seven_original_school_stage_reconciliation_20261201.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# C01 2017・2020・2021年度の学校基本調査7原Excel・旧様式直接照合",
"",
f"記録日時（日本時間）：{NOW}","",
"2017・2020年度の旧様式では原Excelの現在年度は**9行目**。**7行目は前年度**。2021年度以降は現在年度が6行目。",
"2017・2020年度の中学校表75は全国・国立・私立の**3シート**で、公立はその3原セルの差としてのみ再構成できる。",
f"7原本のSHA256・年度行・男女合計・学年合計・設置者合計の監査：{checks}件。不一致：{len(errors)}件。",
"2020・2021年度の小学校相当在籍分母で全国計・公立の**4組を独立原Excelから直接照合**。",
"2017年度の義務教育学校原表、2020・2021年度の国立・私立の義務教育学校課程原表、中等教育学校前期は引き続き要原本。",
"2020～2022年度の不登校判定基準差を保持し、率・統計分析・因果推定を実施していない。",
"","根拠JSON： "+str(p.relative_to(ROOT))]
if errors:doc+=["不一致："]+["- "+x for x in errors]
(DOC/"C01_FY2017_2020_2021_LEGACY_SEVEN_XLSX_SOURCE_STAGE_AUDIT_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"checks":checks,"errors":errors,
  "new_direct":len(test_rows),"legacy_2017_2020_current_row":9},ensure_ascii=False))
if errors:raise SystemExit("Legacy source stage QA mismatch")
