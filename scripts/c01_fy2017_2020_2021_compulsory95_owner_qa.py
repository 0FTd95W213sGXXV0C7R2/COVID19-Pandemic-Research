#!/usr/bin/env python3
"""C01: verified same-row e-Stat IDs, FY2017/20/21 compulsory school table95.

Primary source Excel archive and school ownership arithmetic only. Neither
school count nor a total-minus-public reconstruction is an independent grade
headcount original; C01 44/64 directly sourced gate stays unchanged.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01";RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
DOC=ROOT/"docs/C01_FY2017_2020_2021_COMPULSORY95_SCHOOL_COUNTS_SOURCE_AUDIT_20261201.md"
OUT=META/"c01_fy2017_2020_2021_compulsory95_school_counts_source_qa_20261201.json"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
IDS={2017:"000031656725",2020:"000032040478",2021:"000032155947"}
CATS={
2017:("000001110643","000001110644","000001110645","000001110651"),
2020:("000001148386","000001148404","000001148405","000001148411"),
2021:("000001161251","000001161406","000001161407","000001161413")
}
checks=0;errors=[];items=[]
def check(value,message):
    global checks
    checks+=1
    if not value:errors.append(message)
def workbook(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None,"XLSX ZIP CRC invalid")
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[s.get("name") for s in book.findall(NS+"sheets/"+NS+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            strings=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in si.iter(NS+"t")) for si in strings.findall(NS+"si")]
        out=[]
        for n,name in enumerate(names,1):
            root=ET.fromstring(z.read("xl/worksheets/sheet"+str(n)+".xml"))
            cells={}
            for c in root.iter(NS+"c"):
                pos=c.get("r","")
                m=re.search(r"\d+$",pos)
                if not m or int(m.group())>72:continue
                v=c.find(NS+"v");text=v.text if v is not None else None
                if c.get("t")=="s" and text is not None:text=shared[int(text)]
                if c.get("t")=="inlineStr":text="".join(t.text or "" for t in c.iter(NS+"t"))
                if text is not None:cells[pos]=str(text)
            out.append({"sheet":name,"cells_first_72_rows":cells})
        return out
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (educational official original XLSX audit)"})
for year,id in IDS.items():
    cats=CATS[year]
    url=("https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&page=1"
         + "".join("&tclass"+str(k)+"="+v for k,v in enumerate(cats,1))
         + "&toukei=00400001&tstat=000001011528")
    record={"fiscal_year":year,"table_number":95,"official_stat_infid":id,
        "official_title":"都道府県別学校数","official_category":url,
        "official_individual_url":"https://www.e-stat.go.jp/stat-search/files?stat_infid="+id,
        "identity_evidence":"OFFICIAL_ESTAT_CATEGORY_SAME_ROW_95_TITLE_STATINFID_AND_DOWNLOAD",
        "sha256":None,"archive_path":None,"original_bytes":None,"sheets":[],
        "school_count_owner_original":None,"school_count_prefecture_check":"HOLD",
        "status":"HOLD_ORIGINAL_NOT_YET_ARCHIVED"}
    prior_errors=len(errors)
    try:
        resp=s.get("https://www.e-stat.go.jp/stat-search/file-download?statInfId="+id+"&fileKind=0",
                   timeout=(7,22));record["http"]=resp.status_code;resp.raise_for_status()
        data=resp.content
        sheets=workbook(data)
        record["sheets"]=[{"sheet":s0["sheet"],
            "first_12_rows":{k:v for k,v in s0["cells_first_72_rows"].items() if int(re.search(r"\d+$",k).group())<=12}}
            for s0 in sheets]
        check(len(sheets)>=1 and sheets[0]["sheet"]=="95",
              f"{year}: source original must be table95")
        check(len(data)>10000,f"{year}: source original unusually short")
        c=sheets[0]["cells_first_72_rows"]
        old=(year<2021)
        if old:
            label=c.get("B10","")
            check(("29" if year==2017 else "令和2") in label,
                  f"{year}: original row10 is not target year")
            columns=("F","I","K","AB")
            n={col:int(c[col+"10"]) if c.get(col+"10","").isdecimal() else None for col in columns}
            check(all(x is not None for x in n.values()),
                  f"{year}: original row10 owner cells not numeric")
            if all(x is not None for x in n.values()):
                check(n["F"]==n["I"]+n["K"]+n["AB"],
                      f"{year}: original owner school counts not additive")
                record["school_count_owner_original"]={"all":n["F"],"national":n["I"],"public":n["K"],"private":n["AB"]}
                # Table95 old-layout prefecture rows include blank regional spacers.
                pref=[]
                for row in range(11,73):
                    name=c.get("C"+str(row))
                    if not name:continue
                    vals=[c.get(col+str(row),"") for col in columns]
                    if not all(v.isdecimal() for v in vals):continue
                    vals=list(map(int,vals))
                    check(vals[0]==vals[1]+vals[2]+vals[3],
                          f"{year} {name}: pref school counts owner sum mismatch")
                    pref.append({"name":name,"source_row":row,"all":vals[0],"national":vals[1],"public":vals[2],"private":vals[3]})
                check(len(pref)==47 and len({v["name"] for v in pref})==47,
                      f"{year}: expected unique 47 prefecture original school rows")
                if len(pref)==47:
                    for col,key in zip(columns,("all","national","public","private")):
                        check(sum(row[key] for row in pref)==record["school_count_owner_original"][key],
                              f"{year}: 47 prefectures do not equal national original owner total "+key)
                    record["school_count_prefecture_check"]="PASS_47_PREFECTURES"
                record["prefecture_rows"]=pref
        else:
            # New FY2021 workbook may have shifted row/column coordinates.
            # Archive and expose first12 original cells; do not silently reuse 2020 layout.
            record["school_count_prefecture_check"]="HOLD_NEW_2021_LAYOUT_PENDING_OWNER_CELL_AUDIT"
        if len(errors)==prior_errors:
            RAW.mkdir(parents=True,exist_ok=True)
            target=RAW/(str(year)+"_compulsory_education_schoolcount_95_statInfId_"+id+"_original.xlsx")
            target.write_bytes(data)
            record["sha256"]=hashlib.sha256(data).hexdigest()
            record["archive_path"]=str(target.relative_to(ROOT))
            record["original_bytes"]=len(data)
            record["status"]="PASS_ARCHIVED_47_PREFECTURE_OWNER_SCHOOL_COUNT" if old else "PASS_ARCHIVED_SOURCE_ONLY__2021_OWNER_LAYOUT_PENDING"
        else:record["status"]="HOLD_ORIGINAL_CELL_CHECKS_FAILED"
    except Exception as e:
        errors.append(f"{year}: {type(e).__name__}: {str(e)[:300]}")
    items.append(record)
    print(json.dumps({"year":year,"id":id,"status":record["status"],
        "counts":record["school_count_owner_original"],"checks":checks,"errors":errors[prior_errors:]},ensure_ascii=False),flush=True)
check(len(items)==3 and all(r["status"].startswith("PASS_") for r in items),
      "All three source government workbooks required")
result={"schema":"c01_fy2017_2020_2021_compulsory95_47pref_original_v1",
        "recorded_at_jst":STAMP,"sources":items,"checks":checks,"errors":errors,
        "passed":not errors,"direct_grade_stage_source_status":"44_OF_64_UNCHANGED",
        "grade_stage_from_school_count":"NEVER_ADOPTED",
        "statistics":"NOT_PERFORMED"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# C01 FY2017・2020・2021義務教育学校：表95原Excel直接原本監査",
     "",f"日本時間記録：{STAMP}","",
     "公式e-Stat各年度カテゴリの表95『都道府県別学校数』の同一掲載行からID・Excelを独立確認。原ExcelをSHA256付きで保管。",
     f"原表チェック数 {checks}、エラー {len(errors)}。","",
     "| 年度 | 表95公式ID | 学校数（全国／国／公／私） | 都道府県別監査 |","|---|---|---|---|"]
for r in items:
    c=r["school_count_owner_original"]
    count=(f"{c['all']}／{c['national']}／{c['public']}／{c['private']}" if c else "HOLD：原セル列構造未検証")
    doc.append(f"| {r['fiscal_year']} | {r['official_stat_infid']} | {count} | {r['school_count_prefecture_check']} |")
doc+=["","2021年度のセル配置は旧年度と異なる可能性があるため、元Excelの表構造確認なしに学校数を採用しない。",
       "**学校数は在籍児童生徒数の直接原セルではない。直接照合済み44/64のゲートは変更しない。**",
       "国立・私立の学年別独立原資料は引き続きHOLD。"]
if errors:doc+=["","エラー："]+["- "+x for x in errors]
DOC.write_text("\n".join(doc)+"\n",encoding="utf-8")
if errors:raise SystemExit("C01 table95 official original QA failed")
