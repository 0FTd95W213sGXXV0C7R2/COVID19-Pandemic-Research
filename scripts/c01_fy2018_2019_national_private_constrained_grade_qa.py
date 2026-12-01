#!/usr/bin/env python3
"""C01 FY2018-2019 constrained national/private grade arithmetic, never direct adoption.

Independently archived table95 shows zero private compulsory schools in
FY2018 and FY2019. Table102 original 2-sheet all/public grade cells permit
an arithmetic all-minus-public difference, but NOT an independent national
grade source. Compare those differences against independently published C01
enrollment and original tables48/75/181 without changing 38/64 source gate.
"""
import csv,hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
checks=0;errors=[];cases=[];year_summaries=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def meta(filename):
    return json.loads((M/filename).read_text(encoding="utf-8"))
def original_sha(path,sha,why):
    p=ROOT/path
    check(p.is_file(),why+": original XLSX not archived")
    if not p.is_file():return None
    b=p.read_bytes()
    check(hashlib.sha256(b).hexdigest()==sha,why+": source SHA256 changed")
    return b
def raw_grade_sheets(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None,"Table102 original XLSX CRC mismatch")
        root=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.get("name") for x in root.findall(NS+"sheets/"+NS+"sheet")]
        check(names==["102(2-1)","102(2-2)"],"Original table102 must be all and public only")
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            ss=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in e.iter(NS+"t")) for e in ss.findall(NS+"si")]
        out=[]
        for i,name in enumerate(names,1):
            node=ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            cells={}
            for e in node.iter(NS+"c"):
                ref=e.get("r","")
                if not ref.endswith("9") and ref!="B7":continue
                v=e.find(NS+"v")
                value=v.text if v is not None else None
                if e.get("t")=="inlineStr":value="".join(t.text or "" for t in e.iter(NS+"t"))
                if e.get("t")=="s" and value is not None:value=shared[int(value)]
                if value is not None:cells[ref]=str(value)
            out.append({"sheet":name,"cells":cells})
        return out
counts=meta("c01_fy2018_2019_compulsory95_prefecture_schoolcount_source_audit_20261201.json")
check(counts["passed"] is True and counts["integrity_checks"]>=217,
      "FY2018-19 table95 47-prefecture independent source QA not PASS")
bycount={x["year"]:x for x in counts["source_workbooks"]}
e18=meta("c01_fy2018_compulsory102_official_original_stage_qa_20261201.json")
e19=meta("c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json")
primary18=meta("c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json")
second=meta("c01_fy2017_2019_secondary_181_original_short_archive_20261201.json")
gate=meta("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json")
check(gate["passed"] is True and gate["direct_independent_school_stage_source_cases"]==38,
      "Do not overwrite current 38/64 direct stage source gate")
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    pub={(int(r["fiscal_year"]),r["school_type"],r["school_ownership"]):int(r["enrolled_original_headcount"])
         for r in csv.DictReader(f)}
for year in (2018,2019):
    source95=bycount[year]
    original_sha(source95["archive_path"],source95["original_sha256"],f"{year}/table95")
    c=source95["owner_school_counts_original_F10_I10_K10_AB10"]
    check(source95["prefecture_count"]==47 and len(source95["prefecture_source_rows"])==47,
          f"{year}: need 47 original prefecture source school rows")
    check(c["all"]==c["national"]+c["public"]+c["private"] and c["private"]==0,
          f"{year}: source table95 public/national/private school count mismatch")
    o102=(e18 if year==2018 else next(x for x in e19["originals"] if x["table"]==102))
    path=(o102["original_archive_path"] if year==2018 else o102["archive_path"])
    blob=original_sha(path,o102["original_sha256"],f"{year}/table102")
    if blob is None:continue
    sheets=raw_grade_sheets(blob)
    if len(sheets)!=2:continue
    orig={}
    for sheet,owner in zip(sheets,("all","public")):
        cells=sheet["cells"]
        check(("30" if year==2018 else "令和元") in cells.get("B9",""),
              f"{year}/{owner}: wrong current survey year row9")
        values=[int(cells[k+"9"]) if cells.get(k+"9","").isdecimal() else None
                for k in "IJKLMNOPQRSTUVWXYZ"]
        check(all(v is not None for v in values),f"{year}/{owner}: 18 grade-sex cells missing")
        if any(v is None for v in values):continue
        tot=int(cells["F9"]);m=int(cells["G9"]);f=int(cells["H9"])
        check(sum(values)==tot and m+f==tot,f"{year}/{owner}: grade/sex total discrepancy")
        orig[owner]=values
    if set(orig)!={"all","public"}:continue
    national=[a-b for a,b in zip(orig["all"],orig["public"])]
    check(all(x>=0 for x in national),f"{year}: all-minus-public grade count negative")
    early=sum(national[:12]);late=sum(national[12:]);full=early+late
    check(full==sum(orig["all"])-sum(orig["public"]),f"{year}: grade owner difference full total mismatch")
    check(c["national"]>0 and c["private"]==0,f"{year}: school-count scope changed")
    src181=next(s for s in second["entries"] if s["fiscal_year"]==year)
    original_sha(src181["archive_path"],src181["original_source_sha256"],f"{year}/table181")
    national_sec=int(src181["sheets"][0]["first_10_rows"]["W9"])
    private_sec=int(src181["sheets"][1]["first_10_rows"]["W9"])
    if year==2018:
        table48={r["owner"]:r["F9"] for r in primary18["owner_source_records"] if r["school"]=="elementary"}
        table75={r["owner"]:r["F9"] for r in primary18["owner_source_records"] if r["school"]=="junior_high"}
    else:
        table48={owner:int(z["first_10_rows"]["F9"]) for owner,z in zip(
            ("all","national","public","private"),next(x for x in e19["originals"] if x["table"]==48)["sheets"])}
        table75={owner:int(z["first_10_rows"]["F9"]) for owner,z in zip(
            ("all","national","private"),next(x for x in e19["originals"] if x["table"]==75)["sheets"])}
    for owner,sub1,sub2,secondary_stage in (
        ("national",early,late,national_sec),("private",0,0,private_sec)):
        for school,book,stage,secondary_early in (
            ("elementary",table48,sub1,0),
            ("junior_high",table75,sub2,secondary_stage)):
            census=pub[(year,school,owner)]
            got=book[owner]+stage+secondary_early
            check(got==census,f"{year}/{school}/{owner}: source arithmetic != C01 enrollment")
            cases.append({"year":year,"school_type":school,"owner":owner,
                          "original_school_only":book[owner],
                          "compulsory_stage_headcount_reconstructed":stage,
                          "secondary_school_early_original":secondary_early if school=="junior_high" else None,
                          "C01_original_enrolled":census,
                          "arithmetic_matches_C01":got==census,
                          "grade_source_is_direct_original":False,
                          "school_count_95_independent":c[owner],
                          "status":"HOLD_GRADE_OWNER_DIRECT_SOURCE__ARITHMETIC_CONSISTENT"})
    year_summaries.append({"year":year,"national_grades_1_to_6_reconstructed":early,
                            "national_grades_7_to_9_reconstructed":late,
                            "national_grades_1_to_9_reconstructed":full,
                            "private_grades_1_to_9_derived_zero_from_zero_schools":0,
                            "original_school_count_national":c["national"],
                            "original_school_count_private":c["private"],
                            "national_grade18_sex_reconstructed":national,
                            "original_grade_source_per_owner":"NOT_PUBLISHED_IN_TABLE102"})
check(len(cases)==8 and len(year_summaries)==2,"Expected 8 school-owner cases and 2 year groups")
check(all(r["arithmetic_matches_C01"] and not r["grade_source_is_direct_original"] for r in cases),
      "No reconstructed national/private grade row can be source-direct")
result={"schema":"c01_fy2018_2019_national_private_constrained_source_arithmetic_v1",
        "recorded_at_jst":NOW,"year_summary":year_summaries,
        "national_private_school_stage_checks":cases,
        "independent_originals":"TABLE95_SCHOOL_COUNTS_AND_TABLE102_ALL_PUBLIC_GRADE_SEX_CELLS",
        "evidence_boundary":"NATIONAL_GRADES_DIFFERENCE_NOT_DIRECT;PRIVATE_ZERO_SCHOOLS_NOT_DIRECT_GRADE_CELL",
        "source_checks":checks,"errors":errors,"passed":not errors,
        "direct_school_stage_coverage_unchanged":"38_OF_64",
        "statistical_adoption":"HOLD_FY2020_22_ABSENCE_THRESHOLD_BREAK",
        "no_rates_or_statistical_analysis":True}
out=M/"c01_fy2018_2019_national_private_constrained_grade_arithmetic_20261201.json"
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2018・2019年度 国立・私立の義務教育学校人数の制約付き再構成",
       "",f"記録日時（日本時間）：{NOW}","",
       "表95原本47都道府県×2年度の国・公・私立学校数と、表102原本の全国計・公立の男女別学年セルを区別して照合。",
       "国立の学年別数は全国計－公立の差であり、**国立の直接原表を発見した意味ではない**。",
       "私立0校は表95の直接証拠だが、学校数0校を学年別人数の原セルの代替としない。",
       f"検査：{checks}件、不一致：{len(errors)}件。","",
       "| 年度 | 国立1～6年（再構成） | 国立7～9年（再構成） | 国立計 | 国立学校数 | 私立学校数 |",
       "|---|---:|---:|---:|---:|---:|"]
for r in year_summaries:
    lines.append(f"| {r['year']} | {r['national_grades_1_to_6_reconstructed']:,} | "
                 f"{r['national_grades_7_to_9_reconstructed']:,} | "
                 f"{r['national_grades_1_to_9_reconstructed']:,} | "
                 f"{r['original_school_count_national']} | {r['original_school_count_private']} |")
lines+=["","C01公表在籍者数との国立・私立8件の算術照合は原表48・75・181と照合。",
        "**直接原表照合ゲート38/64・保留26/64は変更しない。**",
        "出典：2018年度表95 https://www.e-stat.go.jp/stat-search/files?stat_infid=000031776410",
        "出典：2019年度表95 https://www.e-stat.go.jp/stat-search/files?stat_infid=000031893770",
        "出典：2018年度表102 https://www.e-stat.go.jp/stat-search/files?stat_infid=000031776417",
        "出典：2019年度表102 https://www.e-stat.go.jp/stat-search/files?stat_infid=000031893777",
        "出力："+str(out.relative_to(ROOT))]
if errors:lines+=["不一致:"]+["- "+e for e in errors]
DOC_PATH=DOC/"C01_FY2018_2019_NATIONAL_PRIVATE_CONSTRAINED_STAGE_SOURCE_HOLD_20261201.md"
DOC_PATH.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"checks":checks,"errors":errors,"years":year_summaries,
                  "direct_coverage_unchanged":"38/64"},ensure_ascii=False))
if errors:raise SystemExit("C01 national/private FY2018/2019 constrained QA failed")
