#!/usr/bin/env python3
"""C01 FY2018-2019 compulsory school source table95: source-only acquisition and scope audit.

Official table95 IDs independently read from *matching row* of e-Stat category
list, not inferred from table102 IDs. Verify XLSX ZIP CRC, numbered titles,
year, record source SHA and first 25 spreadsheet rows. This audit does not
promote any absence denominator. It does not assume school counts reveal grade
or school-owner enrollment where the original file lacks them.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01";RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
OUT=M/"c01_fy2018_2019_compulsory95_prefecture_schoolcount_source_audit_20261201.json"
DOC=ROOT/"docs/C01_FY2018_2019_COMPULSORY95_PREFECTURE_SCHOOLCOUNT_SOURCE_QA_20261201.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
SOURCES=[
  {"year":2018,"statInfId":"000031776410","classification":"000001123176/000001123177/000001123178/000001123184"},
  {"year":2019,"statInfId":"000031893770","classification":"000001135783/000001135784/000001135785/000001135791"},
]
checks=0;errors=[];result=[]
def test(good,msg):
    global checks
    checks+=1
    if not good:errors.append(msg)
def parse_book(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        test(z.testzip() is None,"Original XLSX ZIP CRC mismatch")
        x=ET.fromstring(z.read("xl/workbook.xml"))
        names=[s.get("name") for s in x.findall(NS+"sheets/"+NS+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            text=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in s.iter(NS+"t")) for s in text.findall(NS+"si")]
        sheets=[]
        for i,name in enumerate(names,1):
            xml=ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            cells={}
            for c in xml.iter(NS+"c"):
                k=c.get("r","")
                m=re.search(r"\d+$",k)
                if not m or int(m.group())>70:continue
                v=c.find(NS+"v")
                raw=v.text if v is not None else None
                if c.get("t")=="inlineStr":raw="".join(t.text or "" for t in c.iter(NS+"t"))
                if c.get("t")=="s" and raw is not None:raw=shared[int(raw)]
                if raw is not None:cells[k]=str(raw)[:140]
            sheets.append({"sheet":name,"source_cells_first_65_rows":cells})
        return sheets
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (original-source academic verification)",
                        "Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
for item in SOURCES:
    year=item["year"];id=item["statInfId"]
    row={"year":year,"table_number":95,"official_stat_infid":id,
         "official_title":"都道府県別学校数",
         "official_metadata_url":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+id,
         "official_download_url":f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={id}&fileKind=0",
         "independent_id_evidence":"EXACT_ESTAT_YEAR_COMPULSORY_CATEGORY_ROW95_DATA_VALUE_AND_DOWNLOAD_LINK",
         "official_category_ids":item["classification"],
         "status":"HOLD_ORIGINAL_NOT_VERIFIED",
         "original_sha256":None,"archive_path":None,"worksheet_count":0,"worksheets":[]}
    try:
        r=session.get(row["official_download_url"],timeout=(7,18))
        row["http"]=r.status_code;r.raise_for_status()
        blob=r.content
        sheets=parse_book(blob)
        test(len(sheets)>=1,f"{year} original table95 no worksheets")
        test(len(sheets)==1 and sheets[0]["sheet"]=="95",
             f"{year} original table95 expected the single named worksheet 95")
        for s in sheets:
            title=" ".join(v for k,v in s["source_cells_first_65_rows"].items()
                           if re.search(r"[12]$",k))
            test("95" in title,f"{year} sheet {s['sheet']} original numbered title missing")
            cells=s["source_cells_first_65_rows"]
            expect="30" if year==2018 else "令和元年度"
            test(expect in cells.get("B10",""),f"{year}: current-year row10 label invalid")
            test("義" in cells.get("R1","") and "学" in cells.get("S1",""),f"{year}: original split ruby header school name missing")
            totals={k:int(cells[k+"10"]) for k in ("F","I","K","AB")}
            test(totals["F"]==totals["I"]+totals["K"]+totals["AB"],
                 f"{year}: original source ownership total unequal")
            test(totals["AB"]==0,f"{year}: original number of private compulsory schools not zero")
            expected_total=82 if year==2018 else 94
            expected_national=2 if year==2018 else 3
            test(totals["F"]==expected_total and totals["I"]==expected_national,
                 f"{year}: cross-year source owner-school numbers changed unexpectedly")
            prefectures=[]
            for idx in range(12,71):
                loc=cells.get("C"+str(idx))
                if not loc:continue
                vals={col:int(cells[col+str(idx)]) if cells.get(col+str(idx),"").isdecimal() else None
                      for col in ("F","I","K","AB")}
                test(bool(loc) and all(v is not None for v in vals.values()),
                     f"{year}: missing prefecture source cell {idx}")
                if loc and all(v is not None for v in vals.values()):
                    test(vals["F"]==vals["I"]+vals["K"]+vals["AB"],
                         f"{year}/{loc}: source owner school counts mismatch")
                    prefectures.append({"prefecture":loc,"source_row":idx,
                                        "total_school_count":vals["F"],
                                        "national_school_count":vals["I"],
                                        "public_school_count":vals["K"],
                                        "private_school_count":vals["AB"]})
            test(len(prefectures)==47 and len({p["prefecture"] for p in prefectures})==47,
                 f"{year}: not 47 unique prefectures")
            for key,col in (("total_school_count","F"),("national_school_count","I"),
                            ("public_school_count","K"),("private_school_count","AB")):
                test(sum(p[key] for p in prefectures)==totals[col],
                     f"{year}: 47 prefectures {key} do not sum national row10")
            row["owner_school_counts_original_F10_I10_K10_AB10"]={
                "all":totals["F"],"national":totals["I"],
                "public":totals["K"],"private":totals["AB"]}
            row["prefecture_count"]=len(prefectures)
            row["prefecture_source_rows"]=prefectures
            row["owner_grade_meaning"]="SCHOOL_COUNTS_ONLY__PRIVATE_ZERO_SCHOOLS_NOT_GRADE_CELLS"
        if not errors:
            RAW.mkdir(parents=True,exist_ok=True)
            file=RAW/f"{year}_compulsory_education_schoolcount_95_statInfId_{id}_original.xlsx"
            file.write_bytes(blob)
            row["original_sha256"]=hashlib.sha256(blob).hexdigest()
            row["archive_path"]=str(file.relative_to(ROOT))
            row["original_bytes"]=len(blob)
            row["status"]="ORIGINAL_XLSX_ARCHIVED_SOURCE_ONLY__OWNER_STAGE_HOLD"
        row["worksheet_count"]=len(sheets)
        row["worksheets"]=sheets
    except Exception as e:
        errors.append(f"{year}: {type(e).__name__}: {str(e)[:250]}")
    result.append(row)
    print(json.dumps({"year":year,"id":id,"status":row["status"],
                      "sheets":[s["sheet"] for s in row["worksheets"]],
                      "errors":errors},ensure_ascii=False),flush=True)
test(len(result)==2 and all(r["status"].startswith("ORIGINAL_XLSX_ARCHIVED") for r in result),
     "Both 2018 and 2019 official source table95 XLSX required")
obj={"schema":"c01_fy2018_2019_compulsory_schoolcount95_original_primary_audit_v1",
     "recorded_at_jst":NOW,"source_table_number":95,"source_workbooks":result,
     "integrity_checks":checks,"errors":errors,"passed":not errors,
     "owner_grade_adoption":"HOLD_TABLE95_IS_SCHOOL_COUNTS_NOT_GRADE_ENROLLMENT",
     "private_school_evidence":"INDEPENDENT_ORIGINAL_TABLE95_ZERO_PRIVATE_SCHOOLS_IN_2018_AND_2019",
     "direct_original_coverage":"38_OF_64_UNCHANGED",
     "rate_and_statistical_analysis":"NOT_PERFORMED"}
OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2018・2019年度義務教育学校・都道府県別学校数 表95原本監査",
       "",f"記録日時（日本時間）：{NOW}","",
       "e-Statの各年度「義務教育学校」分類で表95「都道府県別学校数」の個別IDを直接確認し、原Excelを取得・SHA256検査する。",
       "表95の学校数は前・後期課程別の在籍者数ではない。直接照合済み分母を増やさない。",
       "元表102は全国計と公立の2シートで、国立・私立の学年別独立シートが存在しない。",
       f"監査検査：{checks}件。エラー：{len(errors)}件。",""]
for r in result:
    lines+=[f"### {r['year']}年",
            f"- 元表：https://www.e-stat.go.jp/stat-search/files?stat_infid={r['official_stat_infid']}",
            f"- SHA256：{r['original_sha256'] or '未確認'}",
            f"- 元表シート：{', '.join(s['sheet'] for s in r['worksheets'])}",
            f"- 状態：{r['status']}"]
lines+=["","表95の国立学校数は2018年2校・2019年3校、公立は80校・91校、私立0校。47都道府県の設置者学校数を全国合計と照合した。",
        "私立0校という独立原本証拠と学年別人数の直接原セルは異なるため、2018・2019年度の国立・私立分母計8区分は学年別独立資料が確認されるまでHOLD。",
        "2017～2024年度C01の独立照合38/64、残26/64を維持。",
        "統計分析・不登校率・因果推定は実施していない。",
        "結果JSON："+str(OUT.relative_to(ROOT))]
if errors:lines+=["","エラー："]+["- "+x for x in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
if errors:raise SystemExit("Source table95 audit mismatch")
