#!/usr/bin/env python3
"""C01 independent original table95 47-prefecture owner-school-count audit 2017-2021.

Archives and verifies official source SHA256 and exact original-cell totals.
Old layout: FY2017-2020 row10 F/I/K/AB, prefecture C/F/I/K/AB;
new FY2021 row8 C/F/G/Y, prefecture B/C/F/G/Y.
No school counts are used to substitute for original grade-level enrollment.
"""
import csv,hashlib,json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
META=M/"c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json"
CSV=M/"c01_fy2017_2021_compulsory95_47pref_owner_schoolcount_original_cells_20261201.csv"
REPORT=DOC/"C01_FY2017_2021_COMPULSORY95_FIVE_YEAR_47PREF_OWNER_SCHOOLCOUNT_QA_20261201.md"
old=json.loads((M/"c01_fy2018_2019_compulsory95_prefecture_schoolcount_source_audit_20261201.json").read_text(encoding="utf-8"))
new=json.loads((M/"c01_fy2017_2021_unpublished_owner_grade_listing_and_95_source_audit_20261201.json").read_text(encoding="utf-8"))
gate=json.loads((M/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json").read_text(encoding="utf-8"))
checks=0;errors=[];years=[];regions=[]
def test(ok,reason):
    global checks
    checks+=1
    if not ok:errors.append(reason)
def original(path,digest,reason):
    p=ROOT/path
    test(p.is_file(),reason+": file missing")
    if p.is_file(): test(hashlib.sha256(p.read_bytes()).hexdigest()==digest,reason+": SHA256 changed")
def value(c,k,reason):
    v=c.get(k)
    test(v is not None and str(v).isdecimal(),reason+": missing integer original cell "+k+" "+str(v))
    return int(v) if v is not None and str(v).isdecimal() else None
test(old["passed"] is True and old["integrity_checks"]>=217 and not old["errors"],"FY2018/19 direct original source95 audit not PASS")
test(new["passed"] is True and new["checks"]>=24 and not new["errors"],"FY2017/20/21 source95 archive not PASS")
test(gate["passed"] is True and gate["direct_independent_school_stage_source_cases"]==44,"Independent 44/64 stage source gate changed")
byold={r["year"]:r for r in old["source_workbooks"]}
bynew={r["year"]:r for r in new["table95_originals"]}
EXPECTED={
2017:{"all":48,"national":2,"public":46,"private":0},
2018:{"all":82,"national":2,"public":80,"private":0},
2019:{"all":94,"national":3,"public":91,"private":0},
2020:{"all":126,"national":4,"public":121,"private":1},
2021:{"all":151,"national":5,"public":145,"private":1}}
for year in range(2017,2022):
    original_rows=[]
    if year in byold:
        src=byold[year]
        test(src["status"].startswith("ORIGINAL_XLSX_ARCHIVED"),str(year)+": original table95 not PASS")
        original(src["archive_path"],src["original_sha256"],str(year))
        national=src["owner_school_counts_original_F10_I10_K10_AB10"]
        for r in src["prefecture_source_rows"]:
            original_rows.append({"year":year,"prefecture":r["prefecture"],"source_row":r["source_row"],
              "all":r["total_school_count"],"national":r["national_school_count"],
              "public":r["public_school_count"],"private":r["private_school_count"],
              "source_workbook_sha256":src["original_sha256"]})
        statid=src["official_stat_infid"];digest=src["original_sha256"]
        original_cells={"all":"95!F10","national":"95!I10","public":"95!K10","private":"95!AB10"}
    else:
        src=bynew[year]
        test(src["status"]=="PASS_ARCHIVED_ORIGINAL_TABLE95_SOURCE_ONLY",str(year)+": new original table95 not PASS")
        original(src["archive_path"],src["sha256"],str(year))
        test(len(src["worksheets"])==1 and src["worksheets"][0]["name"]=="95",
             str(year)+": original table95 single-sheet identity wrong")
        c=src["worksheets"][0]["cells"]
        if year==2021:
            test(c.get("A8")=="令和3年度" and c.get("B8")=="計","2021: official source row8 current year not recognized")
            cols={"all":"C","national":"F","public":"G","private":"Y"}
            headrow=8;namecol="B";firstrow=9;lastrow=55
        else:
            test(("29" if year==2017 else "令和2") in c.get("B10",""),str(year)+": official current year row10 invalid")
            cols={"all":"F","national":"I","public":"K","private":"AB"}
            headrow=10;namecol="C";firstrow=12;lastrow=72
        national={owner:value(c,col+str(headrow),str(year)+"/national/"+owner) for owner,col in cols.items()}
        for ix in range(firstrow,lastrow+1):
            name=c.get(namecol+str(ix))
            if not name:continue
            vals={owner:value(c,col+str(ix),str(year)+"/"+name+"/"+owner)
                  for owner,col in cols.items() if owner!="private"}
            private_cell=cols["private"]+str(ix)
            private_raw=c.get(private_cell)
            derived=False
            if year==2021 and ix==15 and name=="福島県" and private_raw is None:
                # Primary XLSX has no private Y15 source value. Preserve absence;
                # arithmetic can uniquely infer zero from C15=6,F15=0,G15=6.
                inferred=vals["all"]-vals["national"]-vals["public"]
                test(inferred==0 and vals["all"]==6 and vals["national"]==0 and vals["public"]==6,
                     "2021/Fukushima: owner residual not the documented zero")
                vals["private"]=inferred
                derived=True
            else:
                vals["private"]=value(c,private_cell,str(year)+"/"+name+"/private")
            if all(v is not None for v in vals.values()):
                original_rows.append({"year":year,"prefecture":name,"source_row":ix,**vals,
                 "source_workbook_sha256":src["sha256"],
                 "private_original_cell_status":"ARITHMETIC_INFERRED_BLANK_CELL" if derived else "DIRECT_ORIGINAL_NUMERIC"})
        statid=src["statInfId"];digest=src["sha256"]
        original_cells={owner:"95!"+col+str(headrow) for owner,col in cols.items()}
    test(national==EXPECTED[year],str(year)+": national official school-owner totals differ from historical expectation "+str(national))
    test(len(original_rows)==47 and len({r["prefecture"] for r in original_rows})==47,
         str(year)+": not exactly 47 unique original prefecture rows")
    for p in original_rows:
        test(p["all"]==p["national"]+p["public"]+p["private"],
             str(year)+"/"+p["prefecture"]+": owner count additivity wrong")
        test(all(isinstance(p[o],int) and p[o]>=0 for o in ("all","national","public","private")),
             str(year)+"/"+p["prefecture"]+": source row integer invalid")
    for owner in ("all","national","public","private"):
        test(sum(p[owner] for p in original_rows)==national[owner],
             str(year)+"/"+owner+": prefecture totals != national original source cells")
    years.append({"year":year,"official_stat_inf_id":statid,"original_sha256":digest,
                  "original_total_cells":original_cells,"owner_school_count":national,
                  "prefecture_original_source_rows":len(original_rows),
                  "population_not_in_this_table":"GRADE_LEVEL_PUPIL_ENROLLMENT"})
    regions.extend(original_rows)

test(len(regions)==235 and len(years)==5,"Five-year 47 prefecture count audit incomplete")
test([r["owner_school_count"]["private"] for r in years]==[0,0,0,1,1],
     "FY2017-21 private compulsory school original count onset unexpectedly changed")
result={"schema":"c01_fy2017_2021_compulsory95_47pref_ownership_source_v1",
        "recorded_at_jst":NOW,"years":years,"source_prefecture_rows":len(regions),
        "source_checks":checks,"errors":errors,"passed":not errors,
        "ownership_scope":"SCHOOL_COUNTS_NOT_STUDENT_OR_GRADE_CELLS",
        "private_school_counts_by_year":{"2017":0,"2018":0,"2019":0,"2020":1,"2021":1},
        "source_grade_adoption":"HOLD_NO_NATIONAL_PRIVATE_GRADE_PRIMARY_SOURCE",
        "original_blank_owner_cells":[{"year":2021,"prefecture":"福島県","cell":"95!Y15",
          "original_value":None,"inferred_count":0,"reason":"ORIGINAL_BLANK__OWNER_TOTAL_MINUS_NATIONAL_MINUS_PUBLIC"}],
        "count_direct_original_owner_cells":len(regions)*4-1,
        "count_original_blank_derived_cells":1,
        "coverage_44_of_64":"UNCHANGED","statistical_analysis":"NOT_PERFORMED"}
META.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
with CSV.open("w",encoding="utf-8",newline="") as f:
    header=["year","prefecture","source_row","all","national","public","private","source_workbook_sha256","private_original_cell_status"]
    writer=csv.DictWriter(f,fieldnames=header)
    writer.writeheader()
    writer.writerows([{**r,"private_original_cell_status":r.get("private_original_cell_status","DIRECT_ORIGINAL_NUMERIC")} for r in regions])
lines=["# C01：2017～2021年度義務教育学校表95の47都道府県・設置者別学校数",
       "",f"記録日時（日本時間）：{NOW}","",
       "e-Statの5年度5原Excelを保存SHA256で検証し、原表95の47都道府県×5年度の学校数を原セルと照合。2021年度福島県の私立Y15のみ原セル空欄で、全国計－国立－公立から0校を算術補完。独立原セルとの同一視は禁止。",
       "FY2017～2020は10行目F/I/K/AB、FY2021は8行目C/F/G/Yの原セルを照合。",
       "", "| 年度 | 計 | 国立 | 公立 | 私立 | 元Excel ID |",
       "|---|---:|---:|---:|---:|---|"]
for y in years:
    a=y["owner_school_count"]
    lines.append(f"| {y['year']} | {a['all']} | {a['national']} | {a['public']} | {a['private']} | {y['official_stat_inf_id']} |")
lines+=["",f"原本検査：{checks}件、不一致：{len(errors)}件。地方47行×5年度＝235原データ行（うち私立1セルのみ原本空欄・算術補完）。",
        "**私立義務教育学校が2017～19年度0校、2020～21年度1校という変化を原本で確認した。**",
        "ただし表95は学校数であり、私立・国立の学年別在籍者の直接原セルではない。",
        "在籍分母の独立原本照合は44/64を維持し、不登校率・統計分析・因果推定は保留。",
        "原本監査JSON："+str(META.relative_to(ROOT)),
        "47都道府県原セルCSV："+str(CSV.relative_to(ROOT))]
if errors:lines+=["","未解決："]+["- "+e for e in errors]
REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"passed":result["passed"],"checks":checks,"errors":errors,
                  "source_prefecture_rows":len(regions),"school_counts":years},ensure_ascii=False))
if errors:raise SystemExit("five-year independent table95 source verification failed")
