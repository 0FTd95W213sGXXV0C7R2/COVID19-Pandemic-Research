#!/usr/bin/env python3
"""Archive 2017 e-Stat School Basic original table102; audit all/public early grades.

The official identifier is separately grounded in an actual e-Stat table102
metadata page. The historic XLSX has split ruby-containing header cells, not
modern A1, and FY2017 original data is in row 9 (FY2016 row 7). Do not
misstate original cell coordinates, infer national/private counts, or analyze rates.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01";RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
STAT="000031656732"
URL="https://www.e-stat.go.jp/stat-search/files?stat_infid="+STAT
DL="https://www.e-stat.go.jp/stat-search/file-download?statInfId="+STAT+"&fileKind=0"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
OLD=json.loads((M/"c01_fy2017_2021_school_basic_seven_exact_id_original_sha_archive_20261201.json").read_text(encoding="utf-8"))
C01=json.loads((M/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json").read_text(encoding="utf-8"))
checks=0;errors=[]
def check(good,why):
    global checks
    checks+=1
    if not good:errors.append(why)
def getval(c,shared):
    v=c.find(NS+"v");val=v.text if v is not None else None
    if c.get("t")=="inlineStr":
        t=c.find(NS+"is")
        val="".join(n.text or "" for n in t.iter(NS+"t")) if t is not None else val
    if val is not None and c.get("t")=="s":
        val=shared[int(val)] if val.isdecimal() and int(val)<len(shared) else None
    return val
record={"schema":"c01_2017_school_basic_compulsory102_primary_original_direct_owner_audit_v1",
"recorded_at_jst":NOW,"official_metadata_url":URL,"official_download_url":DL,
"stat_inf_id":STAT,"source_year":2017,"original_sha256":None,"original_archive_path":None,
"original_source_worksheet_count":0,"owner_direct_cases":[],"checks_total":0,"errors":[],
"status":"HOLD","cross_year_analysis":"NOT_PERFORMED"}
try:
    r=requests.get(DL,headers={"User-Agent":"Mozilla/5.0","Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"},timeout=(15,40))
    record["download_http"]=r.status_code;r.raise_for_status()
    blob=r.content
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        check(z.testzip() is None,"Original 2017 source has ZIP checksum failure")
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[n.get("name") for n in book.findall(NS+"sheets/"+NS+"sheet")]
        check(names==["102(2-1)","102(2-2)"],
              "2017 official table102 must contain nationwide/all and public sheets")
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            ss=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in si.iter(NS+"t")) for si in ss.findall(NS+"si")]
        original={}
        for i,name in enumerate(names,1):
            xml=ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            cells={}
            for c in xml.iter(NS+"c"):
                ref=c.get("r","");m=re.search(r"\d+$",ref)
                if not m or int(m.group())>9:continue
                value=getval(c,shared)
                if value is not None:cells[ref]=str(value)
            original[name]=cells
        record["original_source_worksheet_count"]=len(original)
        check("102" in original["102(2-1)"].get("P2","") and
              "学" in original["102(2-1)"].get("P2","") and
              "生" in original["102(2-1)"].get("Q2",""),
              "Original 2017 table102 legacy split row2 source title mismatch")
        for owner,sec in (("all","102(2-1)"),("public","102(2-2)")):
            e=next(v for v in OLD["entries"] if v["fiscal_year"]==2017 and v["school"]=="elementary")
            src=e["sheets"][0 if owner=="all" else 2]["first10"]
            elementary=int(src["F9"])
            b=original[sec]
            cols="IJKLMNOPQRSTUVWXYZ"
            vals=[b.get(c+"9") for c in cols]
            check(all(v is not None and v.isdecimal() for v in vals),
                  f"2017/{owner}: original compulsory 9-year grade value missing")
            if not all(v is not None and v.isdecimal() for v in vals):continue
            original_early=sum(int(v) for v in vals[:12])
            original_late=sum(int(v) for v in vals[12:])
            full=b.get("F9")
            check(full is not None and full.isdecimal() and
                  original_early+original_late==int(full),
                  f"2017/{owner}: compulsory original 9-grade and source total mismatch")
            pubs=[v for v in C01["owner_rows"] if v["year"]==2017 and
                  v["school_type"]=="elementary" and v["school_ownership"]==owner]
            check(len(pubs)==1,f"2017/{owner}: original MEXT C01 reference missing")
            expected=pubs[0]["published_C01_enrollment"]
            check(elementary+original_early==expected,
                  f"2017/{owner}: original source 48+102 != C01 original")
            record["owner_direct_cases"].append({"school_type":"elementary",
                "school_ownership":owner,"original_school_only":elementary,
                "original_school_48_source":"48(4-"+("1" if owner=="all" else "3")+")!F9",
                "compulsory_early_source":original_early,
                "compulsory_late_source":original_late,
                "original_compulsory_source_cells":[sec+"!"+c+"9" for c in cols[:12]],
                "C01_original_enrollment":expected,
                "independently_direct_source_matched":elementary+original_early==expected})
    RAW.mkdir(parents=True,exist_ok=True)
    file=RAW/("2017_compulsory_education_statInfId_"+STAT+"_original.xlsx")
    file.write_bytes(blob)
    record["original_sha256"]=hashlib.sha256(blob).hexdigest()
    record["original_archive_path"]=str(file.relative_to(ROOT))
    check(len(record["owner_direct_cases"])==2 and
          all(x["independently_direct_source_matched"] for x in record["owner_direct_cases"]),
          "Both 2017 elementary all/public original source cases required")
except Exception as exc:
    errors.append(type(exc).__name__+": "+str(exc)[:400])
record["checks_total"]=checks;record["errors"]=errors;record["status"]="PASS_DIRECT_SOURCE_2017_ELEMENTARY_ALL_PUBLIC" if not errors else "HOLD"
p=M/"c01_fy2017_compulsory102_original_direct_owner_source_20261201.json"
p.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"pass":not errors,"checks":checks,"errors":errors,"cases":record["owner_direct_cases"]},ensure_ascii=False))
if errors:raise SystemExit("Original 2017 compulsory 102 stage source verification failed")
