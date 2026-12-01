#!/usr/bin/env python3
"""C01 official municipal original XLSX: enforce stage-owner evidence boundary.

FY2017-20 municipal table5 contains 16 worksheets: Index + 15 reports.
Only the explicitly labelled SYT21550 (all) and SYT21552 (public) are
nine-grade original worksheets. FY2021 table4 and table5 are 48-worksheet
all/public originals. Validate 6 originals and compare all/public national
totals to independently verified published table102 (10 checks from prior QA).
Do not classify all-public residual as a national/private original.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as E
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
R=Path(__file__).resolve().parents[1];M=R/"data/metadata/c01"
N="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OUT=M/"c01_fy2017_2021_municipality_original_grade_owner_scope_boundary_20261201.json"
REPORT=R/"docs/C01_FY2017_2021_MUNICIPAL_ORIGINAL_GRADE_OWNER_SCOPE_BOUNDARY_20261201.md"
def read(n):return json.loads((M/n).read_text(encoding="utf-8"))
old=read("c01_fy2017_2021_municipality_compulsory_grade_original_sources_20261201.json")
fresh=read("c01_fy2017_2021_compulsory_municipality_original_source_archive_20261201.json")
grade=read("c01_fy2017_2021_municipality_vs_published102_original_9grade_source_qa_20261201.json")
gate=read("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json")
checks=0;errors=[];records=[]
def check(x,desc):
    global checks
    checks+=1
    if not x:errors.append(desc)
def source(path,sha,where):
    p=R/path
    check(p.is_file(),where+" source archive missing")
    if not p.is_file():return None
    b=p.read_bytes()
    check(hashlib.sha256(b).hexdigest()==sha,where+" source SHA changed")
    return b
def xlsx(blob, required):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None,"original workbook zip CRC")
        names=[s.get("name") for s in E.fromstring(z.read("xl/workbook.xml")).findall(N+"sheets/"+N+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            ss=E.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in s.iter(N+"t")) for s in ss.findall(N+"si")]
        values={}
        for name in required:
            check(name in names,"original required worksheet "+name+" absent")
            if name not in names:continue
            sheet_index=names.index(name)+1
            root=E.fromstring(z.read("xl/worksheets/sheet%d.xml"%sheet_index))
            cells={}
            for c in root.iter(N+"c"):
                k=c.get("r","")
                m=re.search(r"\d+$",k)
                if not m or int(m.group())>20:continue
                v=c.find(N+"v");raw=v.text if v is not None else None
                if c.get("t")=="s" and raw is not None:raw=shared[int(raw)]
                if c.get("t")=="inlineStr":raw="".join(t.text or "" for t in c.iter(N+"t"))
                if raw is not None:cells[k]=str(raw)
            values[name]=cells
        return names,values
check(old["passed"] is True and old["owner_grade_direct_evidence"] is not None,
      "Prior municipality original acquisition not verified")
check(fresh["passed"] is True and len(fresh["original_workbooks"])==6,
      "Six current original municipal source archives required")
check(grade["passed"] is True and len(grade["comparisons"])==10,
      "Ten all/public original municipal vs published table102 grade comparisons missing")
check(gate["passed"] is True and gate["direct_independent_school_stage_source_cases"]==44,
      "44/64 direct original coverage must not change without national/private cells")
by_original={(r["year"],r["table_number"]):r for r in fresh["original_workbooks"]}
by_old={r["year"]:r for r in old["sources"]}
by_grade={(r["year"],r["owner"]):r for r in grade["comparisons"]}
for year in range(2017,2022):
    if year<2021:
        r=by_original[(year,5)]
        blob=source(r["original_archive_path"],r["original_sha256"],str(year)+"/municipal5")
        oldrec=by_old[year]
        check(r["original_sha256"]==oldrec["source_sha256"],
              str(year)+": independent two municipality archived original checksums differ")
        if blob is None:continue
        names,vals=xlsx(blob,["Index","SYT21550","SYT21552"])
        check(len(names)==16 and names[0]=="Index",str(year)+" municipality original 16-sheet layout changed")
        index=vals.get("Index",{})
        indexed=[]
        for k in range(5,20):
            name=index.get("A"+str(k))
            if not name:continue
            indexed.append({"sheet":name,
                            "report":index.get("C"+str(k),""),
                            "owner_label":index.get("D"+str(k),"")})
        check(len(indexed)==15 and sorted(x["sheet"] for x in indexed)==sorted(names[1:]),
              str(year)+" municipal Index has incomplete sheet names")
        nine=[x for x in indexed if "学年別児童生徒数" in x["report"]]
        check(len(nine)==2 and
              {(x["sheet"],x["owner_label"]) for x in nine}=={("SYT21550","計"),("SYT21552","公立")},
              str(year)+" original grade report owner labels not all/public only")
        direct={}
        for owner,sh in (("all","SYT21550"),("public","SYT21552")):
            cells=vals.get(sh,{})
            title=cells.get("A1","")
            check("義務教育学校" in title and "学年別児童生徒数" in title,
                  str(year)+"/"+owner+" original grade title not verified")
            check(("公立" in title)==(owner=="public"),
                  str(year)+"/"+owner+" grade title owner mismatch")
            val=cells.get("B5")
            check(val is not None and val.isdecimal(),
                  str(year)+"/"+owner+" original B5 grand grade total missing")
            if val is not None and val.isdecimal():
                check(int(val)==by_grade[(year,owner)]["municipal_source_B5_total"],
                      str(year)+"/"+owner+" original grade B5 differs prior independently verified QA")
                direct[owner]={"source_sheet":sh,"original_cell":"B5","headcount":int(val)}
        records.append({"year":year,"source_stat_infid":r["statInfId"],"original_sha256":r["original_sha256"],
                        "source_layout":"16_SHEETS__INDEX_PLUS_15_REPORTS",
                        "indexed_reports":indexed,
                        "grade_owner_directly_published":direct,
                        "national_grade_owner_source_direct":False,
                        "private_grade_owner_source_direct":False,
                        "status":"PASS_GRADE_REPORTS_ALL_PUBLIC_ONLY__NATIONAL_PRIVATE_SOURCE_HOLD"})
    else:
        direct={};originals={}
        for owner,t in (("all",4),("public",5)):
            r=by_original[(2021,t)]
            blob=source(r["original_archive_path"],r["original_sha256"],"2021/"+owner)
            if blob is None:continue
            names,vals=xlsx(blob,["全国"])
            check(len(names)==48 and names[0]=="全国" and len(set(names))==48,
                  "2021 "+owner+" source must contain nationwide plus 47 prefecture worksheets")
            cells=vals.get("全国",{})
            check("学年別児童生徒数" in cells.get("A1","") and
                  ("公立" in cells.get("A1",""))==(owner=="public"),
                  "2021 "+owner+" original grade title/owner mismatch")
            val=cells.get("B5")
            check(val is not None and val.isdecimal(),
                  "2021 "+owner+" national original B5 nonnumeric")
            if val is not None and val.isdecimal():
                check(int(val)==by_grade[(2021,owner)]["municipal_source_B5_total"],
                      "2021 "+owner+" original 9-grade B5 versus published102 failed")
                direct[owner]={"source_sheet":"全国","original_cell":"B5","headcount":int(val)}
            originals[owner]={"statInfId":r["statInfId"],"original_sha256":r["original_sha256"],
                              "sheet_count":len(names)}
        records.append({"year":2021,"source_layout":"48_SHEETS_PER_OWNER_FILE",
                        "source_originals":originals,
                        "grade_owner_directly_published":direct,
                        "national_grade_owner_source_direct":False,
                        "private_grade_owner_source_direct":False,
                        "status":"PASS_TWO_GRADE_FILES_ALL_PUBLIC_ONLY__NATIONAL_PRIVATE_SOURCE_HOLD"})
check(len(records)==5 and sum(len(r["grade_owner_directly_published"]) for r in records)==10,
      "Five years × two directly published owner grade totals required")
check(all(not r["national_grade_owner_source_direct"] and not r["private_grade_owner_source_direct"] for r in records),
      "Residual cannot be promoted to national/private direct original source")
result={"schema":"c01_fy2017_2021_municipal_grade_owner_scope_boundary_v1","recorded_at_jst":NOW,
        "year_source_audits":records,"original_grade_owner_direct_cases":10,
        "missing_national_private_original_grade_owner_cases":10,
        "checks_total":checks,"errors":errors,"passed":not errors,
        "evidence_limit":"ONLY_THE_SIX_SPECIFIC_MUNICIPAL_SOURCE_BOOKS_AUDITED;OTHER_ESTAT_BOOKS_NOT_EXCLUDED",
        "denominator_direct_stage_coverage":"44_OF_64_UNCHANGED__20_HOLDS",
        "rates_or_statistical_analysis":"NOT_PERFORMED"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：2017～2021年市町村別原Excelの学年別設置者区分の厳格監査","",
       "記録日時（日本時間）："+NOW,"",
       "旧表5の原Excel Index・学年別シート2枚と2021年表4/5の原Excelを再読込し、国公私立の対象範囲を調査。",
       "2017～2020年度はSYT21550（全国計）とSYT21552（公立）の原セルのみが学年別児童生徒数として指定される。",
       "2021年度は国立・私立の独立ブックでなく、計と公立の2ブック（各全国＋47都道府県）。",
       "両者の差分を国立・私立の直接原セルとして採用することはできない。",
       "", "| 年度 | 原本構造 | 学年別直接所有区分 | 国立・私立独立原表 |",
       "|---|---|---|---|"]
for r in records:
    lines.append("| %d | %s | 計・公立 | HOLD |"%(r["year"],r["source_layout"]))
lines+=["",f"原本検査：{checks}件、不一致：{len(errors)}件。",
        "照合ゲート44/64、保留20/64を維持。統計分析・不登校率計算は実施しない。",
        "原本照合結果："+str(OUT.relative_to(R))]
if errors:lines+=["","エラー："]+["- "+e for e in errors]
REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":NOW,"checks":checks,"errors":errors,
                  "direct_scope_cases":10,"national_private_stage":"HOLD"},ensure_ascii=False),flush=True)
if errors:raise SystemExit("C01 municipal owner source audit failed")
