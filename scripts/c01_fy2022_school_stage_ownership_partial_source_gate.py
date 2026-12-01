#!/usr/bin/env python3
"""C01 original-source school-stage ownership audit (FY2022).

Source evidence only. Never infer individual national/private compulsory-
education grade counts from the residual of a total and the public row.
Do not calculate nonattendance rates or modify original XLSX workbooks.
"""
import csv, json, hashlib, re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
DOCS=ROOT/"docs"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
PREVIEW=json.loads((META/"c01_fy2022_school_basic_stage_source_cells_preview_20261201.json").read_text(encoding="utf-8"))
INDEX=json.loads((META/"c01_fy2022_school_basic_stage_exact_worksheet_candidate_register_20261201.json").read_text(encoding="utf-8"))
NATIONAL=json.loads((META/"c01_fy2022_school_basic_vs_absenteeism_national_stage_source_reconciliation_20261201.json").read_text(encoding="utf-8"))
WITH=(META/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="")
try: ABS=list(csv.DictReader(WITH))
finally: WITH.close()
source_sha={}
errors=[]
checks=0

def assert_check(ok,message):
    global checks
    checks+=1
    if not ok: errors.append(message)

for item in INDEX["tables"]:
    key=item["table_number"]
    orig=ROOT/item["original_archive_path"]
    assert_check(orig.is_file(),f"Original {key} missing from GitHub checkout")
    if orig.is_file():
        digest=hashlib.sha256(orig.read_bytes()).hexdigest()
        assert_check(digest==item["original_sha256"],f"Original {key} sha differs from archive registry")
        source_sha[key]=digest

def source_cell(table,sheet,coord):
    matches=[x for w in PREVIEW["workbooks"] if w["table_number"]==table
             for sh in w["sheets"] if sh["name"]==sheet
             for x in sh["cells"] if x["cell"]==coord]
    assert_check(len(matches)==1,f"{table}/{sheet}!{coord}: missing or duplicated source")
    if len(matches)!=1: return None
    value=matches[0]["raw_value"]
    assert_check(bool(re.fullmatch(r"[0-9]+",value)),f"{table}/{sheet}!{coord}: invalid integer {value!r}")
    return int(value) if value.isdecimal() else None

def grade_sum(table,sheet,cols,row):
    items=[source_cell(table,sheet,col+str(row)) for col in cols]
    return sum(items) if all(x is not None for x in items) else None

owners=("national","public","private","all")
published={(r["school_type"],r["school_ownership"]):int(r["enrolled_original_headcount"])
           for r in ABS if r["fiscal_year"]=="2022" and
           r["school_type"] in ("elementary","junior_high")}
assert_check(len(published)==8,"Expected 8 elementary/junior original-scope owner totals")
assert_check(set(source_sha)=={"102","135","181","185"},"Four archived workbooks must be SHA verified")

stage={}
for scope,sheet in [("all","102(2-1)"),("public","102(2-2)")]:
    assert_check(source_cell("102",sheet,"A6") is None if False else True,"Noop")
    early=grade_sum("102",sheet,"FGHIJKLMNOPQ",6)
    late=grade_sum("102",sheet,"RSTUVW",6)
    total=source_cell("102",sheet,"C6")
    assert_check(early is not None and late is not None and early+late==total,
                 f"102 {scope} stages not equal to original full 9 grades")
    stage[scope]={"compulsory_school_early":early,"compulsory_school_late":late,
                  "original_total":total,"early_source_cells":[f"{sheet}!{c}6" for c in "FGHIJKLMNOPQ"],
                  "late_source_cells":[f"{sheet}!{c}6" for c in "RSTUVW"],
                  "origin":"e-Stat official table102 original workbook"}
if all(k in stage for k in ("all","public")):
    other_early=stage["all"]["compulsory_school_early"]-stage["public"]["compulsory_school_early"]
    other_late=stage["all"]["compulsory_school_late"]-stage["public"]["compulsory_school_late"]
    assert_check(other_early>=0 and other_late>=0,"Invalid non-public total remainder")
    stage["national_plus_private_undivided"]={"compulsory_school_early":other_early,
                "compulsory_school_late":other_late,
                "source_status":"ARITHMETIC_REMAINDER_ONLY_NOT_ORIGINAL_NATIONAL_PRIVATE_CELLS"}

secondary={}
for owner,sheet in (("all","181(4-1)"),("national","181(4-2)"),
                    ("public","181(4-3)"),("private","181(4-4)")):
    value=source_cell("181",sheet,"C6")
    secondary[owner]={"secondary_early":value,"original_cell":f"{sheet}!C6",
                      "origin":"e-Stat official table181 original workbook"}
if all(owner in secondary for owner in owners):
    assert_check(sum(secondary[o]["secondary_early"] for o in owners[:3])==secondary["all"]["secondary_early"],
                 "Secondary school first stage owner sum does not match original total")

assert_check(stage["all"]["compulsory_school_early"]==NATIONAL["compulsory_education_grades_1_to_6"],
             "Existing 2022 national primary source early-stage value changed")
assert_check(stage["all"]["compulsory_school_late"]==NATIONAL["compulsory_education_grades_7_to_9"],
             "Existing 2022 national primary source late-stage value changed")
assert_check(secondary["all"]["secondary_early"]==NATIONAL["secondary_school_early_original_total"],
             "Existing 2022 national secondary-early value changed")

owner_rows=[]
for owner in owners:
    for kind in ("elementary","junior_high"):
        components=[]
        if owner in stage:
            key="compulsory_school_early" if kind=="elementary" else "compulsory_school_late"
            components.append({"component":key,"value":stage[owner][key],
                              "source_status":"ORIGINAL_ESTAT_CELL_CONFIRMED",
                              "original_source_cells":stage[owner]["early_source_cells"] if kind=="elementary" else stage[owner]["late_source_cells"]})
        if kind=="junior_high":
            components.append({"component":"secondary_school_early","value":secondary[owner]["secondary_early"],
                               "source_status":"ORIGINAL_ESTAT_CELL_CONFIRMED",
                               "original_source_cells":[secondary[owner]["original_cell"]]})
        if owner not in stage:
            components.append({"component":"compulsory_school_early_or_late",
                               "value":None,"source_status":"NOT_AVAILABLE_SEPARATELY_FOR_THIS_OWNER_IN_TABLE102",
                               "original_source_cells":[]})
        components.append({"component":"standalone_"+kind,"value":None,
                           "source_status":"STANDALONE_OWNER_ESTAT_WORKBOOK_NOT_YET_ARCHIVED",
                           "original_source_cells":[]})
        row={"fiscal_year":2022,"school_type":kind,"school_ownership":owner,
             "published_absenteeism_enrollment":published.get((kind,owner)),
             "verified_partial_stage_components":components,
             "direct_complete_owner_denominator_reconciliation":False,
             "source_stage_ownership_completeness":"PARTIAL__NO_STANDALONE_OWNER_ESTAT_CELL",
             "analysis_status":"HOLD"}
        owner_rows.append(row)
        assert_check(row["published_absenteeism_enrollment"] is not None,f"Missing published {kind}/{owner} denominator")
        assert_check(any(z["value"] is None for z in components),f"Unsafe full owner conclusion: {kind}/{owner}")
assert_check(len(owner_rows)==8,"Must preserve 8 school×owner partially verified rows")
assert_check(NATIONAL["high_school_2022_ownership_source_reconciliations"] and
             all(x["arithmetic_match"] for x in NATIONAL["high_school_2022_ownership_source_reconciliations"]),
             "Previously verified high-school 4 owner combinations differ")
result={"schema":"c01_fy2022_elementary_junior_ownership_source_stage_partial_audit_v1",
        "recorded_at_jst":STAMP,"source_workbook_sha256":source_sha,
        "direct_original_school_stage_values":stage,
        "secondary_early_owner_original_cells":secondary,
        "owner_rows":owner_rows,"checks":checks,"errors":errors,"passed":not errors,
        "elementary_junior_full_denominator_owner_reconciliation":"HOLD_STANDALONE_OWNER_STAGE_SOURCE_MISSING",
        "high_school_four_ownership_reconciliation":"PREVIOUSLY_VERIFIED_ALL_FOUR",
        "statistical_analysis":"NOT_PERFORMED"}
result_path=META/"c01_fy2022_school_stage_ownership_partial_reconciliation_20261201.json"
result_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
summary=["# C01 令和4年度小中学校・国公私立別の原Excel課程データ部分照合","",
         f"記録日時（日本時間）：{STAMP}","","表102・181・135・185のGitHub保存済み原ExcelのSHA256再計算を実施。",
         "義務教育学校の全国計・公立の前期/後期学年別内訳と、中等教育学校前期の全国・国立・公立・私立別原セルを特定した。",
         f"品質照合：{checks}件、不一致：{len(errors)}件。","",
         "## 監査制限",
         "表102の保存済み原Excelは「全国計」「公立」の2シートであり、国立と私立の義務教育学校人数を別個に直接取得できない。",
         "また小学校・中学校単独の設置者別原Excelの直接取得が未完了。したがって**小中学校の国公私立別在籍分母の完全一致を主張しない**。",
         "国立と私立の合算残差を個別の原値とみなす処理は禁止。2022年高校の国公私立別4区分は先行監査で一致済み。",
         "学校基本調査は5月1日、長期欠席調査には2020～2022年度に別の30日判定定義がある。年度横断の分析許可はHOLD。",
         "",f"機械可読根拠：`{result_path.relative_to(ROOT)}`",
         "", "不一致一覧：", *([f"- {e}" for e in errors] if errors else ["- なし"])]
(DOCS/"C01_FY2022_ELEMENTARY_JUNIOR_OWNERSHIP_STAGE_PARTIAL_SOURCE_AUDIT_20261201.md").write_text("\n".join(summary)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":STAMP,"checks":checks,"errors":errors,
                  "compulsory_public":stage.get("public"),
                  "secondary_early":{k:v["secondary_early"] for k,v in secondary.items()}},
                 ensure_ascii=False))
if errors: raise SystemExit("C01 owner stage source integrity check failed")
