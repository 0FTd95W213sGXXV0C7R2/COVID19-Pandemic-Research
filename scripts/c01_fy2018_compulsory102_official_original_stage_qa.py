#!/usr/bin/env python3
"""C01 FY2018 table102 official e-Stat source identification and archived-stage QA.

This script never infers statInfIds from numerical adjacency. Every ID must be
manually entered only after its year/school/table/title have been independently
confirmed from the e-Stat individual source page. The default None means HOLD.
No rate calculation, imputation, or change to the 30/64 direct-coverage gate.
"""
import hashlib, io, json, re, zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
OUT=META/"c01_fy2018_compulsory102_official_original_stage_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2018_COMPULSORY102_ORIGINAL_STAGE_AUDIT_20261201.md"
REG=META/"c01_fy2017_2021_school_basic_20_official_category_targets_20261201.json"
BASE=META/"c01_fy2018_school_basic_48_75_source_owner_grade_arithmetic_qa_20261201.json"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
N="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

# Only replace None with an ID verified from an exact e-Stat individual file page.
VERIFIED_2018_TABLE102_STATINFID="000031776417"
# Exact source: 2018 e-Stat official category listing, table102 row with
# data-value="000031776417" and file-download?statInfId=000031776417.
registry=json.loads(REG.read_text(encoding="utf-8"))
target=next(z for z in registry["entries"] if z["fiscal_year"]==2018 and z["school"]=="compulsory_education")
prior=json.loads(BASE.read_text(encoding="utf-8"))
expected=json.loads((META/"c01_fy2018_compulsory102_triangulated_stage_expected_cells_20261201.json").read_text(encoding="utf-8"))
expected_by_owner={r["owner"]:r for r in expected["expected_table102_owner_stage_values"]}
secondary=json.loads((META/"c01_fy2017_2019_secondary_181_original_short_archive_20261201.json").read_text(encoding="utf-8"))
sec2018=next(x for x in secondary["entries"] if x["fiscal_year"]==2018)
secondary_by_owner={"all":int(sec2018["sheets"][0]["first_10_rows"]["F9"]),
                    "public":int(sec2018["sheets"][1]["first_10_rows"]["F9"])}
base={(r["school"],r["owner"]):r for r in prior["published_comparison_not_adopted"]}
rows=[]
result={"schema":"c01_fy2018_compulsory102_official_original_stage_v1",
        "recorded_at_jst":NOW,"official_listing_url":target["official_listing_url"],
        "official_stat_infid":VERIFIED_2018_TABLE102_STATINFID,
        "independent_identity_evidence":"EXACT_2018_ESTAT_CATEGORY_TABLE102_ROW_DATA_VALUE_AND_DOWNLOAD_LINK",
        "official_metadata_url":"https://www.e-stat.go.jp/stat-search/files?stat_infid=000031776417",
        "school_year":2018,"table_number":102,"published_title":"学年別児童生徒数",
        "source_scope":"COMPULSORY_EARLY_1_TO_6_AND_LATE_7_TO_9",
        "original_sha256":None,"original_archive_path":None,
        "owner_rows":rows,"integrity_checks":0,"errors":[],
        "status":"HOLD_OFFICIAL_EXACT_FILE_ID_UNVERIFIED",
        "coverage_gate":"30_OF_64_UNCHANGED",
        "statistical_adoption":"HOLD_NO_RATE_OR_CAUSAL_INFERENCE"}
def check(ok,why):
    result["integrity_checks"]+=1
    if not ok:result["errors"].append(why)
def decode(v, shared):
    val=v.find(N+"v")
    x=val.text if val is not None else None
    if v.get("t")=="inlineStr": x="".join(t.text or "" for t in v.iter(N+"t"))
    if v.get("t")=="s" and x is not None: x=shared[int(x)]
    return x
def cells_from_original(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None,"Original ZIP member integrity")
        root=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.attrib["name"] for x in root.findall(N+"sheets/"+N+"sheet")]
        check(names==["102(2-1)","102(2-2)"],"Unexpected table102 sheet identities")
        ss=[]
        if "xl/sharedStrings.xml" in z.namelist():
            txt=ET.fromstring(z.read("xl/sharedStrings.xml"))
            ss=["".join(v.text or "" for v in s.iter(N+"t")) for s in txt.findall(N+"si")]
        sheets=[]
        for index,name in enumerate(names,1):
            root=ET.fromstring(z.read(f"xl/worksheets/sheet{index}.xml"))
            data={}
            for c in root.iter(N+"c"):
                addr=c.get("r","")
                match=re.search(r"\d+$",addr)
                if not match or int(match.group())>9:continue
                v=decode(c,ss)
                if v is not None:data[addr]=str(v)
            sheets.append({"sheet":name,"cells":data})
        return sheets
def number(d,col,who):
    x=d.get(col+"9")
    check(x is not None and x.isdecimal(),who+": invalid cell "+col+"9")
    return int(x) if x is not None and x.isdecimal() else None

if VERIFIED_2018_TABLE102_STATINFID is not None:
    statid=str(VERIFIED_2018_TABLE102_STATINFID)
    check(bool(re.fullmatch(r"\d{12}",statid)),"Invalid individual e-Stat ID")
    url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={statid}&fileKind=0"
    result["download_url"]=url
    try:
        response=requests.get(url,headers={"User-Agent":"Mozilla/5.0 (research primary-source audit)"},timeout=(6,15))
        result["http"]=response.status_code
        response.raise_for_status()
        blob=response.content
        sheets=cells_from_original(blob)
        check(len(sheets)==2,"Table102 must have two original worksheets")
        if len(sheets)==2:
            grades={}
            for sheet,owner in zip(sheets,("all","public")):
                d=sheet["cells"]
                check("30" in d.get("B9",""),owner+": FY2018 row9 not verified")
                check("29" in d.get("B7",""),owner+": previous-year row7 not verified")
                check("102" in "".join(v for k,v in d.items() if k.endswith("2")),owner+": table102 original title not verified")
                vals=[number(d,k,owner) for k in "IJKLMNOPQRSTUVWXYZ"]
                total=number(d,"F",owner)
                male=number(d,"G",owner);female=number(d,"H",owner)
                if None in vals or None in (total,male,female):continue
                early=sum(vals[:12]);late=sum(vals[12:])
                check(early+late==total,owner+": original grade1-9 arithmetic mismatch")
                check(male+female==total,owner+": original sex arithmetic mismatch")
                check(sum(vals[0:12:2])+sum(vals[12:18:2])==male,owner+": source grade male sum mismatch")
                check(sum(vals[1:12:2])+sum(vals[13:18:2])==female,owner+": source grade female sum mismatch")
                check(early==expected_by_owner[owner]["inferred_compulsory_grades_1_to_6"],owner+": independent early-stage expected value mismatch")
                check(late==expected_by_owner[owner]["inferred_compulsory_grades_7_to_9"],owner+": independent late-stage expected value mismatch")
                check(total==expected_by_owner[owner]["inferred_compulsory_grades_1_to_9"],owner+": independent full-stage expected mismatch")
                grades[owner]={"early":early,"late":late,"total":total}
                rows.append({"owner":owner,"original_sheet":sheet["sheet"],"early_1_6":early,
                             "late_7_9":late,"total_1_9":total,"stage_adoption":"HOLD_OTHER_OWNERS_AND_SECONDARY"})
            for owner in ("all","public"):
                if owner not in grades:continue
                e=base[("elementary",owner)]
                j=base[("junior_high",owner)]
                check(e["school_only_source_F9"]+grades[owner]["early"]==e["published_C01_enrollment"],
                      owner+": table48 + compulsory early stage != published elementary census")
                # Secondary-school early 181 component still required for junior-high
                remainder=j["published_C01_enrollment"]-j["school_only_source_F9"]-grades[owner]["late"]
                rows[-1 if owner=="public" else 0]["junior_high_secondary_early_source_181"]=secondary_by_owner[owner]
                rows[-1 if owner=="public" else 0]["junior_high_secondary_early_remainder"]=remainder
                check(remainder==secondary_by_owner[owner],owner+": original 75+102 late+181 != published junior-high census")
            if not result["errors"] and len(rows)==2:
                RAW.mkdir(parents=True,exist_ok=True)
                file=RAW/f"2018_compulsory_education_statInfId_{statid}_original.xlsx"
                file.write_bytes(blob)
                result["original_sha256"]=hashlib.sha256(blob).hexdigest()
                result["original_archive_path"]=str(file.relative_to(ROOT))
                result["status"]="PASS_ORIGINAL_SOURCE_CROSSWALK_2018_ALL_PUBLIC_ELEMENTARY_JUNIOR__NATIONAL_PRIVATE_HELD"
                result["verified_owner_school_cases"]=4
    except Exception as exc:
        result["errors"].append(type(exc).__name__+": "+str(exc)[:300])
        result["status"]="HOLD_EXCEL_SOURCE_OR_CELL_VALIDATION"
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01・2018年度義務教育学校表102一次原本・課程別監査","",
       "記録日時（日本時間）："+NOW,"","公式資料："+target["official_listing_url"],"",
       "公式一覧は2018年度表102「学年別児童生徒数」を掲載。",
       "原Excel ID："+(str(VERIFIED_2018_TABLE102_STATINFID) if VERIFIED_2018_TABLE102_STATINFID else "未特定"),
       "監査状態："+result["status"],"",
       "個別IDは2018年度公式カテゴリー一覧の表102項目内 data-value とダウンロードURLで確定。連番による推測は使用していない。",
       "比較対象は原Excel表48・75の2018年度（9行目）8設置者セル。日本語表の文脈に応じて前期1～6年／後期7～9年を区分。",
       "実行結果がPASSかつ原本SHA検証・全課程一致を確認するまでは30/64の学校段階原本照合ゲートを変更しない。",
       "分析・不登校率・因果推定は保留。","",
       "監査JSON："+str(OUT.relative_to(ROOT))]
if result["errors"]:lines+=["","監査エラー:"]+["- "+x for x in result["errors"]]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"time_jst":NOW,"id":result["official_stat_infid"],"status":result["status"],"errors":result["errors"]},ensure_ascii=False))
if result["errors"]:raise SystemExit("2018 table102 original audit mismatch")
