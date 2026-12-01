#!/usr/bin/env python3
"""FY2017-21 old e-Stat unpublished category correction and FY17/20/21 table95 archive.
No independent national/private 9-grade promotion.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as E
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
OUT=META/"c01_fy2017_2021_unpublished_owner_grade_listing_and_95_source_audit_20261201.json"
DOC=ROOT/"docs/C01_FY2017_2021_UNPUBLISHED_OWNER_GRADE_LISTING_AND_TABLE95_SOURCE_20261201.md"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
OLD={2017:("000001110643","000001113677","000001113678","000001113683"),
2018:("000001123176","000001127555","000001127556","000001127561"),
2019:("000001135783","000001138966","000001138967","000001138972"),
2020:("000001148386","000001152646","000001152647","000001152652"),
2021:("000001161251","000001164587","000001164588","000001164593")}
PUBLIC={2017:("000001110643","000001110644","000001110645","000001110651","000031656725"),
2020:("000001148386","000001148404","000001148405","000001148411","000032040478"),
2021:("000001161251","000001161406","000001161407","000001161413","000032155947")}
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (academic source verification)"})
errors=[];checks=0;old=[];books=[]
def test(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def url(parts):
    return "https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&page=1"+ "".join("&tclass%d=%s"%(i,x) for i,x in enumerate(parts,1))+"&toukei=00400001&tstat=000001011528"
def listing(u):
    r=session.get(u,timeout=(7,18));r.raise_for_status()
    rows=[]
    for art in BeautifulSoup(r.text,"html.parser").select("article.stat-dataset_list-item"):
        a=art.select_one("a.js-data[data-value]")
        if a:
            m=re.search(r"表番号\s*(\d+)",art.get_text(" ",strip=True))
            rows.append({"num":int(m.group(1)) if m else None,
                         "title":" ".join(a.get_text(" ",strip=True).split()),
                         "id":a.get("data-value")})
    return r,rows
def workbook(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        test(z.testzip() is None,"Excel ZIP member CRC corrupted")
        names=[s.get("name") for s in E.fromstring(z.read("xl/workbook.xml")).findall(NS+"sheets/"+NS+"sheet")]
        strings=[]
        if "xl/sharedStrings.xml" in z.namelist():
            strings=["".join(t.text or "" for t in e.iter(NS+"t")) for e in E.fromstring(z.read("xl/sharedStrings.xml")).findall(NS+"si")]
        details=[]
        for n,name in enumerate(names,1):
            root=E.fromstring(z.read("xl/worksheets/sheet%d.xml"%n))
            cells={}
            for cell in root.iter(NS+"c"):
                ref=cell.get("r","");m=re.search(r"\d+$",ref)
                if not m or int(m.group())>72:continue
                v=cell.find(NS+"v")
                val=v.text if v is not None else None
                if cell.get("t")=="inlineStr":val="".join(t.text or "" for t in cell.iter(NS+"t"))
                if cell.get("t")=="s" and val is not None:val=strings[int(val)]
                if val is not None:cells[ref]=str(val)[:140]
            details.append({"name":name,"cells":cells})
        return details

for year,groups in OLD.items():
    row={"year":year,"category":url(groups),"expected_table_range":"117-156" if year<=2018 else "121-160",
         "listing_sha256":None,"listed":0,"first":None,"last":None,
         "owner_grade_7_9_matches":[],"status":"HOLD"}
    try:
        resp,entries=listing(row["category"])
        row.update({"listing_sha256":hashlib.sha256(resp.content).hexdigest(),
                    "listed":len(entries),"first":entries[0]["num"] if entries else None,
                    "last":entries[-1]["num"] if entries else None})
        start=117 if year<=2018 else 121
        test([r["num"] for r in entries]==list(range(start,start+40)),
             str(year)+": exact historical 40 listing table numbering unexpected")
        row["owner_grade_7_9_matches"]=[r for r in entries if r["num"] in (7,9)
            or ("学年別児童生徒数" in r["title"] and ("国立" in r["title"] or "私立" in r["title"]))]
        test(len(row["owner_grade_7_9_matches"])==0,str(year)+": owner grade title found; correction review required")
        row["status"]="PASS_NO_OWNER_GRADE_7_9_IN_THIS_40_TABLE_CATEGORY"
    except Exception as exc:errors.append(str(year)+" listing "+str(exc)[:230])
    old.append(row)
    print(json.dumps({"year":year,"category":row["status"],"count":row["listed"]},ensure_ascii=False),flush=True)

for year,tup in PUBLIC.items():
    ID=tup[4]
    row={"year":year,"statInfId":ID,"table":95,"listing":url(tup[:4]),
         "official_detail":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+ID,
         "original_url":"https://www.e-stat.go.jp/stat-search/file-download?statInfId="+ID+"&fileKind=0",
         "archive_path":None,"sha256":None,"bytes":None,"worksheets":[],
         "status":"HOLD"}
    before=len(errors)
    try:
        page,entries=listing(row["listing"])
        hits=[r for r in entries if r["num"]==95 and r["title"]=="都道府県別学校数"]
        test(len(hits)==1 and hits[0]["id"]==ID if len(hits)==1 else False,
             str(year)+": 95 title/year/id row proof failed")
        if len(hits)!=1 or hits[0]["id"]!=ID: raise ValueError("No identical official row95 ID")
        r=session.get(row["original_url"],timeout=(7,18));r.raise_for_status()
        blob=r.content
        sheets=workbook(blob)
        row["worksheets"]=sheets
        test(bool(sheets) and all(x["name"].startswith("95") for x in sheets),
             str(year)+": original 95 worksheet identity failed")
        test(len(blob)>10000,str(year)+": original XLSX unexpectedly small")
        if len(errors)==before:
            RAW.mkdir(parents=True,exist_ok=True)
            p=RAW/(str(year)+"_compulsory_education_schoolcount_95_statInfId_"+ID+"_original.xlsx")
            p.write_bytes(blob)
            row["archive_path"]=str(p.relative_to(ROOT))
            row["sha256"]=hashlib.sha256(blob).hexdigest()
            row["bytes"]=len(blob)
            row["status"]="PASS_ARCHIVED_ORIGINAL_TABLE95_SOURCE_ONLY"
        else:row["status"]="HOLD_STRUCTURE_ERRORS"
    except Exception as exc:errors.append(str(year)+" table95 "+type(exc).__name__+": "+str(exc)[:230])
    books.append(row)
    print(json.dumps({"year":year,"source95":row["status"],"sheets":[x["name"] for x in row["worksheets"]]},ensure_ascii=False),flush=True)

test(len(old)==5 and all(x["status"].startswith("PASS_") for x in old),"Historical listing 5-year coverage incomplete")
test(len(books)==3 and all(x["status"].startswith("PASS_") for x in books),"Original table95 three-year acquisition incomplete")
data={"schema":"c01_fy2017_2021_old_unpublished_category_and_table95_audit_v1",
      "recorded_at_jst":STAMP,"historical_unpublished_categories":old,
      "table95_originals":books,"checks":checks,"errors":errors,"passed":not errors,
      "interpretation":"OLD_CATEGORY_DOES_NOT_LIST_2022_STYLE_TABLE7_9;OTHER_CATEGORIES_NOT_EXCLUDED",
      "denominator_direct_stage_coverage":"44_OF_64_UNCHANGED","rates":"NOT_COMPUTED"}
OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01・2017～2021年度の未掲載集計原表の識別監査と表95原本","",
       "記録日時（日本時間）："+STAMP,"",
       "2017～2018年度の旧未掲載集計は表117～156、2019～2021年度は表121～160を掲載。",
       "2022年方式の表7（国立）・表9（私立）の学年別児童生徒数は、これら特定の40表分類には含まれない。",
       "**他の分類や統計資料に存在しないとは判定していない。**",
       "国立・私立の学年別直接照合は保留を維持。","",
       "| 年度 | 旧未掲載集計番号 | 表95個別ID | SHA256 |",
       "|---|---|---|---|"]
for row in old:
    src=next((z for z in books if z["year"]==row["year"]),None)
    lines.append("| %d | %s | %s | %s |"%(row["year"],row["expected_table_range"],
         src["statInfId"] if src else "2018/2019取得済",
         src["sha256"] if src else "既存原本参照"))
lines+=["",f"検証{checks}件、不一致{len(errors)}件。","C01の学校段階別独立原本照合44/64、残20/64を変更しない。",
        "表95は学校数の一次資料であり、9学年別人数の直接セルではない。","監査JSON："+str(OUT.relative_to(ROOT))]
if errors:lines+=["","未解決："]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
if errors:raise SystemExit("Historical e-Stat listing and table95 audit not PASS")
