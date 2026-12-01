#!/usr/bin/env python3
"""C01 FY2017/FY2020/FY2021 official table181 original owner + stage QA.

Acquisition metadata holds the source-verified row and SHA; the old and new
table181 layouts have different current-year data cells:
FY2017 and FY2020 2 sheets, F9 all/public and W9 national/private.
FY2021 4 sheets, C6 all/national/public/private (table181 only). Compulsory102 late
grades 7-9: FY2017/2020 columns U:Z row9; FY2021 columns R:W row6.
No national/private compulsory direct-grade adoption or rate calculation.
"""
import csv,hashlib,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OUT=M/"c01_fy2017_2020_2021_secondary181_legacy_new_direct_stage_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2020_2021_SECONDARY181_LEGACY_NEW_STAGE_RECONCILIATION_20261201.md"
def j(path):return json.loads((M/path).read_text(encoding="utf-8"))
src=j("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
legacy=j("c01_fy2017_2020_2021_seven_original_school_stage_reconciliation_20261201.json")
arch=j("c01_fy2017_2021_school_basic_seven_exact_id_original_sha_archive_20261201.json")
comp2017=j("c01_fy2017_compulsory102_original_direct_owner_source_20261201.json")
source75_2021=j("c01_fy2021_junior75_original_four_owner_source_audit_20261201.json")
checks=0;errors=[];out=[]
def test(ok,why):
    global checks
    checks+=1
    if not ok:errors.append(why)
def numeric(d,k,where):
    val=d.get(k)
    test(val is not None and val.isdecimal(),where+"/"+k+": expected source integer")
    return int(val) if val is not None and val.isdecimal() else None
def sha(path,digest,where):
    p=ROOT/path
    test(p.is_file(),where+": original missing")
    if p.is_file():test(hashlib.sha256(p.read_bytes()).hexdigest()==digest,where+": SHA256 mismatch")
byarch={(x["fiscal_year"],x["school"]):x for x in arch["entries"]}
byold={(x["year"],x["school_type"],x["ownership"]):x for x in legacy["original_school_only_and_direct_compulsory_scope"]}
by2017={x["school_ownership"]:x for x in comp2017["owner_direct_cases"]}
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    p={(int(x["fiscal_year"]),x["school_type"],x["school_ownership"]):int(x["enrolled_original_headcount"]) for x in csv.DictReader(f)}
test(src["passed"] and len(src["sources"])==3 and not src["errors"],"Secondary three original source archive QA not PASS")
test(legacy["passed"] and arch["all_complete"],"Legacy primary original sources not PASS")
test(comp2017["status"]=="PASS_DIRECT_SOURCE_2017_ELEMENTARY_ALL_PUBLIC","2017 compulsory source not PASS")
test(source75_2021["passed"] and source75_2021["status"]=="PASS_FY2021_TABLE75_ORIGINAL_FOUR_OWNER_SOURCES", "2021 original 75 source not PASS")
sha(source75_2021["archive_path"],source75_2021["original_sha256"],"2021/75")
for srcbook in src["sources"]:
    year=srcbook["year"];scope=str(year)
    sha(srcbook["archive_path"],srcbook["original_sha256"],scope+"/181")
    ss=srcbook["sheets"]
    owners={}
    if year==2021:
        test([x["sheet"] for x in ss]==["181(4-1)","181(4-2)","181(4-3)","181(4-4)"],scope+" original new owner sheets")
        for name,sheet in zip(("all","national","public","private"),ss):
            c=sheet["first12"]
            test("令和3" in c.get("A6","") and c.get("B6")=="計",scope+"/"+name+" source year6")
            total=numeric(c,"C6",scope+"/"+name)
            if total is not None:
                grades=[numeric(c,k+"6",scope+"/"+name) for k in ("F","G","H","I","J","K","L","M","N")]
                if all(x is not None for x in grades):
                    test(grades[0]+grades[3]+grades[6]==total,scope+"/"+name+" grade total mismatch")
                    test(grades[1]+grades[2]==grades[0] and grades[4]+grades[5]==grades[3] and grades[7]+grades[8]==grades[6],scope+"/"+name+" grade sex mismatch")
            owners[name]=total
    else:
        test([x["sheet"] for x in ss]==["181(2-1)","181(2-2)"],scope+" original old owner sheets")
        a,b=ss[0]["first12"],ss[1]["first12"]
        for name,cell,c in (("all","F9",a),("national","W9",a),("public","F9",b),("private","W9",b)):
            owner=numeric(c,cell,scope+"/"+name)
            owners[name]=owner
            if owner is None:continue
            if cell=="F9":
                test(numeric(c,"G9",scope)+numeric(c,"H9",scope)==owner,scope+"/"+name+" sex original mismatch")
                test(sum(numeric(c,k+"9",scope) for k in ("I","L","O"))==owner,scope+"/"+name+" grade original mismatch")
            else:
                test(numeric(c,"X9",scope)+numeric(c,"Y9",scope)==owner,scope+"/"+name+" sex original mismatch")
                test(sum(numeric(c,k+"9",scope) for k in ("Z","AC","AF"))==owner,scope+"/"+name+" grade original mismatch")
    test(all(isinstance(v,int) for v in owners.values()) and owners["all"]==owners["national"]+owners["public"]+owners["private"],scope+" original ownership balance")
    if year==2017:
        sha(comp2017["original_archive_path"],comp2017["original_sha256"],scope+"/102")
    else:
        comp=byarch[(year,"compulsory_education")]
        sha(comp["archive_path"],comp["original_sha256"],scope+"/102")
    jr=byarch.get((year,"junior_high"))
    if jr:sha(jr["archive_path"],jr["original_sha256"],scope+"/75")
    for owner in ("all","public"):
        if year==2017:
            late=int(by2017[owner]["compulsory_late_source"])
        else:
            sheet=byarch[(year,"compulsory_education")]["sheets"][0 if owner=="all" else 1]
            vals=sheet["first10"]
            grade_cols=("U","V","W","X","Y","Z") if year==2020 else ("R","S","T","U","V","W")
            row="9" if year==2020 else "6"
            late=sum(numeric(vals,col+row,scope+"/102/"+owner) for col in grade_cols)
        old=byold.get((year,"junior_high",owner))
        if old is not None:
            school_only=old["source_school_only"]
        else:
            # 2021 original table75: four owner worksheets. The current
            # FY2021 total is C7; C6 is the prior-year FY2020 value.
            test(year==2021,scope+": unexpected missing legacy junior75 record")
            sh=source75_2021["sheets"][0 if owner=="all" else 2]
            cell=sh["first9"]
            test(cell.get("A7","").startswith("令和3") and cell.get("B7")=="計",
                 scope+"/75/"+owner+": current-year original row7 not verified")
            school_only=numeric(cell,"C7",scope+"/75/"+owner)
            test(school_only==source75_2021["owner_total_c7"][owner],
                 scope+"/75/"+owner+": original archived source cell mismatch")
        direct=school_only+late+owners[owner]
        census=p[(year,"junior_high",owner)]
        test(direct==census,scope+"/junior_high/"+owner+": original components mismatch "+str(direct)+" vs "+str(census))
        out.append({"year":year,"school_type":"junior_high","ownership":owner,
                    "original_school75_headcount":school_only,
                    "original_compulsory102_late_stage":late,"original_secondary181_early_stage":owners[owner],
                    "C01_original_enrollment":census,"independently_direct_source_matched":direct==census,
                    "source_type":"ORIGINAL_75_102_181","status":"PASS_DIRECT_STAGE" if direct==census else "HOLD"})
test(len(out)==6 and all(x["independently_direct_source_matched"] for x in out),"All six original junior school all/public cases required")
result={"schema":"c01_fy2017_2020_2021_secondary181_old_new_owner_grade_stage_v1",
        "recorded_at_jst":NOW,"checks_total":checks,"errors":errors,"passed":not errors,
        "direct_junior_school_owner_cases":len(out),"direct_cases":out,
        "promotion_status":"NOT_YET_PROMOTED_IN_SEPARATE_64_CASE_GATE",
        "analysis_status":"HOLD_NO_RATE_OR_CAUSAL_ANALYSIS"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2017・2020・2021年度 旧/新様式表181＋75＋102直接原本照合","",
       "記録日時（日本時間）："+NOW,"",
       f"原本照合件数：{checks}、不一致：{len(errors)}、中学校相当全国計・公立の直接照合：{len(out)}区分。","",
       "| 年度 | 設置者 | 中学校単独75 | 義務教育学校後期102 | 中等教育学校前期181 | C01原公表在籍 |",
       "|---|---|---:|---:|---:|---:|"]
for x in out:
    lines.append(f"| {x['year']} | {x['ownership']} | {x['original_school75_headcount']:,} | {x['original_compulsory102_late_stage']:,} | {x['original_secondary181_early_stage']:,} | {x['C01_original_enrollment']:,} |")
lines+=["","2017/2020は2シート・2017/2020の9行目、2021は4シート・6行目で直接照合。",
        "国立・私立の義務教育学校学年別原表は別途HOLD。",
        "本ジョブのみで38/64件ゲートは変更しない。別ゲートの検証を経て昇格する。",
        "不登校率計算・統計分析は実施しない。",
        "2017原表181：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031656811",
        "2020原表181：https://www.e-stat.go.jp/stat-search/files?stat_infid=000032040564",
        "2021原表181：https://www.e-stat.go.jp/stat-search/files?stat_infid=000032156033"]
if errors:lines+=["","エラー："]+["- "+x for x in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"checks":checks,"errors":errors,"direct":len(out)},ensure_ascii=False))
if errors:raise SystemExit("secondary181 original stage reconciliation failed")
