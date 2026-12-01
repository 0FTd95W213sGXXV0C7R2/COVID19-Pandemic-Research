#!/usr/bin/env python3
"""C01 2023–2024 elementary/junior source denominator QA, four original e-Stat tables/year.

Verifies source XLSX SHA256, national/public school-stage original cells,
national/public/private/all standalone school counts, secondary school early
stage by owner, and arithmetic against separately published C01 denominators.
Never treats owner-implied compulsory grade values as independent source cells.
"""
import csv,hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
ARCH=json.loads((M/"c01_fy2023_2024_school_basic_48_75_102_original_archive_20261201.json").read_text(encoding="utf-8"))
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    earlier=list(csv.DictReader(f))
with (M/"c01_fy2024_school_enrollment_and_nonattendance_original_table_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    latest=list(csv.DictReader(f))
checks=0;errors=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
def decode_source(original):
    p=ROOT/original["archive_path"]
    check(p.is_file(),f"{p} not archived")
    if not p.is_file():return {}
    b=p.read_bytes()
    check(hashlib.sha256(b).hexdigest()==original["original_sha256"],
          f"{p}: SHA256 mismatch from archived original")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        check(z.testzip() is None,f"{p}: corrupt XLSX original")
        ss=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall(NS+"si"):
                ss.append("".join(t.text or "" for t in si.iter(NS+"t")))
        book=ET.fromstring(z.read("xl/workbook.xml"))
        sheetnames=[x.get("name") for x in book.findall(NS+"sheets/"+NS+"sheet")]
        check(sheetnames==original["sheets"],f"{p}: sheet names changed")
        values={}
        for i,name in enumerate(sheetnames,1):
            sheet=f"xl/worksheets/sheet{i}.xml"
            if sheet not in z.namelist():continue
            root=ET.fromstring(z.read(sheet));cells={}
            for c in root.iter(NS+"c"):
                coord=c.get("r","");m=re.search(r"\d+$",coord)
                if not m or int(m.group())>8:continue
                v=c.find(NS+"v");val=v.text if v is not None else None
                if c.get("t")=="inlineStr":
                    inline=c.find(NS+"is")
                    val="".join(t.text or "" for t in inline.iter(NS+"t")) if inline is not None else val
                if val is not None and c.get("t")=="s":
                    val=ss[int(val)] if val.isdecimal() and int(val)<len(ss) else None
                if val is not None:cells[coord]=str(val)
            values[name]=cells
        return values

source={(int(e["fiscal_year"]),e["school_type"]):e for e in ARCH["entries"]}
check(ARCH["complete"] is True and len(source)==8,"Need eight archived FY2023–24 originals")
books={key:decode_source(item) for key,item in source.items()}
owners=("all","national","public","private")
records=[]
for year in (2023,2024):
    owner_school={}
    for school,num in (("elementary","48"),("junior_high","75")):
        src=books.get((year,school),{})
        owner_school[school]={}
        for idx,owner in enumerate(owners,1):
            sheet=f"{num}(4-{idx})"
            cell=src.get(sheet,{}).get("C6")
            check(cell is not None and cell.isdecimal(),
                  f"{year}/{school}/{owner}: missing original {sheet}!C6")
            owner_school[school][owner]=int(cell) if cell and cell.isdecimal() else None
        if all(v is not None for v in owner_school[school].values()):
            check(sum(owner_school[school][o] for o in owners[1:])==owner_school[school]["all"],
                  f"{year}/{school}: original national+public+private does not sum")
    stages={}
    src=books.get((year,"compulsory_education"),{})
    for owner,sheet in (("all","102(2-1)"),("public","102(2-2)")):
        v=src.get(sheet,{})
        check(v.get("C6") is not None and v["C6"].isdecimal(),
              f"{year}/{owner}: compulsory school total missing")
        def nums(cols):
            arr=[v.get(c+"6") for c in cols]
            check(all(x is not None and x.isdecimal() for x in arr),
                  f"{year}/{owner}: missing compulsory grade count")
            return sum(int(x) for x in arr) if all(x is not None and x.isdecimal() for x in arr) else None
        early=nums("FGHIJKLMNOPQ")
        late=nums("RSTUVW")
        total=int(v["C6"]) if v.get("C6","").isdecimal() else None
        check(early is not None and late is not None and early+late==total,
              f"{year}/{owner}: original compulsory 9-grade summation mismatch")
        stages[owner]={"early_1_to_6":early,"late_7_to_9":late,
                       "source_sheet":sheet,"source_grade_cells":[c+"6" for c in "FGHIJKLMNOPQRSTUVW"]}
    secondary={}
    src=books.get((year,"secondary_school_early"),{})
    for idx,owner in enumerate(owners,1):
        sheet=f"181(4-{idx})"
        cell=src.get(sheet,{}).get("C6")
        check(cell is not None and cell.isdecimal(),
              f"{year}/{owner}: missing secondary early original {sheet}!C6")
        secondary[owner]={"value":int(cell) if cell and cell.isdecimal() else None,
                          "source":sheet+"!C6"}
    if all(v["value"] is not None for v in secondary.values()):
        check(sum(secondary[o]["value"] for o in owners[1:])==secondary["all"]["value"],
              f"{year}: secondary-school early owner sum mismatch")
    for school in ("elementary","junior_high"):
        rowset=[r for r in (earlier if year==2023 else latest)
                if int(r["fiscal_year"])==year and r["school_type"]==school]
        check(len(rowset)==4,f"{year}/{school}: expected four C01 original owner counts")
        published={r["school_ownership"]:int(r["enrolled_original_headcount"] if year==2023 else
                                              r["students_enrolled_on_reference_date"])
                   for r in rowset}
        implied={}
        for owner in owners:
            school_only=owner_school[school].get(owner)
            sec=secondary[owner]["value"] if school=="junior_high" else 0
            official=published.get(owner)
            needed=official-school_only-sec if (official is not None and school_only is not None and sec is not None) else None
            kind="early_1_to_6" if school=="elementary" else "late_7_to_9"
            direct=stages[owner][kind] if owner in stages else None
            if direct is not None:
                check(needed==direct,f"{year}/{school}/{owner}: original school + original stage != C01")
            else:
                check(needed is not None and needed>=0,
                      f"{year}/{school}/{owner}: impossible nonpublic implied stage")
            implied[owner]=needed
            records.append({"fiscal_year":year,"school_type":school,"school_ownership":owner,
                "standalone_school_basic_original":school_only,
                "compulsory_stage_direct_original":direct,
                "compulsory_stage_implied_from_C01_not_independent":needed if direct is None else None,
                "secondary_school_early_original":sec,
                "C01_absenteeism_table_enrollment_original":official,
                "source_all_components_independent":direct is not None,
                "original_school_stage_and_C01_match":needed==direct if direct is not None else None,
                "grade_source_status":"DIRECT_ESTATED_COMPULSORY_GRADE_CELLS" if direct is not None else "HOLD_COMPULSORY_NATIONAL_PRIVATE_GRADE_SOURCE_NOT_YET_ACQUIRED",
                "adoption":"HOLD_CROSS_YEAR_LONG_ABSENCE_DEFINITION"})
        if all(v is not None for v in implied.values()):
            check(implied["all"]==sum(implied[o] for o in owners[1:]),
                  f"{year}/{school}: derived compulsory grade owner subtotal inconsistency")
            check(implied["national"]+implied["private"]==implied["all"]-implied["public"],
                  f"{year}/{school}: implied remaining nonpublic stage difference")
if len(records)==16:
    check(sum(r["source_all_components_independent"] for r in records)==8,
          "Expected 8 direct all/public component matches, 8 nonpublic pending")
    check(all(r["original_school_stage_and_C01_match"] is True for r in records
              if r["source_all_components_independent"]),
          "Direct original stage sources do not match all 2023/2024 C01 counts")
out={"schema":"c01_2023_2024_school_basic_stage_source_owner_reconciliation_v1",
     "recorded_at_jst":NOW,"source_workbooks":8,"owner_rows":records,
     "direct_owner_school_cases":sum(r["source_all_components_independent"] for r in records),
     "indirect_owner_school_cases":sum(not r["source_all_components_independent"] for r in records),
     "checks_total":checks,"errors":errors,"passed":not errors,
     "source_scope":"School Basic Survey 2023/2024 original Excel 48/75/102/181; C01 original MEXT PDFs",
     "analysis_gate":"HOLD_CROSS_YEAR_DEFINITIONS_AND_NATIONAL_PRIVATE_COMPULSORY_STAGE"}
p=M/"c01_fy2023_2024_elementary_junior_ownership_school_stage_source_reconciliation_20261201.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# C01 2023・2024年度小中学校の在籍分母・学校段階別一次原Excel照合","",
     f"記録日時（日本時間）：{NOW}", "",
     f"公式原Excel 8表、原セル検査 {checks}件、エラー {len(errors)}件。判定：{'PASS' if not errors else 'HOLD'}。",
     f"全国・公立の該当課程を含めた分母直接照合：{out['direct_owner_school_cases']} / 16組。",
     f"国立・私立の義務教育学校前期・後期課程の直接原表をさらに必要とする組：{out['indirect_owner_school_cases']}。",
     "各学校種単独の設置者別C6、義務教育学校前後期、前期中等教育学校C6を公式原Excelから照合。",
     "逆算された設置者別の義務教育学校課程人数は、直接原表値として採用しない。","",
     "一次表の掲載一覧： https://www.e-stat.go.jp/stat-search/files?toukei=00400001&tstat=000001011528",
     "SHA256付き原本一覧： data/metadata/c01/c01_fy2023_2024_school_basic_48_75_102_original_archive_20261201.json",
     "機械可読の原セルと状態： "+str(p.relative_to(ROOT)),
     "2020～2022年度の30日判定基準の差、過年度範囲の未照合、因果・統計分析禁止は従来どおり。",
     "", "検出事項："]+([f"- {e}" for e in errors] if errors else ["- なし"])
(DOC/"C01_FY2023_2024_ELEMENTARY_JUNIOR_SCHOOL_STAGE_PRIMARY_OWNER_AUDIT_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"direct":out["direct_owner_school_cases"],
                 "indirect":out["indirect_owner_school_cases"],
                 "checks":checks,"errors":errors},ensure_ascii=False))
if errors:raise SystemExit("C01 original 2023–24 school owner source QA FAILED")
