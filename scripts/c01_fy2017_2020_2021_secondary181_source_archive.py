#!/usr/bin/env python3
"""Archive 2017/2020/2021 e-Stat original table181; source-only owner QA.

Exact IDs were independently identified from e-Stat year/category/table181 row
and corresponding download links. Detect actual grade/owner coordinate layout
rather than assuming FY2021 matches FY2017/2020 legacy original.
No crosswalk promotion without original stage reconciliation.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
R=Path(__file__).resolve().parents[1];M=R/"data/metadata/c01"
RAW=R/"data/raw/education/c01/school_basic_2017_2021"
OUT=M/"c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json"
DOC=R/"docs/C01_FY2017_2020_2021_SECONDARY181_SOURCE_ACQUISITION_20261201.md"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
N="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
IDs={2017:"000031656811",2020:"000032040564",2021:"000032156033"}
checks=0;errors=[];rows=[]
def check(x,s):
    global checks
    checks+=1
    if not x:errors.append(s)
def parse(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None,"Original Excel ZIP member CRC")
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.get("name") for x in book.findall(N+"sheets/"+N+"sheet")]
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            ss=ET.fromstring(z.read("xl/sharedStrings.xml"))
            strings=["".join(t.text or "" for t in si.iter(N+"t")) for si in ss.findall(N+"si")]
        sheets=[]
        for i,name in enumerate(names,1):
            root=ET.fromstring(z.read("xl/worksheets/sheet"+str(i)+".xml"))
            cells={}
            for el in root.iter(N+"c"):
                key=el.get("r","")
                mo=re.search(r"\d+$",key)
                if not mo or int(mo.group())>12:continue
                e=el.find(N+"v");v=e.text if e is not None else None
                if el.get("t")=="inlineStr":v="".join(t.text or "" for t in el.iter(N+"t"))
                if el.get("t")=="s" and v is not None:v=strings[int(v)]
                if v is not None:cells[key]=str(v)
            sheets.append({"sheet":name,"first12":cells})
        return sheets
for year in (2017,2020,2021):
    ID=IDs[year]
    row={"year":year,"statInfId":ID,"table":181,
         "official_page":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+ID,
         "official_download_url":"https://www.e-stat.go.jp/stat-search/file-download?statInfId="+ID+"&fileKind=0",
         "identity_evidence":"OFFICIAL_ESTAT_MATCHING_YEAR_CATEGORY_TABLE181_ROW_AND_EXCEL_DOWNLOAD",
         "archive_path":None,"original_sha256":None,"original_bytes":None,
         "sheets":[],"owner_sex_grade_layout":"UNVERIFIED","status":"HOLD"}
    before=len(errors)
    try:
        r=requests.get(row["official_download_url"],timeout=(6,18),headers={"User-Agent":"Mozilla/5.0 (primary-source verification)"})
        row["http_status"]=r.status_code;r.raise_for_status()
        b=r.content;ss=parse(b)
        row["sheets"]=ss
        expected_names=["181(4-1)","181(4-2)","181(4-3)","181(4-4)"] if year==2021 else ["181(2-1)","181(2-2)"]
        check([x["sheet"] for x in ss]==expected_names,
              f"{year}: unexpected table181 original sheet names")
        check(all(("181" in "".join(v for k,v in s["first12"].items() if k.endswith("2")))
                  if year!=2021 else (s["first12"].get("A2","").startswith(str(i)+"．"))
                  for i,s in enumerate(ss,1)),
              f"{year}: original table181 header not verified")
        check(len(b)>15000,f"{year}: unreasonably small source file")
        if len(errors)==before:
            RAW.mkdir(parents=True,exist_ok=True)
            p=RAW/(str(year)+"_secondary_school_early_statInfId_"+ID+"_original.xlsx")
            p.write_bytes(b)
            row["archive_path"]=str(p.relative_to(R))
            row["original_sha256"]=hashlib.sha256(b).hexdigest()
            row["original_bytes"]=len(b)
            row["status"]="PASS_ORIGINAL_ARCHIVED__OWNER_STAGE_CROSSWALK_HOLD"
        else:row["status"]="HOLD_BAD_SOURCE_STRUCTURE"
    except Exception as e:
        errors.append(f"{year}: {type(e).__name__}: {str(e)[:300]}")
    rows.append(row)
    print(json.dumps({"year":year,"id":ID,"sheets":[s["sheet"] for s in row["sheets"]],
                      "status":row["status"],"new_errors":errors[before:]},ensure_ascii=False),flush=True)
check(len(rows)==3 and all(x["status"].startswith("PASS_") for x in rows),
      "Must archive all three source Excel originals")
result={"schema":"c01_fy2017_2020_2021_secondary181_original_source_acquisition_v1",
        "recorded_at_jst":JST,"sources":rows,"checks_total":checks,"errors":errors,
        "passed":not errors,"direct_stage_coverage":"38_OF_64_UNCHANGED",
        "analysis_status":"HOLD_NO_RATES_OR_INFERENCE"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 中等教育学校前期課程・表181（2017/2020/2021）",
       "",f"記録日時（日本時間）：{JST}","",
       "公式e-Stat掲載行からIDを確定し、原Excelを取得、ZIP CRC・表番号・シート構造を検査。",
       "数値列と年度別配置は後続の原セル監査が完了するまで採用しない。",
       f"検査件数：{checks}、不一致：{len(errors)}。",""]
for x in rows:
    lines.extend([f"- {x['year']}年度：{x['statInfId']}／SHA256 {x['original_sha256'] or 'HOLD'}",
                  f"  - {x['official_page']}"])
lines+=["","在籍分母の独立照合38/64は維持。統計分析・不登校率計算は実施しない。"]
if errors:lines+=["","エラー："]+["- "+z for z in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
if errors:raise SystemExit("Source archiving failed")
