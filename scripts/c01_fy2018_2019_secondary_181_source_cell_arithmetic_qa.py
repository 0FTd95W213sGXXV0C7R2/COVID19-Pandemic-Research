#!/usr/bin/env python3
"""C01 School Basic Survey FY2018-2019 first-stage secondary table181 original-cell QA.

Only checks archived original XLSX metadata and original row-nine cells; never
equates overall school totals with the separate junior-high absenteeism denominator.
"""
import hashlib,json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
DOC=ROOT/"docs"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
SRC=json.loads((META/"c01_fy2017_2019_secondary_181_original_short_archive_20261201.json").read_text(encoding="utf-8"))
OUT=META/"c01_fy2018_2019_secondary_181_original_cell_arithmetic_qa_20261201.json"
errors=[];checks=0;rows=[]
def check(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
for original in SRC["entries"]:
    year=original["fiscal_year"]
    if year==2017:continue
    check(original["status"].startswith("ORIGINAL_XLSX_VERIFIED") and bool(original["archive_path"]),
          f"{year}: source original not archived")
    file=ROOT/original["archive_path"]
    check(file.is_file(),f"{year}: original Excel bytes absent")
    if file.is_file():
        check(hashlib.sha256(file.read_bytes()).hexdigest()==original["original_source_sha256"],
              f"{year}: original Excel SHA256 changed")
    check(len(original["sheets"])==2,
          f"{year}: original table181 all/public worksheet count != 2")
    values={}
    for i,sheet in enumerate(original["sheets"]):
        owner=("all","public")[i]
        cell=sheet["first_10_rows"]
        check(sheet["sheet"]=="181(2-"+str(i+1)+")",f"{year}/{owner}: wrong original table number")
        def get(k):
            s=cell.get(k)
            check(s is not None and s.isdecimal(),f"{year}/{owner}: original {k} is not a headcount: {s!r}")
            return int(s) if s is not None and s.isdecimal() else None
        yearlabel=cell.get("B9","")
        check(("30" in yearlabel if year==2018 else "令和元年度" in yearlabel),
              f"{year}: original source row9 not requested fiscal year")
        check("29" in cell.get("B7","") if year==2018 else "30" in cell.get("B7",""),
              f"{year}: original row7 is not previous fiscal year")
        total=get("F9");male=get("G9");female=get("H9")
        gs=[get(x+"9") for x in ("I","L","O")]
        males=[get(x+"9") for x in ("J","M","P")]
        females=[get(x+"9") for x in ("K","N","Q")]
        if None not in [total,male,female,*gs,*males,*females]:
            check(male+female==total,f"{year}/{owner}: source sex sum differs")
            check(sum(gs)==total,f"{year}/{owner}: source grade sum differs")
            check(sum(males)==male and sum(females)==female,
                  f"{year}/{owner}: source grade-sex totals differ")
            for j in range(3):
                check(gs[j]==males[j]+females[j],
                      f"{year}/{owner}: original grade{j+1} sex totals differ")
        values[owner]=total
        rows.append({"fiscal_year":year,"school_type":"secondary_school_early",
                     "school_ownership":owner,"original_cell":"181(2-"+str(i+1)+")!F9",
                     "original_2018_2019_headcount":total,"original_sha256":original["original_source_sha256"],
                     "source_stat_inf_id":original["official_file_id"],
                     "scope":"SECONDARY_FIRST_STAGE_ONLY__NOT_FULL_JUNIOR_HIGH_ABSENCE_DENOMINATOR",
                     "recorded_at_jst":NOW})
    if values.get("all") is not None and values.get("public") is not None:
        check(values["all"]>=values["public"]>=0,f"{year}: source public exceeds all")
check(len(rows)==4 and len({r["fiscal_year"] for r in rows})==2,
      "Expected two fiscal years × two verified owners source rows")
status={"schema":"c01_fy2018_2019_secondary_181_original_source_cells_v1",
"recorded_at_jst":NOW,"source_original_workbooks":2,
"source_school_owner_rows":rows,"checks_total":checks,"errors":errors,"passed":not errors,
"source_status":"VERIFY_ONLY_TABLE181__NO_ABSENCE_CROSSWALK_PROMOTION",
"year2017_source_status":"HOLD_OFFICIAL_EXACT_FILE_ID",
"analysis_status":"HOLD_LONG_ABSENCE_POLICY_DEFINITION_AND_MISSING_COMPONENTS"}
OUT.write_text(json.dumps(status,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01・2018～2019年度 中等教育学校前期課程 表181 の原Excel照合","",
       "記録日時（日本時間）："+NOW,"",
       f"2原Excel、全国計・公立の計4原セル、{checks}件の監査、不一致{len(errors)}件。","",
       "| 年度 | 全国計 | 公立 | 一次資料 |","|---|---:|---:|---|"]
for year in (2018,2019):
    ar={r["school_ownership"]:r for r in rows if r["fiscal_year"]==year}
    lines.append(f"| {year} | {ar['all']['original_2018_2019_headcount']:,} | {ar['public']['original_2018_2019_headcount']:,} | 表181(2-1)/(2-2) F9 |")
lines+=["","値は中等教育学校前期課程のみ。小中の在籍分母に単独で充当しない。",
        "国立・私立の内訳、および小中学校・義務教育学校の原表と照合するまで、2018・2019年度の8設置者区分の元のHOLDを維持。",
        "2017年度の表181は公式一覧から原本IDを一意に確定していないためHOLD。",
        "SHA256と公式e-Stat ID: data/metadata/c01/c01_fy2017_2019_secondary_181_original_short_archive_20261201.json",
        "原セル監査JSON: "+str(OUT.relative_to(ROOT)),
        "2020～2022年度の長期欠席基準差があるため、年度横断の分析は禁止。"]
if errors:lines+=["","不一致:"]+["- "+x for x in errors]
(DOC/"C01_FY2018_2019_SECONDARY_181_PRIMARY_SOURCE_QA_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"passed":status["passed"],"checks":checks,"errors":errors,"rows":len(rows)},ensure_ascii=False))
if errors:raise SystemExit("Official e-Stat 181 source original validation failed")
