#!/usr/bin/env python3
"""C01 FY2022 direct original school-ownership stage reconciliation.

Re-checks official e-Stat XLSX raw bytes against GitHub archived SHA256.
Unpublished Excel 'national' or 'private' descriptors are NOT assumed correct
until independent 2022 aggregate concordance is established. All mismatches
are retained as failed gate evidence, without updating earlier valid ledgers.
"""
import csv, hashlib, json, re, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
SOURCE=M/"c01_fy2022_compulsory_education_unpublished_owner_7_9_original_sha_20261201.json"
PREVIOUS=M/"c01_fy2022_school_basic_six_workbooks_owner_denominator_reconciliation_20261201.json"
PREFECTURE=M/"c01_fy2022_compulsory_national_private_7_9_direct_prefecture_source_reconciliation_20261201.json"
OUT=M/"c01_fy2022_compulsory_owner_7_9_direct_grade_source_validation_20261201.json"
raw=json.loads(SOURCE.read_text(encoding="utf-8"))
previous=json.loads(PREVIOUS.read_text(encoding="utf-8"))
prefecture=json.loads(PREFECTURE.read_text(encoding="utf-8"))
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
checks=0;issues=[]
def check(ok,message):
    global checks
    checks+=1
    if not ok:issues.append(message)
def resolve(cell,shared):
    v=cell.find(NS+"v")
    value=v.text if v is not None else None
    if cell.attrib.get("t")=="inlineStr":
        item=cell.find(NS+"is")
        return "".join(x.text or "" for x in item.iter(NS+"t")) if item is not None else value
    if value is None:return None
    if cell.attrib.get("t")=="s":
        return shared[int(value)] if value.isdecimal() and int(value)<len(shared) else None
    return value
result={"schema":"c01_2022_compulsory_owner_unpublished_7_9_direct_original_grade_audit_v1",
 "recorded_at_jst":STAMP,"original_files":[],"checks":0,"errors":[],
 "national_private_grade_source_validation":"UNRESOLVED",
 "national_prefecture_aggregation_ref":str(PREFECTURE.relative_to(ROOT)),
 "statistical_analysis":"NOT_PERFORMED"}
target={(r["school_type"],r["school_ownership"]):r
        for r in previous["owner_reconciliations"]}
try:
    check(len(raw.get("entries",[]))==2 and raw.get("all_verified") is True,
          "Missing two officially archived school-ownership source files")
    for item in raw.get("entries",[]):
        owner=item["ownership"]; path=ROOT/item["original_path"]
        check(path.is_file(),f"{owner}: original file missing")
        if not path.is_file():continue
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        check(digest==item["original_xlsx_sha256"],f"{owner}: original file SHA256 mismatch")
        with zipfile.ZipFile(path) as z:
            check(z.testzip() is None,f"{owner}: ZIP file corrupt")
            book=ET.fromstring(z.read("xl/workbook.xml"))
            sheet_names=[x.get("name") for x in book.findall(NS+"sheets/"+NS+"sheet")]
            check("全国" in sheet_names,f"{owner}: national worksheet missing")
            if "全国" not in sheet_names:continue
            # This "全国" sheet contains ALL owners, not the requested individual owner.
            i=sheet_names.index("全国")+1
            shared=[]
            if "xl/sharedStrings.xml" in z.namelist():
                root=ET.fromstring(z.read("xl/sharedStrings.xml"))
                shared=["".join(t.text or "" for t in si.iter(NS+"t"))
                        for si in root.findall(NS+"si")]
            sheet=ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            cells={x.get("r"):resolve(x,shared) for x in sheet.iter(NS+"c")}
            title=cells.get("A1") or ""
            check("義務教育学校" in title and
                  ("国立" if owner=="national" else "私立") in title,
                  f"{owner}: wrong worksheet population title")
            check(cells.get("A2")=="全国",f"{owner}: national worksheet label mismatch")
            check(cells.get("A5")=="計",f"{owner}: source total row is not row 5")
            # This specialised unpublished file has grade TOTAL in first of each
            # 3-column grade group, starting E. The "全国" header provides the
            # sequence. Do not accidentally add male/female to grade totals.
            grade_cells=["E","H","K","N","Q","T","W","Z","AC"]
            def address(col):
                val=cells.get(col+"5")
                check(val is not None and re.fullmatch(r"\d+",val or "") is not None,
                      f"{owner}: non-integer source {col}5")
                return int(val) if val is not None and val.isdecimal() else None
            values=[address(c) for c in grade_cells]
            total=address("B")
            early=sum(values[:6]) if all(v is not None for v in values[:6]) else None
            late=sum(values[6:]) if all(v is not None for v in values[6:]) else None
            if early is not None and late is not None and total is not None:
                check(early+late==total,f"{owner}: 9 grade sum does not match source total")
            expected_early=target[("elementary",owner)]["compulsory_stage_students"]
            expected_late=target[("junior_high",owner)]["compulsory_stage_students"]
            stage=prefecture["owner_gradewise"].get(owner,{})
            direct_early=stage.get("early_grades_1_6")
            direct_late=stage.get("late_grades_7_9")
            check(prefecture["passed"] is True and prefecture["checks_total"]>=404,
                  f"{owner}: official 47-prefecture source audit is not PASS")
            check(stage.get("original_e_stat_xlsx_sha256")==digest,
                  f"{owner}: 47-prefecture source SHA does not equal original")
            matched=(direct_early==expected_early and direct_late==expected_late)
            result["original_files"].append({
              "owner":owner,"file_id":item["official_file_id"],"original_url":item.get("download_url"),
              "archive_path":item["original_path"],"sha256":digest,
              "original_title":title,"total":total,
              "nationwide_first_sheet_all_owners_early":early,
              "nationwide_first_sheet_all_owners_late":late,
              "early_grades_1_6_original":direct_early,
              "late_grades_7_9_original":direct_late,
              "source_aggregation":"47_prefecture_original_row5_grade_totals",
              "first_sheet_only_for_all_owner_total_cells":["全国!"+c+"5" for c in grade_cells],
              "expected_early_from_old_arithmetic_residual":expected_early,
              "expected_late_from_old_arithmetic_residual":expected_late,
              "matches_independently":matched,
              "source_status":"DIRECT_ORIGINAL_CELL_VERIFIED" if matched else "HOLD_UNMATCHED_PRIMARY_SOURCE"})
            check(matched,f"{owner}: 47-prefecture original grade sum contradicts earlier implied C01 denominator")
except Exception as exc:
    issues.append(type(exc).__name__+": "+str(exc))
result["checks"]=checks;result["errors"]=issues
result["all_direct_independent"]=len(result["original_files"])==2 and all(x["matches_independently"] for x in result["original_files"]) and not issues
result["national_private_grade_source_validation"]="PASS" if result["all_direct_independent"] else "HOLD_SOURCE_SCOPE_MISMATCH"
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(result,ensure_ascii=False))
if not result["all_direct_independent"]:raise SystemExit("Unpublished e-Stat 7/9 does not independently support both C01 ownership denominators")
