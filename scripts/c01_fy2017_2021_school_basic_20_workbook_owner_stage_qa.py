#!/usr/bin/env python3
"""Audit exact FY2017–21 elementary, junior, compulsory and secondary source cells.

Source-original-only reconciliation against official MEXT absenteeism-table
enrollment. No rates or time-series analysis. National/private compulsory
grade totals are withheld unless verified from original owner-specific data.
"""
import csv,hashlib,json,re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01";DOC=ROOT/"docs"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
INDEX=json.loads((M/"c01_fy2017_2021_school_basic_20_original_excel_sha_archive_20261201.json").read_text(encoding="utf-8"))
with (M/"c01_fy2017_2023_elementary_junior_enrollment_original_cells_20261201.csv").open(encoding="utf-8",newline="") as f:
    mext=list(csv.DictReader(f))
owners=("all","national","public","private");checks=0;errors=[]
def test(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def intcell(sheet,addr,descr):
    v=sheet.get("original_top10_cells",{}).get(addr)
    test(v is not None and v.isdecimal(),f"{descr}: source {addr} missing or not a nonnegative integer: {v!r}")
    return int(v) if v is not None and v.isdecimal() else None
tables={(int(x["fiscal_year"]),x["school"]):x for x in INDEX["entries"]}
test(len(tables)==20 and INDEX["archived_count"]==20 and INDEX["complete"],
     "Need 20 exact identified source Excel originals")
for key,item in tables.items():
    path=ROOT/(item["archive_path"] or "MISSING")
    test(path.is_file(),f"{key}: source raw XLSX not archived")
    if path.is_file():
        test(hashlib.sha256(path.read_bytes()).hexdigest()==item["sha256"],
             f"{key}: source original SHA256 mismatch")
    test(item["status"]=="ORIGINAL_XLSX_ARCHIVED__EXACT_LISTING_AND_A1_VERIFIED",
         f"{key}: source e-Stat title not verified")
source_values={};rows=[]
for year in range(2017,2022):
    originals={}
    for school in ("elementary","junior_high"):
        rec=tables.get((year,school))
        if rec is None:continue
        sheets=rec["sheets"]
        test(len(sheets)==4,f"{year}/{school}: expected all, national, public and private worksheets")
        totals={}
        for pos,owner in enumerate(owners):
            sheet=sheets[pos] if pos<len(sheets) else {}
            totals[owner]=intcell(sheet,"C6",f"{year}/{school}/{owner}")
        originals[school]=totals
        if all(x is not None for x in totals.values()):
            test(sum(totals[k] for k in owners[1:])==totals["all"],
                 f"{year}/{school}: three owner original totals disagree with all-owner")
    comp=tables.get((year,"compulsory_education"))
    stages={}
    if comp:
        test(len(comp["sheets"])==2,f"{year}: expected compulsory all/public original sheets")
        for pos,owner in enumerate(("all","public")):
            sheet=comp["sheets"][pos] if pos<len(comp["sheets"]) else {}
            cells=[intcell(sheet,col+"6",f"{year}/{owner} compulsory source grade") for col in "FGHIJKLMNOPQRSTUVW"]
            n=intcell(sheet,"C6",f"{year}/{owner} compulsory original total")
            if all(x is not None for x in cells):
                early=sum(cells[:12]);late=sum(cells[12:]);test(early+late==n,
                    f"{year}/{owner}: compulsory grade totals disagree with C6 original")
            else:early=late=None
            stages[owner]={"early":early,"late":late,"original_total":n,
                           "original_sheet":sheet.get("name"),"all_18_grade_cells":cells}
    sec=tables.get((year,"secondary_school_early"))
    secondary={}
    if sec:
        test(len(sec["sheets"])==4,f"{year}: secondary early owner worksheets not four")
        for pos,owner in enumerate(owners):
            sheet=sec["sheets"][pos] if pos<len(sec["sheets"]) else {}
            secondary[owner]=intcell(sheet,"C6",f"{year}/{owner} secondary first-stage original")
        if all(v is not None for v in secondary.values()):
            test(sum(secondary[k] for k in owners[1:])==secondary["all"],
                 f"{year}: secondary early original owner totals disagree")
    for school in ("elementary","junior_high"):
        survey=[r for r in mext if r["fiscal_year"]==str(year) and r["school_type"]==school]
        test(len(survey)==4,f"{year}/{school}: missing four MEXT original PDF enrollment rows")
        published={r["school_ownership"]:int(r["enrolled_original_headcount"]) for r in survey}
        implied={}
        for owner in owners:
            orig=originals.get(school,{}).get(owner)
            add=secondary.get(owner) if school=="junior_high" else 0
            expected=published.get(owner)
            inferred=expected-orig-add if orig is not None and expected is not None and add is not None else None
            direct=stages.get(owner,{}).get("early" if school=="elementary" else "late")
            if direct is not None:
                test(inferred==direct,f"{year}/{school}/{owner}: independent original school stage does not match C01 enrollment")
            else:
                test(inferred is not None and inferred>=0,
                     f"{year}/{school}/{owner}: cannot form nonpublic stage source residual")
            implied[owner]=inferred
            rows.append({"fiscal_year":year,"school_type":school,"school_ownership":owner,
                "C01_enrolled_original_headcount":expected,
                "school_basic_standalone_original":orig,
                "school_basic_secondary_early_original":add,
                "school_basic_compulsory_stage_direct_original":direct,
                "compulsory_stage_needed_from_C01_not_independent":inferred if direct is None else None,
                "direct_source_school_stage_complete":direct is not None,
                "direct_source_matches_published_C01":inferred==direct if direct is not None else None,
                "source_status":"DIRECT_SOURCE_CELL_RECONCILED" if direct is not None else "HOLD_NATIONAL_PRIVATE_COMPULSORY_GRADE_SOURCE",
                "analysis_adoption":"HOLD_CROSS_YEAR_LONG_ABSENCE_THRESHOLD"})
        if all(x is not None for x in implied.values()):
            test(sum(implied[o] for o in owners[1:])==implied["all"],
                 f"{year}/{school}: national + public + private inferred stage not additive")
    source_values[str(year)]={"compulsory":stages,"secondary_first_stage":secondary}
test(len(rows)==40,"Expected 5 fiscal years x 2 school stages x 4 owners =40")
test(sum(r["direct_source_school_stage_complete"] for r in rows)==20,
     "Expected 20/40 source-direct national/public stage totals")
test(all(r["direct_source_matches_published_C01"] is True
         for r in rows if r["direct_source_school_stage_complete"]),
     "Some national/public school-stage direct originals differ")
result={"schema":"c01_fy2017_2021_school_basic_20_source_school_stage_owner_audit_v1",
        "recorded_at_jst":STAMP,"source_workbooks":len(tables),
        "source_fiscal_years":list(range(2017,2022)),
        "source_original_stage_values":source_values,"owner_reconciliations":rows,
        "all_public_direct_original_comparisons":sum(r["direct_source_school_stage_complete"] for r in rows),
        "national_private_stage_held_comparisons":sum(not r["direct_source_school_stage_complete"] for r in rows),
        "checks_total":checks,"errors":errors,"passed":not errors,
        "adoption":"HOLD_ALL_NONPUBLIC_GRADE_ORIGINALS_AND_2020_22_DEFINITION_BREAK",
        "statistical_analysis":"NOT_PERFORMED"}
p=M/"c01_fy2017_2021_school_basic_20_xlsx_stage_owner_partial_direct_audit_20261201.json"
p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2017–2021年度の在籍分母・学校段階別一次Excel監査",
"",f"記録日時（日本時間）：{STAMP}","",
f"原Excel：{len(tables)}表。小中×国公私立・全国計40組のうち原表独立照合 {result['all_public_direct_original_comparisons']}組、国立・私立の該当課程が未照合 {result['national_private_stage_held_comparisons']}組。",
f"整合性検査：{checks}件／不一致{len(errors)}件。","",
"2017～2021年度の小学校・中学校・義務教育学校・中等教育学校前期の学校基本調査原Excelを一次資料として使用。",
"国立と私立の義務教育学校学年別の内訳は当該2シート原表にはなく、推測や逆算値を原表値として採用しない。",
"2020～2022年度長期欠席の30日判定変更の問題を保持。統計分析なし。",
"","機械可読原表照合："+str(p.relative_to(ROOT)),
"出典原本 SHA256：data/metadata/c01/c01_fy2017_2021_school_basic_20_original_excel_sha_archive_20261201.json"]
if errors:lines+=["検出事項："]+["- "+e for e in errors]
(DOC/"C01_FY2017_2021_SCHOOL_STAGE_OWNER_XLSX_SOURCE_PARTIAL_RECONCILIATION_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"JST":STAMP,"checks":checks,"errors":errors,"direct":result["all_public_direct_original_comparisons"],"held":result["national_private_stage_held_comparisons"]},ensure_ascii=False))
if errors:raise SystemExit("2017–2021 school-stage originals not yet consistently reconstructed")
