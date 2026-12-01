#!/usr/bin/env python3
"""Archive and inspect FY2017–21 original e-Stat compulsory national/private grades.

Only source originals whose e-Stat exact title, original A1 owner label, XLSX
ZIP and all 47 prefectural row-5 grade totals validate are saved as verified.
The first '全国' sheet is all-ownership, never national/private-specific.
This stage does NOT independently assert concordance to MEXT C01 denominators.
"""
import csv,hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01"
REG=M/"c01_fy2017_2021_compulsory_national_private_unpublished_source_targets_20261201.json"
OUT=M/"c01_fy2017_2021_compulsory_national_private_47pref_original_sha_archive_20261201.json"
CSV=M/"c01_fy2017_2021_compulsory_national_private_47pref_grade_original_cells_20261201.csv"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021_unpublished"
idx=json.loads(REG.read_text(encoding="utf-8"))
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
GRADES=["F","I","L","O","R","U","X","AA","AD"]
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
records=[];pref=[];issues=[];checks=0
def test(ok,msg):
    global checks
    checks+=1
    if not ok:issues.append(msg)
def norm(v):return re.sub(r"\s|　","",v)
def original_title(c,shared):
    inline=c.find(NS+"is")
    if inline is not None:
        return "".join(t.text or "" for t in inline.iter(NS+"t"))
    val=c.find(NS+"v")
    if val is None or val.text is None:return ""
    if c.get("t")=="s" and val.text.isdecimal():
        return shared[int(val.text)] if int(val.text)<len(shared) else ""
    return val.text
for src in idx["entries"]:
    y=src["fiscal_year"];owner=src["school_ownership"]
    r={"fiscal_year":y,"school_ownership":owner,"official_category":src["official_category_url"],
       "statInfId":None,"download_url":None,"original_sha256":None,"original_bytes":None,
       "archive_path":None,"original_A1":None,"original_prefecture_rows":0,
       "source_grade_totals":None,"early_grades_1_6":None,"late_grades_7_9":None,
       "status":"HOLD","errors":[]}
    try:
        page=s.get(src["official_category_url"],timeout=22)
        r["listing_http"]=page.status_code
        page.raise_for_status()
        anchors=BeautifulSoup(page.text,"html.parser").select("a[data-value]")
        valid=[a.get("data-value") for a in anchors if
               re.fullmatch(r"\d{10,14}",a.get("data-value","")) and
               norm(a.get_text(" ",strip=True))==norm(src["exact_e_stat_title"])]
        test(len(set(valid))==1,f"{y}/{owner}: exact official title not unique, candidates={valid}")
        if len(set(valid))!=1:raise ValueError("Missing unique 7/9 original government file ID")
        ident=valid[0];r["statInfId"]=ident
        url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ident}&fileKind=0"
        r["download_url"]=url
        response=s.get(url,timeout=40);r["download_http"]=response.status_code;response.raise_for_status()
        data=response.content;sha=hashlib.sha256(data).hexdigest()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            test(z.testzip() is None,f"{y}/{owner}: original XLSX corrupt")
            book=ET.fromstring(z.read("xl/workbook.xml"))
            sheets=[n.get("name") for n in book.findall(NS+"sheets/"+NS+"sheet")]
            test(len(sheets)==48 and sheets[0]=="全国",f"{y}/{owner}: expected 全国 + 47 prefecture worksheet names")
            if len(sheets)!=48 or sheets[0]!="全国":raise ValueError("Unexpected source sheet layout")
            shared=[]
            if "xl/sharedStrings.xml" in z.namelist():
                vals=ET.fromstring(z.read("xl/sharedStrings.xml"))
                shared=["".join(t.text or "" for t in si.iter(NS+"t")) for si in vals.findall(NS+"si")]
            first=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
            title=next((original_title(c,shared) for c in first.iter(NS+"c") if c.get("r")=="A1"),"")
            r["original_A1"]=title
            expected_owner="国立" if owner=="national" else "私立"
            test("義務教育学校" in title and expected_owner in title,
                 f"{y}/{owner}: incorrect original A1 source title: {title[:120]}")
            if not ("義務教育学校" in title and expected_owner in title):raise ValueError("Original XLSX population title missing")
            sums=[0]*9;count=0;rowfields=["C5","D5","E5"]+[c+"5" for c in GRADES]
            for sheetnum,province in enumerate(sheets[1:],2):
                sh=ET.fromstring(z.read(f"xl/worksheets/sheet{sheetnum}.xml"))
                vals={}
                for c in sh.iter(NS+"c"):
                    coord=c.get("r")
                    if coord in rowfields:
                        v=c.find(NS+"v")
                        if v is not None and v.text is not None:vals[coord]=v.text
                good=all(k in vals and vals[k].isdecimal() for k in rowfields)
                test(good,f"{y}/{owner}/{province}: no complete source row5 grade integers")
                if not good:continue
                gs=[int(vals[c+"5"]) for c in GRADES];n=int(vals["C5"])
                test(sum(gs)==n and int(vals["D5"])+int(vals["E5"])==n,
                     f"{y}/{owner}/{province}: sex or 9 grade totals not additive")
                sums=[a+b for a,b in zip(sums,gs)]
                pref.append({"fiscal_year":y,"school_ownership":owner,"stat_inf_id":ident,
                    "source_xlsx_sha256":sha,"prefecture":province,"source_row":5,
                    "original_total_C5":n,"early_grades_1_6":sum(gs[:6]),
                    "late_grades_7_9":sum(gs[6:]),
                    **{"grade_"+str(i+1):g for i,g in enumerate(gs)}})
                count+=1
            test(count==47,f"{y}/{owner}: only {count}/47 complete official prefecture worksheets")
            test(sum(sums)>0,f"{y}/{owner}: all grade counts zero")
            r["original_prefecture_rows"]=count
            r["source_grade_totals"]=sums
            r["early_grades_1_6"]=sum(sums[:6])
            r["late_grades_7_9"]=sum(sums[6:])
        RAW.mkdir(parents=True,exist_ok=True)
        dest=RAW/f"{y}_compulsory_{owner}_statInfId_{ident}.xlsx"
        dest.write_bytes(data)
        r["original_sha256"]=sha;r["original_bytes"]=len(data)
        r["archive_path"]=str(dest.relative_to(ROOT))
        r["status"]="ORIGINAL_47_PREFECTURE_GRADE_CELLS_SOURCE_VERIFIED" if count==47 else "HOLD_INCOMPLETE_PREFECTURE_COUNT"
    except Exception as e:
        r["errors"].append(type(e).__name__+": "+str(e)[:350])
        issues.append(f"{y}/{owner}: {r['errors'][-1]}")
    records.append(r)
    print(json.dumps({k:r[k] for k in ("fiscal_year","school_ownership","statInfId","original_prefecture_rows","early_grades_1_6","late_grades_7_9","status","errors")},ensure_ascii=False))
test(len(records)==10 and len(pref)==470,f"Expected 10 e-Stat owner source workbooks ×47 prefectures =470, found {len(records)}/{len(pref)}")
passed=not issues and all(x["status"]=="ORIGINAL_47_PREFECTURE_GRADE_CELLS_SOURCE_VERIFIED" for x in records)
obj={"schema":"c01_fy2017_2021_compulsory_national_private_47_pref_original_source_acquisition_v1",
     "recorded_at_jst":NOW,"source_workbooks":records,
     "source_prefecture_rows":len(pref),"source_workbook_count":len(records),
     "checks_total":checks,"errors":issues,"passed":passed,
     "do_not_use_first_zenkoku_sheet_as_owner_value":True,
     "C01_denominator_compatibility":"NOT_YET_CHECKED_IN_THIS_STAGE",
     "statistics_and_rate_analysis":"NOT_PERFORMED"}
OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if pref:
    with CSV.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(pref[0]))
        writer.writeheader();writer.writerows(pref)
if passed:
    for entry,r in zip(idx["entries"],records):
        entry.update({"status":"ORIGINAL_47_PREFECTURE_GRADE_CELLS_SOURCE_VERIFIED",
                      "stat_inf_id":r["statInfId"],"source_original_sha256":r["original_sha256"],
                      "original_archive_path":r["archive_path"]})
    idx["recorded_at_jst"]=NOW
    REG.write_text(json.dumps(idx,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
else:
    raise SystemExit(f"Only {sum(x['original_prefecture_rows']==47 for x in records)}/10 official source books have 47 prefecture grade rows")
