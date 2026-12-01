#!/usr/bin/env python3
"""C01 FY2018 compulsory 102 stage counts: triangulation only, NOT original verification.

Reconstruct expected 1-6 and 7-9 stages from independently archived
2018 tables 48, 75 and 181 and C01 published denominators. Cross-check
the inferred public-school full total against MEXT's published historical
chart (2024 source). Never label reconstructed values as primary Excel cells.
"""
import hashlib, json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "data/metadata/c01"
DOC = ROOT / "docs/C01_FY2018_COMPULSORY102_TRIANGULATION_HOLD_20261201.md"
OUT = META / "c01_fy2018_compulsory102_triangulated_stage_expected_cells_20261201.json"
NOW = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks, errors = 0, []
def check(ok, desc):
    global checks
    checks += 1
    if not ok: errors.append(desc)

primary = json.loads((META/"c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json").read_text(encoding="utf-8"))
secondary = json.loads((META/"c01_fy2017_2019_secondary_181_original_short_archive_20261201.json").read_text(encoding="utf-8"))
secondary_qa = json.loads((META/"c01_fy2018_2019_secondary_181_original_cell_arithmetic_qa_20261201.json").read_text(encoding="utf-8"))
compulsory = json.loads((META/"c01_fy2018_compulsory102_official_original_stage_qa_20261201.json").read_text(encoding="utf-8"))
check(primary["passed"] is True and primary["checks_total"]>=150,"2018 table48/75 original QA not PASS")
check(secondary_qa["passed"] is True and not secondary_qa["errors"],"2018/19 table181 original QA not PASS")
check(compulsory["official_stat_infid"] is None and compulsory["status"].startswith("HOLD"),"table102 original unexpected status; direct-stage audit needed")
src = next(x for x in secondary["entries"] if x["fiscal_year"]==2018)
check(src["official_file_id"]=="000031776496","Unrecognized secondary original ID")
p = ROOT/src["archive_path"]
check(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==src["original_source_sha256"],"2018 table181 original XLSX SHA invalid")
for r in primary["owner_source_records"]:
    if r.get("source_sheet","").startswith("DERIVED"):continue
    f = ROOT/"data/raw/education/c01/school_basic_2017_2021"/(
         "2018_"+r["school"]+"_statInfId_"+r["official_file_id"]+"_original.xlsx")
    check(f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==r["sha256"],r["school"]+" table source SHA invalid")

sch={}
for r in primary["published_comparison_not_adopted"]:
    sch[(r["school"],r["owner"])]=r
sheets=src["sheets"]
secondary_owner={
    "all":int(sheets[0]["first_10_rows"]["F9"]),
    "national":int(sheets[0]["first_10_rows"]["W9"]),
    "public":int(sheets[1]["first_10_rows"]["F9"]),
    "private":int(sheets[1]["first_10_rows"]["W9"])}
check(secondary_owner["all"]==sum(secondary_owner[k] for k in ("national","public","private")),"table181 owner sum mismatch")
rows=[]
for owner in ("all","national","public","private"):
    e=sch[("elementary",owner)]
    j=sch[("junior_high",owner)]
    early=e["published_C01_enrollment"]-e["school_only_source_F9"]
    late=j["published_C01_enrollment"]-j["school_only_source_F9"]-secondary_owner[owner]
    full=early+late
    check(early>=0 and late>=0,"negative inferred compulsory stage, owner "+owner)
    rows.append({"owner":owner,"inferred_compulsory_grades_1_to_6":early,
                 "inferred_compulsory_grades_7_to_9":late,
                 "inferred_compulsory_grades_1_to_9":full,
                 "source_C01_elementary_published":e["published_C01_enrollment"],
                 "source_table48_school_only":e["school_only_source_F9"],
                 "source_C01_junior_published":j["published_C01_enrollment"],
                 "source_table75_school_only":j["school_only_source_F9"],
                 "source_table181_secondary_early":secondary_owner[owner],
                 "source_cell_scope":"INFERRED_FROM_OTHER_ORIGINALS_NOT_TABLE102_DIRECT",
                 "direct_table102_source_verified":False})
by={x["owner"]:x for x in rows}
for field in ("inferred_compulsory_grades_1_to_6","inferred_compulsory_grades_7_to_9","inferred_compulsory_grades_1_to_9"):
    check(by["all"][field]==sum(by[o][field] for o in ("national","public","private")),
          "Inferred compulsory owner sum "+field+" invalid")
MEXT_PUBLIC_2018=32957
check(by["public"]["inferred_compulsory_grades_1_to_9"]==MEXT_PUBLIC_2018,
      "Triangulation differs from MEXT public 2018 historical total 32,957")
check(len(rows)==4 and all(not r["direct_table102_source_verified"] for r in rows),
      "No original table102 cells may be promoted")
result={"schema":"c01_fy2018_compulsory102_triangulation_from_48_75_181_v1",
        "recorded_at_jst":NOW,"status":"PASS_SECONDARY_SOURCE_TRIANGULATION_ONLY" if not errors else "HOLD_FAILED_TRIANGULATION",
        "original_table102_exact_id":"UNVERIFIED","source_original_table102_bytes":"NOT_ARCHIVED",
        "expected_table102_owner_stage_values":rows,
        "mext_secondary_public_total_2018":MEXT_PUBLIC_2018,
        "mext_secondary_source":"https://www.mext.go.jp/content/000313287.pdf",
        "mext_source_page":7,
        "mext_source_kind":"2024 MEXT presentation citing 2023 School Basic Survey historical series",
        "underlying_c01_primary_meta":"data/metadata/c01/c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json",
        "underlying_secondary_meta":"data/metadata/c01/c01_fy2017_2019_secondary_181_original_short_archive_20261201.json",
        "checks_total":checks,"errors":errors,"passed":not errors,
        "direct_original_school_stage_coverage":"30_OF_64_UNCHANGED",
        "inference_not_source_adoption":True,
        "analysis_status":"HOLD_DEFINITION_BREAK_AND_TABLE102_PRIMARY_SOURCE"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：2018年度義務教育学校表102の課程別・設置者別期待値（原本未取得）",
       "",f"記録日時（日本時間）：{NOW}","",
       "2018年度表48、75、181の原ExcelをSHA256で再確認し、C01公表在籍者数との差から義務教育学校前期・後期の期待値を逆算した。",
       "**これらは表102の原セル値ではない。原表が未取得のため、30/64区分の独立照合数は増加させない。**",
       "", "| 設置者 | 前期1～6年（期待値） | 後期7～9年（期待値） | 合計（期待値） |",
       "|---|---:|---:|---:|"]
for r in rows:
    lines.append(f"| {r['owner']} | {r['inferred_compulsory_grades_1_to_6']:,} | {r['inferred_compulsory_grades_7_to_9']:,} | {r['inferred_compulsory_grades_1_to_9']:,} |")
lines+=["",f"算術・原本SHA256検査：{checks}件、不一致{len(errors)}件。",
        "公立の期待値合計32,957人は、文部科学省の後年の歴史系列グラフの平成30年度値と一致。ただし表102の独立Excel照合の代替にならない。",
        "文科省資料（7頁）：https://www.mext.go.jp/content/000313287.pdf",
        "表102の公式一覧：https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&page=1&tclass1=000001123176&tclass2=000001123177&tclass3=000001123178&tclass4=000001123184&toukei=00400001&tstat=000001011528",
        "統計利用は年度間の欠席判定定義および原セル・基準日再照合までHOLD。","",
        "監査JSON：data/metadata/c01/c01_fy2018_compulsory102_triangulated_stage_expected_cells_20261201.json"]
if errors:lines+=["","不一致："]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"jst":NOW,"passed":result["passed"],"checks":checks,"errors":errors,"owner_expected_rows":len(rows),"direct_gate":"30/64 unchanged"},ensure_ascii=False))
if errors:raise SystemExit("Triangulation failed")
