#!/usr/bin/env python3
"""Read original FY2022 e-Stat national/private compulsory-school grade source cells.

The 48-sheet unpublished workbooks contain an "全国" summary sheet that
contains all establishment types; it MUST NOT be misidentified as the
national-school-only or private-school-only owner subtotal. For sector-specific
values sum the 47 prefecture sheets' original grade-level total cells.
"""
import csv,json,hashlib,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
SOURCE=json.loads((META/"c01_fy2022_compulsory_education_unpublished_owner_7_9_original_sha_20261201.json").read_text(encoding="utf-8"))
PREV=json.loads((META/"c01_fy2022_school_basic_six_workbooks_owner_denominator_reconciliation_20261201.json").read_text(encoding="utf-8"))
STAGES=json.loads((META/"c01_fy2022_school_stage_ownership_partial_reconciliation_20261201.json").read_text(encoding="utf-8"))
namespace="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
err=[];ncheck=0
def test(ok,message):
    global ncheck
    ncheck+=1
    if not ok:err.append(message)
def col_label(n):
    s=""
    while n:
        n,r=divmod(n-1,26);s=chr(65+r)+s
    return s
grade_cols=[col_label(6+3*i) for i in range(9)]
test(grade_cols==["F","I","L","O","R","U","X","AA","AD"],"Expected original 9 grade total columns")
source_records=[];pref_rows=[];owner_grade={}
for src in SOURCE["entries"]:
    owner=src["ownership"];path=ROOT/src["original_path"]
    test(path.exists(),f"Missing source original {owner}")
    if not path.exists():continue
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    test(sha==src["original_xlsx_sha256"],f"{owner}: source sha discrepancy")
    with zipfile.ZipFile(path) as z:
        test(z.testzip() is None,f"{owner}: source corrupted")
        workbook=ET.fromstring(z.read("xl/workbook.xml"))
        names=[t.attrib.get("name") for t in workbook.findall(namespace+"sheets/"+namespace+"sheet")]
        test(len(names)==48 and names[0]=="全国",
             f"{owner}: expected nationwide summary + 47 prefectures")
        grade_totals=[0]*9
        province_total=0
        for n,province in enumerate(names):
            if n==0:continue
            f=f"xl/worksheets/sheet{n+1}.xml"
            test(f in z.namelist(),f"{owner}/{province}: source sheet absent")
            if f not in z.namelist():continue
            xml=ET.fromstring(z.read(f))
            cells={}
            for c in xml.iter(namespace+"c"):
                a=c.get("r","")
                if not a.endswith("5"):continue
                v=c.find(namespace+"v")
                if v is None or v.text is None:continue
                cells[a]=v.text
            needed=["C5","D5","E5"]+[x+"5" for x in grade_cols]
            test(all(a in cells and re.fullmatch(r"\d+",cells[a]) for a in needed),
                 f"{owner}/{province}: original grade total cell missing")
            if not all(a in cells and re.fullmatch(r"\d+",cells[a]) for a in needed):continue
            count=int(cells["C5"]);g=[int(cells[x+"5"]) for x in grade_cols]
            test(sum(g)==count,f"{owner}/{province}: 9 grades differ from original pref total")
            test(int(cells["D5"])+int(cells["E5"])==count,
                 f"{owner}/{province}: sex total differs from original pref total")
            early=sum(g[:6]);late=sum(g[6:]);province_total+=count
            grade_totals=[old+new for old,new in zip(grade_totals,g)]
            pref_rows.append({"fiscal_year":2022,"school_ownership":owner,"prefecture":province,
                 "source_sheet":province,"source_row":5,"original_total_C5":count,
                 "early_grades_1_6":early,"late_grades_7_9":late,
                 **{f"grade_{i+1}":v for i,v in enumerate(g)}})
        test(len([r for r in pref_rows if r["school_ownership"]==owner])==47,
             f"{owner}: expected all 47 original prefecture records")
        test(sum(grade_totals)==province_total,
             f"{owner}: 47 pref total disagrees with 9 grade total sum")
        owner_grade[owner]={"grade_totals":grade_totals,
                           "early_grades_1_6":sum(grade_totals[:6]),
                           "late_grades_7_9":sum(grade_totals[6:]),
                           "all_grades":province_total,
                           "original_e_stat_xlsx_sha256":sha,
                           "original_ownership_name":owner,
                           "source_method":"47_PREFECTURAL_SHEET_ROW5_ORIGINAL_GRADE_TOTALS__NOT_WORKBOOK_FIRST_NATIONWIDE_ALL_OWNER_SHEET"}
all_stage=STAGES["direct_original_school_stage_values"]["all"]
public_stage=STAGES["direct_original_school_stage_values"]["public"]
for name,key in [("early_grades_1_6","compulsory_school_early"),("late_grades_7_9","compulsory_school_late")]:
    if set(owner_grade)=={"national","private"}:
        combined=owner_grade["national"][name]+owner_grade["private"][name]
        remainder=all_stage[key]-public_stage[key]
        test(combined==remainder,f"Owner-specific original source grades do not reconcile to 102 all minus public for {key}")
        test(combined==STAGES["direct_original_school_stage_values"]["national_plus_private_undivided"][key],
             f"Owner original stage source differs from earlier held remainder: {key}")
matched=[]
for old in PREV["owner_reconciliations"]:
    owner=old["school_ownership"];school=old["school_type"]
    if owner in ("national","private"):
        if owner not in owner_grade:continue
        value=owner_grade[owner]["early_grades_1_6" if school=="elementary" else "late_grades_7_9"]
        test(value==old["compulsory_stage_students"],
             f"Source-independent national/private {school}/{owner} not equal to earlier inverse difference")
        total=(old["school_basic_standalone_students"]+value+old["secondary_first_stage_students"])
        test(total==old["published_absenteeism_enrollment"],
             f"{school}/{owner}: original stand-alone + stages != MEXT absenteeism denominator")
        matched.append({"school":school,"owner":owner,
                        "compulsory_stage_direct_original_count":value,
                        "sum_of_all_source_components":total,
                        "published_2022_absenteeism_enrollment":old["published_absenteeism_enrollment"],
                        "matched":total==old["published_absenteeism_enrollment"],
                        "original_source_file_sha256":owner_grade[owner]["original_e_stat_xlsx_sha256"]})
test(len(matched)==4,"All four previously indirect stage components must be independently verified")
test(len(pref_rows)==94,"Exactly two owner workbooks × 47 prefectures required")
overall_direct=4+len(matched)
test(overall_direct==8,"All eight elementary/junior school-ownership source combinations must be directly reconciled")
out={"schema":"c01_fy2022_compulsory_national_private_original_prefecture_grade_qa_v1",
     "recorded_at_jst":NOW,"passed":not err,"checks_total":ncheck,"errors":err,
     "owner_gradewise":owner_grade,
     "source_verified_2017_2024_years":[2022],
     "newly_direct_reconciled_owner_stage_cases":matched,
     "elementary_junior_2022_direct_stage_owner_total":overall_direct,
     "original_prefecture_grade_rows":len(pref_rows),
     "no_rates_or_effect_estimation":True,
     "cross_year_statistical_adoption":"HOLD_2020_2022_THRESHOLD_DISCONTINUITY",
     "do_not_use_unpublished_workbook_all_sector_national_sheet_as_ownership_total":True}
p=META/"c01_fy2022_compulsory_national_private_7_9_direct_prefecture_source_reconciliation_20261201.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
csvpath=META/"c01_fy2022_compulsory_national_private_47pref_grade_original_cells_20261201.csv"
if pref_rows:
    with csvpath.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(pref_rows[0]));writer.writeheader();writer.writerows(pref_rows)
report=DOC/"C01_FY2022_COMPULSORY_NATIONAL_PRIVATE_DIRECT_STAGE_SOURCE_RECONCILIATION_20261201.md"
report.write_text("\n".join(["# C01：2022年度小中学校・設置者別在籍分母の一次原Excel直接対応",
        "",f"記録日時（日本時間）：{NOW}","",
        "e-Stat学校基本調査の原表7（国立）、原表9（私立）の47都道府県別原Excelシートの5行目を照合。",
        "独立した公的原セルとして学年1～9の人数を集計し、義務教育学校前期（1～6年）と後期（7～9年）に分解した。",
        "**原Excel冒頭の「全国」シートの数字は全設置者の合計であり、国立・私立それぞれの合計に転用していない。**",
        "2022年度の小・中別×国公私立・全国計8組のうち、従来直接裏付けできなかった国立・私立4組も独立原表との一致を検証した。",
        "",f"検証：{ncheck}件。不一致：{len(err)}件。判定：{'PASS' if not err else 'FAIL'}。",
        "",f"JSON：`{p.relative_to(ROOT)}`",
        f"都道府県94行：`{csvpath.relative_to(ROOT)}`",
        "","分析制限：2017～2021、2023～2024年度の同一性は未監査。2020～2022年度の30日判定変更による比較断絶は維持。割合・独自時系列・因果評価なし。"])+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"checks":ncheck,"errors":err,
    "prefecture_rows":len(pref_rows),"owners":{k:{"early":v["early_grades_1_6"],"late":v["late_grades_7_9"],"total":v["all_grades"]} for k,v in owner_grade.items()},
    "newly_direct":len(matched),"all_eight":overall_direct},ensure_ascii=False))
if err:raise SystemExit("C01 FY2022 ownership original-source grade reconciliation failed")
