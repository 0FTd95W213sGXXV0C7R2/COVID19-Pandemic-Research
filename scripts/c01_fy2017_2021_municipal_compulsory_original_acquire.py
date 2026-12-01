#!/usr/bin/env python3
"""C01 FY2017-2021 e-Stat municipality-level compulsory school grade primary sources.

Exact source statInfIds from the matching item within each respective official
e-Stat *municipality* category listing, not from numerical inference. Four
pre-2021 bundled survey workbooks (table5); two FY2021 grade workbooks (4/5).
Archive bytes and SHA256, preserve top source cells, identify owner dimension
explicitly without assuming owner values or promoting national/private grades.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021_municipality"
DOC=ROOT/"docs/C01_FY2017_2021_MUNICIPALITY_COMPULSORY_GRADE_ORIGINAL_DISCOVERY_20261201.md"
OUT=META/"c01_fy2017_2021_municipality_compulsory_grade_original_sources_20261201.json"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
CLASSES={
2017:["000001110643","000001113677","000001113762"],
2018:["000001123176","000001127555","000001127580"],
2019:["000001135783","000001138966","000001138991"],
2020:["000001148386","000001152646","000001152671"],
2021:["000001161251","000001164587","000001164612","000001164613","000001164618"]}
SOURCES=[
(2017,5,"000031686094","市町村別集計　学校調査（義務教育学校）"),
(2018,5,"000031812536","市町村別集計　学校調査（義務教育学校）"),
(2019,5,"000031930398","市町村別集計　学校調査（義務教育学校）"),
(2020,5,"000032072667","市町村別集計　学校調査（義務教育学校）"),
(2021,4,"000032189258","学年別児童生徒数　計"),
(2021,5,"000032189259","学年別児童生徒数　公立")]
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (academic primary-source school survey verification)"})
checks=0;errors=[];source_rows=[]
def test(ok,reason):
    global checks
    checks+=1
    if not ok:errors.append(reason)
def listing_url(year):
    ids=CLASSES[year]
    return "https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&page=1"+ "".join("&tclass%d=%s"%(i,x) for i,x in enumerate(ids,1))+"&toukei=00400001&tstat=000001011528"
def clean(s):
    return "".join(str(s).split())
def metadata(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        test(z.testzip() is None,"source XLSX ZIP CRC not valid")
        book=ET.fromstring(z.read("xl/workbook.xml"))
        sheets=[s.get("name") for s in book.findall(NS+"sheets/"+NS+"sheet")]
        test(bool(sheets),"source workbook has no worksheets")
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            s=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in i.iter(NS+"t")) for i in s.findall(NS+"si")]
        sample=[]
        for i,sheet in enumerate(sheets[:8],1):
            f="xl/worksheets/sheet"+str(i)+".xml"
            if f not in z.namelist():continue
            root=ET.fromstring(z.read(f));fields={}
            for c in root.iter(NS+"c"):
                name=c.get("r","");m=re.search(r"\d+$",name)
                if not m or int(m.group())>10:continue
                v=c.find(NS+"v")
                val=v.text if v is not None else None
                if c.get("t")=="inlineStr":val="".join(t.text or "" for t in c.iter(NS+"t"))
                if c.get("t")=="s" and val is not None:val=shared[int(val)]
                if val is not None:fields[name]=str(val)[:170]
            sample.append({"sheet":sheet,"top10":fields})
        return sheets,sample

for year,number,stat_id,expected_title in SOURCES:
    path=listing_url(year)
    record={"year":year,"table_number":number,"original_stat_inf_id":stat_id,
       "official_category":path,
       "official_dataset":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+stat_id,
       "official_download":"https://www.e-stat.go.jp/stat-search/file-download?statInfId="+stat_id+"&fileKind=0",
       "expected_title":expected_title,
       "source_identity":"OFFICIAL_MUNICIPALITY_CLASSIFICATION_YEAR_NUMBER_TITLE_STATINFID_MATCH",
       "status":"HOLD","source_sha256":None,"original_archive_path":None,
       "source_bytes":None,"worksheet_names":[],"worksheet_count":None,
       "first_eight_worksheet_top_cells":[],"owner_grade_independent_source_status":"UNASSESSED"}
    before=len(errors)
    try:
        r=session.get(path,timeout=(7,20));r.raise_for_status()
        soup=BeautifulSoup(r.text,"html.parser")
        items=[]
        for art in soup.select("article.stat-dataset_list-item"):
            data=art.select_one("a.js-data[data-value]")
            if data is None:continue
            m=re.search(r"表番号\s*(\d+)",art.get_text(" ",strip=True))
            if m:items.append({"table":int(m.group(1)),"id":data.get("data-value"),
                "title":clean(art.get_text(" ",strip=True))})
        cand=[a for a in items if a["table"]==number and a["id"]==stat_id
              and (clean(expected_title) in a["title"])]
        test(len(cand)==1,f"{year}/{number}: official municipality matching table row not unique or different")
        if len(cand)!=1:raise ValueError("official listing not independently proving source identity")
        record["source_listing_sha256"]=hashlib.sha256(r.content).hexdigest()
        original=session.get(record["official_download"],timeout=(7,30))
        record["download_http"]=original.status_code;original.raise_for_status()
        b=original.content
        sheets,top=metadata(b)
        record["worksheet_names"]=sheets
        record["worksheet_count"]=len(sheets)
        record["first_eight_worksheet_top_cells"]=top
        test(len(b)>=10000,f"{year}/{number}: original XLSX unexpectedly small")
        if year==2021:
            test(len(sheets)>=1 and sheets[0]=="全国",
                 f"{year}/{number}: first worksheet should be prefecture overview '全国'")
        # The older bundled workbook has multiple internal tables / worksheets,
        # and must not be confused with one owner-specific source sheet.
        if len(errors)==before:
            RAW.mkdir(parents=True,exist_ok=True)
            f=RAW/(str(year)+"_compulsory_municipality_table_"+str(number)+"_statInfId_"+stat_id+"_original.xlsx")
            f.write_bytes(b)
            record["original_archive_path"]=str(f.relative_to(ROOT))
            record["source_sha256"]=hashlib.sha256(b).hexdigest()
            record["source_bytes"]=len(b)
            record["status"]="PASS_ORIGINAL_ARCHIVED_ONLY"
            record["owner_grade_independent_source_status"]="HOLD_INDIVIDUAL_OWNER_STAGE_SOURCE_UNVERIFIED"
        else:record["status"]="HOLD_SOURCE_STRUCTURE_ERROR"
    except Exception as exc:
        errors.append(f"{year}/{number}: {type(exc).__name__}: {str(exc)[:250]}")
    source_rows.append(record)
    print(json.dumps({"year":year,"number":number,"id":stat_id,"status":record["status"],
                      "sheets":record["worksheet_names"][:10],
                      "error_count":len(errors)},ensure_ascii=False),flush=True)
test(len(source_rows)==6 and all(r["status"].startswith("PASS_") for r in source_rows),
     "Six original 2017-2021 municipality compulsory files required")

data={"schema":"c01_2017_2021_original_municipality_compulsory_grade_source_archive_v1",
      "recorded_at_jst":NOW,"sources":source_rows,"source_workbooks":len(source_rows),
      "checks":checks,"errors":errors,"passed":not errors,
      "scope":"2017_2020_TABLE5_MULTI_TABLE_BUNDLE__2021_SEPARATE_GRADE_ALL_PUBLIC",
      "owner_grade_direct_evidence":"NOT_YET_CONFIRMED",
      "owner_school_stage_source_coverage":"44_OF_64_UNCHANGED",
      "rates_or_statistical_analysis":"NOT_PERFORMED"}
OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 2017～2021年度・市町村別集計の義務教育学校一次原Excel探索",
       "",f"記録日時（日本時間）：{NOW}","",
       "各年度のe-Stat「市町村別集計」分類から表番号と統計表名が一致する個別原本IDを直接特定し、未改変原Excelを保全。",
       "2017～2020年度は表5の学校調査一括ワークブック、2021年度は学年別児童生徒数の表4全国計・表5公立。",
       "市町村別の全国シート・公立シートは国立・私立の独立原表ではない。構造精査まで国立・私立の学年段階別原本HOLD。",
       "","| 年度 | 表 | e-Stat個別原本ID | シート数 | SHA256 |",
       "|---|---:|---|---:|---|"]
for r in source_rows:
    lines.append("| %d | %d | %s | %s | %s |"%(r["year"],r["table_number"],r["original_stat_inf_id"],
           r["worksheet_count"] if r["worksheet_count"] is not None else "HOLD",r["source_sha256"] or "HOLD"))
lines+=["",f"検査 {checks}件、不一致 {len(errors)}件。","**在籍分母直接原セル44/64・20区分HOLDを維持。**",
        "今後：表5一括ブックの学校調査票別シートと設置者列を同定し、国立・私立の学年別数が直接存在するかを検査。",
        "証拠JSON："+str(OUT.relative_to(ROOT))]
if errors:lines+=["","未解決："]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
if errors:raise SystemExit("Official municipality primary-source acquisition failed")
