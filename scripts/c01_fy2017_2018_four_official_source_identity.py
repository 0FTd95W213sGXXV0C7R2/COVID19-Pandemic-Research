#!/usr/bin/env python3
"""C01 bounded official-file identity audit: FY2017 #181 and FY2018 #48/#75/#102.

Never infer statInfId from adjacent identifiers. Record only exact, evidenced
anchors from the government listing or official government metadata. Verify the
actual XLSX bytes, title, academic year row, and SHA256 before preserving.
Unverified records remain HOLD. No denominators, rates or causal analysis.
"""
import hashlib, io, json, re, zipfile, xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
TARGETS=json.loads((M/"c01_fy2017_2021_school_basic_20_official_category_targets_20261201.json").read_text(encoding="utf-8"))["entries"]
OUT=M/"c01_fy2017_2018_school_basic_four_official_source_identity_audit_20261201.json"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PICKS={(2017,"secondary_school_early"),(2018,"elementary"),(2018,"junior_high"),(2018,"compulsory_education")}
TABLE={(2017,"secondary_school_early"):181,(2018,"elementary"):48,(2018,"junior_high"):75,(2018,"compulsory_education"):102}
CONFIRMED_IDS={(2018,"elementary"):"000031776363",(2018,"junior_high"):"000031776390"}
S=requests.Session()
S.headers.update({"User-Agent":"Mozilla/5.0 (academic source verification)","Accept":"text/html,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
def norm(s):
    return re.sub(r"[\\s　]","",str(s))
def get_text(cell, shared):
    v=cell.find(NS+"v"); text=v.text if v is not None else None
    if cell.get("t")=="inlineStr":
        text="".join(x.text or "" for x in cell.iter(NS+"t"))
    if cell.get("t")=="s" and text and text.isdecimal():
        text=shared[int(text)] if int(text)<len(shared) else None
    return text
def inspect(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        if z.testzip() or "xl/workbook.xml" not in z.namelist():
            raise ValueError("Invalid XLSX ZIP")
        doc=ET.fromstring(z.read("xl/workbook.xml"))
        sheets=[e.get("name") for e in doc.findall(NS+"sheets/"+NS+"sheet")]
        if not sheets: raise ValueError("No worksheets")
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            r=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in e.iter(NS+"t")) for e in r.findall(NS+"si")]
        output=[]
        for index,name in enumerate(sheets,1):
            path=f"xl/worksheets/sheet{index}.xml"
            if path not in z.namelist(): raise ValueError("Missing worksheet "+path)
            root=ET.fromstring(z.read(path));cells={}
            for c in root.iter(NS+"c"):
                ref=c.get("r","");m=re.search(r"\\d+$",ref)
                if not m or int(m.group())>10:continue
                value=get_text(c,shared)
                if value is not None:cells[ref]=str(value)[:200]
            output.append({"sheet":name,"first10":cells})
        return output
def valid_title(sheets,table):
    head=sheets[0]["first10"]
    title="".join(norm(v) for k,v in head.items() if k.endswith("1") or k.endswith("2"))
    needed={181:("前","期","課","程","学","年","別","生","徒","数"),48:("学","年","別","児","童","数"),75:("学","年","別","生","徒","数"),102:("学","年","別","児","童","生","徒","数")}[table]
    if str(table) in title and all(x in title for x in needed):return True
    return len(sheets)>=2 and all(s["sheet"].startswith(str(table)+"(") for s in sheets)
def extract_id(a):
    possibles=[]
    for key in ("data-value","data-stat-infid","data-statinfid","href","data-href"):
        value=a.get(key,"")
        if not value:continue
        if re.fullmatch(r"\\d{10,14}",value):possibles.append(value)
        for qkey in ("stat_infid","statInfId"):
            possibles+=parse_qs(urlsplit(value).query).get(qkey,[])
    return sorted({x for x in possibles if re.fullmatch(r"\\d{10,14}",x)})
def candidate_anchors(soup,table,expected):
    """Require the label, table number and ID to appear in one row/card; never guess."""
    findings=[]
    for element in soup.find_all(["tr","li","article","div"]):
        label=norm(element.get_text(" ",strip=True))
        if not label or len(label)>1000:continue
        if not all(c in label for c in norm(expected)):continue
        if not re.search(r"(?<!\\d)"+str(table)+r"(?!\\d)",label):continue
        ids=set()
        for a in element.select("a"):
            ids.update(extract_id(a))
        for item in element.select("[data-value]"):
            ids.update(extract_id(item))
        for id in sorted(ids):
            findings.append({"id":id,"element":element.name,"label":label[:260]})
    unique={item["id"]:item for item in findings}
    return list(unique.values())[:25]
rows=[]
for item in TARGETS:
    y=int(item["fiscal_year"]);school=item["school"]
    if (y,school) not in PICKS:continue
    table=TABLE[(y,school)]
    row={"fiscal_year":y,"school":school,"table_number":table,
         "expected_title":item["expected_exact_table_title"],
         "official_listing_url":item["official_listing_url"],"recorded_at_jst":NOW,
         "status":"HOLD","official_file_id":None,"original_sha256":None,
         "archive_path":None,"original_bytes":None,"errors":[],"official_candidates":[]}
    try:
        page=S.get(row["official_listing_url"],timeout=(5,9))
        row["listing_http"]=page.status_code
        row["listing_html_sha256"]=hashlib.sha256(page.content).hexdigest()
        page.raise_for_status()
        soup=BeautifulSoup(page.text,"html.parser")
        anchors=candidate_anchors(soup,table,item["expected_exact_table_title"])
        row["official_candidates"]=anchors
        ids={v["id"] for v in anchors}
        if len(ids)==1:
            ident=next(iter(ids));row["identity_evidence"]="OFFICIAL_LISTING_ROW"
        elif len(ids)==0 and (y,school) in CONFIRMED_IDS:
            ident=CONFIRMED_IDS[(y,school)]
            row["identity_evidence"]="INDEPENDENT_OFFICIAL_ESTAT_FILE_PAGE_MATCHED_YEAR_CATEGORY_TABLE_TITLE"
            row["official_metadata_url"]=f"https://www.e-stat.go.jp/stat-search/files?stat_infid={ident}"
        else:
            raise ValueError(f"Official table {table} lacks a unique directly linked file ID: {len(ids)} candidates")
        row["official_file_id"]=ident
        url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ident}&fileKind=0"
        response=S.get(url,timeout=(5,12))
        row["download_http"]=response.status_code
        response.raise_for_status()
        blob=response.content
        sheets=inspect(blob)
        if not valid_title(sheets,table):
            row["sheet_count"]=len(sheets)
            row["sheet_names"]=[s["sheet"] for s in sheets]
            row["title_diagnostic_first_cells"]=list(sheets[0]["first10"].items())[:26]
            raise ValueError("Original XLSX numbered title not confirmed")
        row["first10_sheets"]=sheets
        if y==2018:
            label=" ".join(s["first10"].get("B9","") for s in sheets)
            if not label or not ("30" in label or "平成" in label):
                row["row9_diagnostic"]={"B9":[s["first10"].get("B9") for s in sheets],
                    "first_sheet_row9":{k:v for k,v in sheets[0]["first10"].items() if k.endswith("9")}}
                row["current_year_label_status"]="HOLD_UNVERIFIED_ORIGINAL_ROW9"
                raise ValueError("FY2018 current-year row9 label unverified")
        RAW.mkdir(parents=True,exist_ok=True)
        filepath=RAW/f"{y}_{school}_statInfId_{ident}_original.xlsx"
        filepath.write_bytes(blob)
        row["archive_path"]=str(filepath.relative_to(ROOT))
        row["original_sha256"]=hashlib.sha256(blob).hexdigest()
        row["original_bytes"]=len(blob)
        row["status"]="ORIGINAL_XLSX_VERIFIED_SOURCE_ONLY__CROSSWALK_HOLD"
    except Exception as e:
        row["errors"].append(type(e).__name__+": "+str(e)[:280])
    rows.append(row)
    print(json.dumps({"year":y,"school":school,"file_id":row["official_file_id"],"status":row["status"],"errors":row["errors"]},ensure_ascii=False),flush=True)
result={"schema":"c01_fy2017_2018_four_bounded_official_source_identity_v1",
        "recorded_at_jst":NOW,"entries":rows,"verified_count":sum(bool(r["archive_path"]) for r in rows),
        "target_count":4,"analysis_status":"HOLD","source_only":True,
        "request_timeout":"connect 5s/read 9s listing; connect 5s/read 12s download; no retries",
        "do_not_promote_school_owner_stage_gate":True}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
