#!/usr/bin/env python3
"""Independent C01 2017–21 municipality vs official published table102
grade 1–9 owner all/public primary-source cross-reconciliation.

Both are separately published original government Excel files and separately
archived SHA256-verifiable bytes. Municipal bundled SYT21550/SYT21552 for
2017–2020 and 48-prefectorial FY2021 table4/5 must match FY2017–21 published
table102 original row by each 9 grades & sex.

All/public grades are explicitly original. National/private are not separately
in this municipality source; differences are NOT independently direct and the
44/64 school-stage source gate cannot be upgraded by this result alone.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as E
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/c01"
OUT=META/"c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2021_MUNICIPAL_VS_TABLE102_ORIGINAL_9GRADE_RECONCILIATION_20261201.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
col=lambda n:chr(64+n) if n<=26 else chr(64+(n-1)//26)+chr(65+(n-1)%26)
checks=0;errors=[];cases=[]
def j(name):return json.loads((META/name).read_text(encoding="utf-8"))
def test(ok,reason):
    global checks
    checks+=1
    if not ok:errors.append(reason)
def original(path,expected_sha,source):
    p=ROOT/path;test(p.is_file(),source+": original workbook absent")
    if not p.is_file():raise ValueError(source+" original file missing")
    blob=p.read_bytes();test(hashlib.sha256(blob).hexdigest()==expected_sha,source+": original sha mismatch")
    return blob
def source_sheet(blob,name):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        test(z.testzip() is None,name+" invalid original XLSX CRC")
        names=[s.get("name") for s in E.fromstring(z.read("xl/workbook.xml")).findall(NS+"sheets/"+NS+"sheet")]
        test(name in names,name+" missing original worksheet")
        if name not in names:raise ValueError("missing original sheet "+name)
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=E.fromstring(z.read("xl/sharedStrings.xml"))
            strings=["".join(t.text or "" for t in si.iter(NS+"t")) for si in root.findall(NS+"si")]
        root=E.fromstring(z.read("xl/worksheets/sheet%d.xml"%(names.index(name)+1)))
        cells={}
        for el in root.iter(NS+"c"):
            ref=el.get("r","")
            m=re.search(r"\d+$",ref)
            if not m or int(m.group())>10:continue
            v=el.find(NS+"v");raw=v.text if v is not None else None
            if el.get("t")=="inlineStr":raw="".join(t.text or "" for t in el.iter(NS+"t"))
            if el.get("t")=="s" and raw is not None:raw=strings[int(raw)]
            if raw is not None:cells[ref]=str(raw)
        return cells
def integer(c,ref,source):
    raw=c.get(ref)
    test(raw is not None and raw.isdecimal(),source+": non-integer original "+ref+"="+str(raw))
    return int(raw) if raw is not None and raw.isdecimal() else None

archive=j("c01_fy2017_2021_municipality_compulsory_grade_original_sources_20261201.json")
comp2017=j("c01_fy2017_compulsory102_original_direct_owner_source_20261201.json")
comp2018=j("c01_fy2018_compulsory102_official_original_stage_qa_20261201.json")
comp2019=j("c01_fy2019_school_basic_48_75_102_direct_stage_source_qa_20261201.json")
comp2020=j("c01_fy2017_2021_school_basic_seven_exact_id_original_sha_archive_20261201.json")
gate=j("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json")
test(archive["passed"] and archive["source_workbooks"]==6 and not archive["errors"],"municipal original six source archive invalid")
test(gate["passed"] and gate["direct_independent_school_stage_source_cases"]==44,"44/64 original stage gate changed")
munimap={(s["year"],"all" if s["year"]<=2020 or s["table_number"]==4 else "public"):s for s in archive["sources"] if s["year"]==2021}
for s in archive["sources"]:
    if s["year"]<=2020:munimap[(s["year"],"bundle")]=s
compmap={}
compmap[2017]=(comp2017["original_archive_path"],comp2017["original_sha256"])
compmap[2018]=(comp2018["original_archive_path"],comp2018["original_sha256"])
src19=next(x for x in comp2019["originals"] if x["table"]==102)
compmap[2019]=(src19["archive_path"],src19["original_sha256"])
for y in (2020,2021):
    c=next(x for x in comp2020["entries"] if x["fiscal_year"]==y and x["school"]=="compulsory_education")
    compmap[y]=(c["archive_path"],c["original_sha256"])
for year in range(2017,2022):
    reference=original(*compmap[year],source=str(year)+"/published102")
    if year<=2020:
        mon=munimap[(year,"bundle")]
        bundle=original(mon["original_archive_path"],mon["source_sha256"],str(year)+"/municipal5")
    for owner in ("all","public"):
        if year<=2020:
            sheet="SYT21550" if owner=="all" else "SYT21552"
            municipal_cells=source_sheet(bundle,sheet)
            check_title="義務教育学校"
        else:
            mon=munimap[(year,owner)]
            municipal_blob=original(mon["original_archive_path"],mon["source_sha256"],str(year)+"/municipal/"+owner)
            sheet="全国"
            municipal_cells=source_sheet(municipal_blob,sheet)
            check_title="義務教育学校"
        test(check_title in municipal_cells.get("A1","") and "学年別児童生徒数" in municipal_cells.get("A1",""),
             f"{year}/{owner}: municipality title not student grades")
        owner_title=municipal_cells.get("A1","")
        test(("公立" in owner_title) if owner=="public" else ("公立" not in owner_title),
             f"{year}/{owner}: municipal owner title mismatch")
        pub_sheet="102(2-1)" if owner=="all" else "102(2-2)"
        published_cells=source_sheet(reference,pub_sheet)
        public_row="6" if year==2021 else "9"
        expected_total=integer(published_cells,("C6" if year==2021 else "F9"),f"{year}/{owner}/102")
        expected_male=integer(published_cells,("D6" if year==2021 else "G9"),f"{year}/{owner}/102")
        expected_female=integer(published_cells,("E6" if year==2021 else "H9"),f"{year}/{owner}/102")
        total=integer(municipal_cells,"B5",f"{year}/{owner}/mun")
        male=integer(municipal_cells,"C5",f"{year}/{owner}/mun")
        female=integer(municipal_cells,"D5",f"{year}/{owner}/mun")
        test(total==expected_total and male==expected_male and female==expected_female,
             f"{year}/{owner}: municipality grade total/sex != independently published table102")
        municipal_grade=[]
        published_grade=[]
        for i in range(9):
            mn=4+i*3
            gp=integer(municipal_cells,col(mn+1)+"5",f"{year}/{owner}/mun/g{i+1}")
            mp=integer(municipal_cells,col(mn+2)+"5",f"{year}/{owner}/mun/g{i+1}/M")
            fp=integer(municipal_cells,col(mn+3)+"5",f"{year}/{owner}/mun/g{i+1}/F")
            if year==2021:
                a=6+i*2
            else:a=9+i*2
            male_ref=integer(published_cells,col(a)+public_row,f"{year}/{owner}/102/g{i+1}/M")
            female_ref=integer(published_cells,col(a+1)+public_row,f"{year}/{owner}/102/g{i+1}/F")
            test(gp==mp+fp,f"{year}/{owner}/municipal grade {i+1}: total not sex sum")
            test(mp==male_ref and fp==female_ref,
                 f"{year}/{owner}/grade {i+1}: municipality grade-sex != published102")
            municipal_grade.append({"grade":i+1,"total":gp,"male":mp,"female":fp,
                                    "municipal_grade_cells":[col(mn+1)+"5",col(mn+2)+"5",col(mn+3)+"5"],
                                    "published_grade_cells":[col(a)+public_row,col(a+1)+public_row]})
        test(sum(g["total"] for g in municipal_grade)==total,
             f"{year}/{owner}: source grade totals do not match row5")
        test(sum(g["male"] for g in municipal_grade)==male and sum(g["female"] for g in municipal_grade)==female,
             f"{year}/{owner}: source grades sexes do not add up")
        cases.append({"year":year,"owner":owner,"municipal_source_id":mon["original_stat_inf_id"],
                      "municipal_original_sha256":mon["source_sha256"],
                      "published_table102_original_sha256":compmap[year][1],
                      "municipal_source_sheet":sheet,"published_sheet":pub_sheet,
                      "municipal_source_B5_total":total,
                      "published102_total":expected_total,
                      "municipal_early_grades1_6":sum(g["total"] for g in municipal_grade[:6]),
                      "municipal_late_grades7_9":sum(g["total"] for g in municipal_grade[6:]),
                      "nine_grade_source_cells":municipal_grade,
                      "source_provenance":"TWO_SEPARATELY_PUBLISHED_ORIGINAL_XLSX_ALL_OR_PUBLIC",
                      "source_direct_independent_owner":"all_or_public_only",
                      "status":"PASS_INDEPENDENT_MUNICIPAL_VS_PUBLISHED102_ORIGINAL_RECONCILIATION"
                                if not errors else "HOLD_SOURCE_ERROR"})
test(len(cases)==10,"Need all ten 2017-2021 owners all/public grade comparisons")
out={"schema":"c01_fy2017_2021_municipality_vs_published102_9grade_originals_v1",
     "recorded_at_jst":NOW,"comparisons":cases,
     "original_grade_year_owner_cases":len(cases),"original_grade_cells_per_source":9,
     "source_checks":checks,"errors":errors,"passed":not errors,
     "national_private_owner_grade_original_direct":"HOLD_NO_OWNER_SPECIFIC_GRADE_ROWS",
     "independent_stage_coverage":"44_OF_64_UNCHANGED",
     "rate_and_causal_analysis":"NOT_PERFORMED"}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01・2017～2021年度 市町村別原Excel vs 報告書掲載表102 9学年照合",
       "",f"記録日時（日本時間）：{NOW}","",
       "市町村別集計の公表原本を、別原本の学校基本調査表102の全国計・公立と、男女×9学年ごとに照合。",
       "2017～2020は一括原ExcelのSYT21550/SYT21552、2021は市町村別学年別原Excel4（計）/5（公立）。",
       "| 年度 | 設置者 | 市町村原本総人数 | 第1～6学年 | 第7～9学年 |",
       "|---|---|---:|---:|---:|"]
for x in cases:
    lines.append(f"| {x['year']} | {x['owner']} | {x['municipal_source_B5_total']:,} | {x['municipal_early_grades1_6']:,} | {x['municipal_late_grades7_9']:,} |")
lines+=["",f"原本比較 {checks}件、不一致 {len(errors)}件。","各年度の国立・私立の直接原Excel学年セルは、この全国計・公立資料には掲載されない。",
        "**C01学校段階別直接照合44/64・20区分HOLDは変更しない。**",
        "分析保留：不登校判定定義の年度跨ぎ調整と政策効果推定。",
        "監査JSON："+str(OUT.relative_to(ROOT))]
if errors:lines+=["","監査問題："]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
if errors:raise SystemExit("Municipal original-vs-table102 nine-grade source discrepancy")
