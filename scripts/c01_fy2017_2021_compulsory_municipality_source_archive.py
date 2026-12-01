#!/usr/bin/env python3
"""C01 official FY2017-2021 municipality compulsory school survey source audit.

Five original dataset listing IDs are verified from the exact official
'市町村別集計 学校調査（義務教育学校）' row (2017-20 table 5);
2021 municipality compulsory survey table 4 (all), table 5 (public).
Source-only: inspect original workbook ZIP, sheet headers/first rows, owner
and grade dimensions without inferring data or promoting 44/64 direct gate.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021_municipality"
OUT=META/"c01_fy2017_2021_compulsory_municipality_original_source_archive_20261201.json"
REPORT=ROOT/"docs/C01_FY2017_2021_COMPULSORY_MUNICIPALITY_ORIGINAL_SOURCE_QA_20261201.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
LISTINGS={
2017:("000001110643","000001113677","000001113762"),
2018:("000001123176","000001127555","000001127580"),
2019:("000001135783","000001138966","000001138991"),
2020:("000001148386","000001152646","000001152671"),
2021:("000001161251","000001164587","000001164612","000001164613","000001164618")
}
SOURCES=[
(2017,5,"000031686094","学校数，学級数，生徒数，教員数，職員数"),
(2018,5,"000031812536","学校数，学級数，生徒数，教員数，職員数"),
(2019,5,"000031930398","学校数，学級数，生徒数，教員数，職員数"),
(2020,5,"000032072667","学校数，学級数，生徒数，教員数，職員数"),
(2021,4,"000032189258","学年別児童生徒数 計"),
(2021,5,"000032189259","学年別児童生徒数 公立")
]
s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0 (research original-source integrity audit)"})
checks=0;errors=[];archive=[];lists={}
def test(ok,msg):
    global checks
    checks+=1
    if not ok:errors.append(msg)
def u(year):
    ids=LISTINGS[year]
    return "https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&page=1"+ "".join("&tclass%d=%s"%(i,x) for i,x in enumerate(ids,1))+"&toukei=00400001&tstat=000001011528"
def rows(html):
    soup=BeautifulSoup(html,"html.parser")
    out=[]
    for art in soup.select("article.stat-dataset_list-item"):
        a=art.select_one("a.js-data[data-value]")
        if not a:continue
        m=re.search(r"表番号\s*(\d+)",art.get_text(" ",strip=True))
        out.append({"table":int(m.group(1)) if m else None,"id":a.get("data-value"),
                    "title":" ".join(a.get_text(" ",strip=True).split()),
                    "context":" ".join(art.get_text(" ",strip=True).split())[:160]})
    return out
def workbook(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        test(z.testzip() is None,"Invalid original workbook CRC")
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[s.get("name") for s in book.findall(NS+"sheets/"+NS+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            node=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in si.iter(NS+"t")) for si in node.findall(NS+"si")]
        sheets=[]
        for i,name in enumerate(names,1):
            path="xl/worksheets/sheet%d.xml"%i
            if path not in z.namelist():raise ValueError("Original worksheet missing: "+path)
            root=ET.fromstring(z.read(path))
            first={}
            numeric=0;last=0
            for c in root.iter(NS+"c"):
                coord=c.get("r","")
                m=re.search(r"\d+$",coord)
                if not m:continue
                row=int(m.group());last=max(last,row)
                v=c.find(NS+"v")
                raw=v.text if v is not None else None
                if c.get("t")=="inlineStr":raw="".join(t.text or "" for t in c.iter(NS+"t"))
                if c.get("t")=="s" and raw is not None:raw=shared[int(raw)]
                if row<=10 and raw is not None:first[coord]=str(raw)[:160]
                if raw is not None and re.fullmatch(r"-?\d+(?:\.\d+)?",str(raw)):numeric+=1
            sheets.append({"name":name,"first10":first,"last_row":last,"numeric_cells":numeric})
        return sheets

for year in LISTINGS:
    url=u(year)
    item={"year":year,"listing_url":url,"listing_sha256":None,"original_matching_rows":[]}
    try:
        r=s.get(url,timeout=(8,20));r.raise_for_status()
        item["listing_sha256"]=hashlib.sha256(r.content).hexdigest()
        hits=rows(r.text)
        expect=[(n,id,title) for y,n,id,title in SOURCES if y==year]
        for num,id,title in expect:
            matched=[a for a in hits if a["table"]==num and a["id"]==id and a["title"]==title]
            test(len(matched)==1 and ("義務教育学校" in matched[0]["context"] if year<=2020 and matched else True),
                 "%s/%s source-listing identity did not match precise official row"%(year,num))
            item["original_matching_rows"].extend(matched)
        test(len(item["original_matching_rows"])==len(expect),str(year)+" expected exact original matching file ids")
    except Exception as exc:errors.append(str(year)+" listing "+type(exc).__name__+": "+str(exc)[:230])
    lists[year]=item
    print(json.dumps({"year":year,"listing_matches":len(item["original_matching_rows"])},ensure_ascii=False),flush=True)

for year,num,ID,title in SOURCES:
    rec={"year":year,"table_number":num,"statInfId":ID,"expected_official_title":title,
         "official_listing_url":u(year),
         "official_source_detail":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+ID,
         "official_source_download":"https://www.e-stat.go.jp/stat-search/file-download?statInfId="+ID+"&fileKind=0",
         "original_archive_path":None,"original_sha256":None,"bytes":0,
         "worksheet_count":0,"worksheet_examples":[],"headings":[],"status":"HOLD"}
    prior=len(errors)
    try:
        test(len([m for m in lists[year]["original_matching_rows"] if m["table"]==num and m["id"]==ID])==1,
             str(year)+"/"+str(num)+" official listing match missing")
        r=s.get(rec["official_source_download"],timeout=(8,22));r.raise_for_status()
        blob=r.content
        sh=workbook(blob)
        test(len(sh)>=1 and len(blob)>8000,str(year)+"/"+str(num)+" source workbook empty")
        rec["worksheet_count"]=len(sh)
        rec["worksheet_examples"]=sh[:3]
        rec["worksheet_last_names"]=[x["name"] for x in sh[-3:]]
        rec["numeric_cells_per_first_three"]=[x["numeric_cells"] for x in sh[:3]]
        rec["total_numeric_cells_all_sheets"]=sum(x["numeric_cells"] for x in sh)
        rec["source_has_independent_national_private_grade_owner"]="NOT_ESTABLISHED_FROM_HEADER_AUDIT"
        if len(errors)==prior:
            RAW.mkdir(parents=True,exist_ok=True)
            p=RAW/(str(year)+"_compulsory_municipality_table"+str(num)+"_statInfId_"+ID+"_original.xlsx")
            p.write_bytes(blob)
            rec["original_archive_path"]=str(p.relative_to(ROOT))
            rec["original_sha256"]=hashlib.sha256(blob).hexdigest()
            rec["bytes"]=len(blob)
            rec["status"]="PASS_ORIGINAL_XLSX_ARCHIVED_SCOPE_INSPECTION_PENDING"
        else:rec["status"]="HOLD_XLSX_SOURCE_STRUCTURE"
    except Exception as exc: errors.append(str(year)+"/"+str(num)+" "+type(exc).__name__+": "+str(exc)[:230])
    archive.append(rec)
    print(json.dumps({"year":year,"table":num,"source":ID,"sheets":rec["worksheet_count"],"status":rec["status"]},ensure_ascii=False),flush=True)
test(len(archive)==6 and all(x["status"].startswith("PASS_") for x in archive),
     "Six verified municipality school originals required")
out={"schema":"c01_fy2017_2021_compulsory_municipality_originals_v1",
     "recorded_at_jst":NOW,"official_listings":list(lists.values()),
     "original_workbooks":archive,"checks":checks,"errors":errors,"passed":not errors,
     "direct_grade_ownership_status":"NOT_YET_VERIFIED",
     "denominator_gate":"44_OF_64_UNCHANGED",
     "rates_or_statistical_analysis":"NOT_PERFORMED"}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01：2017～2021年度 市町村別義務教育学校原表取得・構造監査","",
       "記録日時（日本時間）："+NOW,"",
       "公式e-Stat市町村別集計の該当行から原表ID・タイトルを個別確認し、元ExcelとSHA256を保全。",
       "2021年度の表4・5と、それ以前の表5は、同一表番号でも内容が異なるため無条件に合算しない。",
       "| 年度 | 表番号 | 原表ID | 原Excelシート数 | SHA256 |",
       "|---|---:|---|---:|---|"]
for x in archive:
    lines.append("| %d | %d | %s | %d | %s |"%(x["year"],x["table_number"],x["statInfId"],x["worksheet_count"],x["original_sha256"] or "HOLD"))
lines+=["",f"整合性検査：{checks}件、不一致：{len(errors)}件。",
        "学年別×国立私立が直接独立表示されたかは、この取得段階では未判定。",
        "**学校段階別直接原本ゲート44/64・残20/64は維持**。不登校率・統計分析を行わない。"]
if errors:lines+=["","未解決："]+["- "+e for e in errors]
REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
if errors:raise SystemExit("Source municipality original acquisition verification failed")
