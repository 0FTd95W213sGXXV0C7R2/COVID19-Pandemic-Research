#!/usr/bin/env python3
"""C01 FY2017-21 national/private stage: constrained owner arithmetic only.

Primary-source grade cells are available for all/public table102, NOT
independent national/private grades FY2017-21. Independently validated
school-only table48/75 and secondary-early table181 reconstruct owner
stages from separate MEXT C01 published school-stage enrollment.
School counts in original table95 bound impossible private-owner rows.
Never upgrade source-direct stage coverage 44/64, nor calculate rates.
"""
import csv,hashlib,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OUT=M/"c01_fy2017_2021_national_private_owner_stage_source_constrained_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2021_NATIONAL_PRIVATE_SOURCE_CONSTRAINED_AUDIT_20261201.md"
def obj(s):return json.loads((M/s).read_text(encoding="utf-8"))
s95=obj("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
s95new=obj("c01_fy2017_2020_2021_compulsory95_school_counts_source_qa_20261201.json")
archive=obj("c01_fy2017_2021_school_basic_seven_exact_id_original_sha_archive_20261201.json")
comp17=obj("c01_fy2017_compulsory102_original_direct_owner_source_20261201.json")
jr21=obj("c01_fy2021_junior75_original_four_owner_source_audit_20261201.json")
sec181=obj("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
prev18_19=obj("c01_fy2018_2019_national_private_constrained_grade_arithmetic_20261201.json")
coverage=obj("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json")
checks=0;errors=[];owner_rows=[];years=[]
def check(cond,msg):
    global checks
    checks+=1
    if not cond:errors.append(msg)
def verify_file(path,expected,tag):
    p=ROOT/path
    check(p.is_file(),tag+": original file absent")
    if p.is_file():check(hashlib.sha256(p.read_bytes()).hexdigest()==expected,tag+": source SHA256 mismatch")
def val(c,ref,tag):
    v=c.get(ref)
    check(v is not None and str(v).isdecimal(),tag+"/"+ref+": source cell unavailable")
    return int(v) if v is not None and str(v).isdecimal() else 0
def sumcols(c,letters,row,tag):
    return sum(val(c,x+str(row),tag) for x in letters)
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    census={(int(x["fiscal_year"]),x["school_type"],x["school_ownership"]):int(x["enrolled_original_headcount"])
            for x in csv.DictReader(f)}
archive_map={(x["fiscal_year"],x["school"]):x for x in archive["entries"]}
books95={x["year"]:x for x in s95["years"]}
new95={x["fiscal_year"]:x for x in s95new["sources"]}
sec={x["year"]:x for x in sec181["sources"]}
check(s95["passed"] and s95["source_checks"]>=1102,"5-year table95 original schoolcount audit missing")
check(s95new["passed"] and not s95new["errors"],"3-year table95 additional independent source archive audit missing")
check(archive["all_complete"] and jr21["passed"] and comp17["status"]=="PASS_DIRECT_SOURCE_2017_ELEMENTARY_ALL_PUBLIC",
      "Original 48/75/102 primary archive QA not passed")
check(sec181["passed"] and not sec181["errors"],"3-year table181 original source archive QA not passed")
check(prev18_19["passed"] and len(prev18_19["national_private_school_stage_checks"])==8 and not prev18_19["errors"],
      "2018/2019 eight owner source-constrained grade rows failed")
check(coverage["passed"] and coverage["direct_independent_school_stage_source_cases"]==44,
      "44/64 original direct stage gate must not be changed")
for year in (2017,2020,2021):
    scope=str(year)
    check(year in books95 and year in new95 and year in sec,scope+": year registry missing")
    school95=books95[year]["owner_school_count"]
    same95=new95[year]["school_count_owner_original"]
    if same95 is not None:
        check(school95==same95,scope+": two source95 independently archived counts differ")
    verify_file(new95[year]["archive_path"],new95[year]["sha256"],scope+"/95")
    elem=archive_map[(year,"elementary")]
    verify_file(elem["archive_path"],elem["original_sha256"],scope+"/48")
    elementary={}
    for owner,i in (("all",0),("national",1),("public",2),("private",3)):
        entry=elem["sheets"][i]
        elementary[owner]=val(entry["first10"],("F9" if year!=2021 else "C6"),scope+"/48/"+owner)
        if year==2021:
            check(entry["first10"].get("A6","").startswith("令和3") and entry["first10"].get("B6")=="計",scope+"/48/"+owner+": FY2021 current-year original row6 invalid")
    if year==2021:
        verify_file(jr21["archive_path"],jr21["original_sha256"],scope+"/75")
        junior={o:val(jr21["sheets"][i]["first9"],"C7",scope+"/75/"+o)
                for i,o in enumerate(("all","national","public","private"))}
        check(sum(junior[k] for k in ("national","public","private"))==junior["all"],
              scope+": 75 4-owner direct source sum mismatch")
    else:
        jr=archive_map[(year,"junior_high")]
        verify_file(jr["archive_path"],jr["original_sha256"],scope+"/75")
        junior={o:val(jr["sheets"][i]["first10"],"F9",scope+"/75/"+o)
                for i,o in enumerate(("all","national","private"))}
        junior["public"]=junior["all"]-junior["national"]-junior["private"]
        check(junior["public"]>=0,scope+": public school 75 remainder negative")
    orig181=sec[year]
    verify_file(orig181["archive_path"],orig181["original_sha256"],scope+"/181")
    if year==2021:
        secondary={o:val(orig181["sheets"][i]["first12"],"C6",scope+"/181/"+o)
                   for i,o in enumerate(("all","national","public","private"))}
    else:
        secondary={
            "all":val(orig181["sheets"][0]["first12"],"F9",scope+"/181/all"),
            "national":val(orig181["sheets"][0]["first12"],"W9",scope+"/181/national"),
            "public":val(orig181["sheets"][1]["first12"],"F9",scope+"/181/public"),
            "private":val(orig181["sheets"][1]["first12"],"W9",scope+"/181/private")}
    check(secondary["all"]==sum(secondary[k] for k in ("national","public","private")),
          scope+": original table181 owner source aggregate wrong")
    if year==2017:
        verify_file(comp17["original_archive_path"],comp17["original_sha256"],scope+"/102")
        compstage={x["school_ownership"]:(int(x["compulsory_early_source"]),
                                          int(x["compulsory_late_source"]))
                   for x in comp17["owner_direct_cases"]}
    else:
        comp=archive_map[(year,"compulsory_education")]
        verify_file(comp["archive_path"],comp["original_sha256"],scope+"/102")
        compstage={}
        for owner,i in (("all",0),("public",1)):
            cells=comp["sheets"][i]["first10"]
            if year==2020:
                early=sumcols(cells,list("IJKLMNOPQRST"),9,scope+"/102/"+owner)
                late=sumcols(cells,list("UVWXYZ"),9,scope+"/102/"+owner)
                check(early+late==val(cells,"F9",scope+"/102/"+owner),
                      scope+"/"+owner+": table102 full grade aggregate mismatch")
            else:
                early=sumcols(cells,list("FGHIJKLMNOPQ"),6,scope+"/102/"+owner)
                late=sumcols(cells,list("RSTUVW"),6,scope+"/102/"+owner)
                check(early+late==val(cells,"C6",scope+"/102/"+owner),
                      scope+"/"+owner+": table102 full grade aggregate mismatch")
            compstage[owner]=(early,late)
    deltas=(compstage["all"][0]-compstage["public"][0],
            compstage["all"][1]-compstage["public"][1])
    inferred={}
    for owner in ("national","private"):
        early=census[(year,"elementary",owner)]-elementary[owner]
        late=census[(year,"junior_high",owner)]-junior[owner]-secondary[owner]
        check(early>=0 and late>=0,scope+"/"+owner+": negative owner stage reconstruction")
        if school95[owner]==0:
            check(early==0 and late==0,scope+"/"+owner+": owner no-school original conflicts with reconstructed stage count")
        inferred[owner]=(early,late)
        for school,stage,school_only,sec_early in (
            ("elementary",early,elementary[owner],0),
            ("junior_high",late,junior[owner],secondary[owner])):
            expected=census[(year,school,owner)]
            check(school_only+stage+sec_early==expected,
                  scope+"/"+school+"/"+owner+": reconstructed components differ original C01 census")
            owner_rows.append({"year":year,"school_type":school,"ownership":owner,
                "original_school_only_headcount":school_only,
                "compulsory_stage_reconstructed_from_published_C01":stage,
                "original_secondary_school_early_headcount":sec_early if school=="junior_high" else None,
                "C01_original_enrollment":expected,
                "table95_independently_verified_school_count":school95[owner],
                "matched_original_C01_enrollment":school_only+stage+sec_early==expected,
                "independent_compulsory_owner_grade_original":False,
                "stage_source_status":"HOLD_RECONSTRUCTED_NOT_DIRECT_GRADE_ORIGINAL"})
    check(inferred["national"][0]+inferred["private"][0]==deltas[0],
          scope+": 102 early all-public minus national/private reconstructed mismatch")
    check(inferred["national"][1]+inferred["private"][1]==deltas[1],
          scope+": 102 late all-public minus national/private reconstructed mismatch")
    years.append({"year":year,"national_early_reconstructed":inferred["national"][0],
                  "national_late_reconstructed":inferred["national"][1],
                  "private_early_reconstructed":inferred["private"][0],
                  "private_late_reconstructed":inferred["private"][1],
                  "original_table102_all_minus_public_early":deltas[0],
                  "original_table102_all_minus_public_late":deltas[1],
                  "original_table95_private_school_count":school95["private"],
                  "original_table95_national_school_count":school95["national"]})
check(len(owner_rows)==12 and len(years)==3,"Expected 12 new FY2017/20/21 owner-school cases")
check(all(x["matched_original_C01_enrollment"] and not x["independent_compulsory_owner_grade_original"] for x in owner_rows),
      "Owner reconstructed source cases must remain HOLD/not direct")
result={"schema":"c01_fy2017_2021_national_private_constrained_cross_source_grade_owner_v1",
    "recorded_at_jst":NOW,"new_2017_2020_2021_constrained_cases":owner_rows,
    "existing_2018_2019_constrained_cases_count":len(prev18_19["national_private_school_stage_checks"]),
    "total_2017_2021_constrained_owner_school_cases":len(owner_rows)+len(prev18_19["national_private_school_stage_checks"]),
    "three_year_owner_stage_breakdown":years,"checks_total":checks,"errors":errors,
    "passed":not errors,"direct_original_compulsory_owner_grade_source":"NOT_AVAILABLE",
    "school_stage_source_direct_gate":"44_OF_64_UNCHANGED",
    "school_stage_unresolved_owner_cases":20,"rates_or_statistics":"NOT_PERFORMED"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2017～2021年：国立・私立の制約付き学年段階検算（独立直接原セルではない）",
    "",f"記録日時（日本時間）：{NOW}","",
    f"原資料の整合性検査：{checks}件／エラー{len(errors)}件。2017・2020・2021追加12区分＋2018・2019既存8区分＝計20区分の算術検算。",
    "", "表95の設置者別学校数と表48・75・181の原Excel、表102の全国計／公立学年別原Excel、C01公表在籍者数を照合。",
    "国・私立の義務教育学校の人数はC01側から逆算し、表102全国計－公立差分と比較したもの。国・私立の直接独立学年別原表を取得した意味ではない。",
    "", "| 年度 | 国立前期（再構成） | 国立後期（再構成） | 私立前期（再構成） | 私立後期（再構成） | 私立学校数（原本） |",
    "|---|---:|---:|---:|---:|---:|"]
for r in years:
    lines.append(f"| {r['year']} | {r['national_early_reconstructed']:,} | {r['national_late_reconstructed']:,} | {r['private_early_reconstructed']:,} | {r['private_late_reconstructed']:,} | {r['original_table95_private_school_count']} |")
lines+=["","**直接独立原本照合44/64と保留20/64は変更しない。**","不登校率計算、相関、因果推定は未実行。"]
if errors:lines+=["","不一致："]+["- "+x for x in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"passed":not errors,"checks":checks,"errors":errors,
                  "years":years,"direct_unchanged":"44/64"},ensure_ascii=False))
if errors:raise SystemExit("C01 2017-21 source-constrained grade QA has errors")
