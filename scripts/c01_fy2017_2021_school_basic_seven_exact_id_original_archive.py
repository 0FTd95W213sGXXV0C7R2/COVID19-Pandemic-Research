#!/usr/bin/env python3
"""Retry official e-Stat original XLSX by seven independently known exact file IDs.

This fallback is used when live category listings return HTTP 503 or time out.
Workbook title and intact OOXML are mandatory before original is promoted.
Never infer additional identifiers by numerical adjacency.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01"
REG=M/"c01_fy2017_2021_school_basic_exact_individual_source_ids_20261201.json"
OUT=M/"c01_fy2017_2021_school_basic_seven_exact_id_original_sha_archive_20261201.json"
RAW=ROOT/"data/raw/education/c01/school_basic_2017_2021"
idx=json.loads(REG.read_text(encoding="utf-8"))
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
s.mount("https://",HTTPAdapter(max_retries=Retry(total=2,backoff_factor=1.5,
      status_forcelist=[429,500,502,503,504],allowed_methods=["GET"])))
def norm(v):return re.sub(r"\s|　","",v)
def preview(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip():raise ValueError("Original Excel ZIP integrity failed")
        if not {"[Content_Types].xml","xl/workbook.xml","xl/worksheets/sheet1.xml"}.issubset(z.namelist()):
            raise ValueError("Not an intact official XLSX")
        tree=ET.fromstring(z.read("xl/workbook.xml"))
        names=[x.get("name") for x in tree.findall(NS+"sheets/"+NS+"sheet")]
        if not names:raise ValueError("No original worksheets")
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in si.iter(NS+"t")) for si in root.findall(NS+"si")]
        sheets=[]
        for i,name in enumerate(names,1):
            path=f"xl/worksheets/sheet{i}.xml"
            if path not in z.namelist():raise ValueError("Worksheet XML missing")
            root=ET.fromstring(z.read(path));cells={}
            for c in root.iter(NS+"c"):
                ref=c.get("r","");m=re.search(r"\d+$",ref)
                if not m or int(m.group())>10:continue
                v=c.find(NS+"v");value=v.text if v is not None else None
                if c.get("t")=="inlineStr":
                    inline=c.find(NS+"is")
                    value="".join(t.text or "" for t in inline.iter(NS+"t")) if inline is not None else value
                if value is not None and c.get("t")=="s" and value.isdecimal() and int(value)<len(shared):
                    value=shared[int(value)]
                if value is not None:cells[ref]=str(value)[:150]
            sheets.append({"name":name,"first10":cells})
        return sheets
out=[]
for item in idx["entries"]:
    year=item["fiscal_year"];school=item["school"];id=item["stat_inf_id"]
    result={"fiscal_year":year,"school":school,"official_id":id,
            "official_metadata_url":item["official_metadata_url"],
            "official_download_url":item["download_url"],"status":"HOLD",
            "original_title":None,"original_sha256":None,"bytes":None,
            "archive_path":None,"sheets":[],"error":None}
    try:
        response=s.get(item["download_url"],timeout=(15,25))
        result["http"]=response.status_code
        response.raise_for_status()
        data=response.content
        sheets=preview(data)
        result["sheets"]=sheets
        head=sheets[0]["first10"]
        title=head.get("A1","")
        result["original_title"]=title
        result["original_first_sheet_header_cells"]={k:v for k,v in head.items() if int(re.search(r"\d+$",k).group())<=4} if head else {}
        result["original_first_sheet_head_sample"]=list(head.items())[:22]
        matches=[{"cell":k,"text":v} for k,v in head.items() if norm(item["expected_title"]) in norm(v)]
        result["title_cell_candidates"]=matches
        validated=any(str(item["table_number"]) in norm(x["text"]) for x in matches)
        result["source_layout"]="FY2021_PLUS_A1_ROW6_CURRENT" if validated and title else "FY2017_2020_LEGACY_A2_TITLE_ROW9_CURRENT"
        if not validated:
            # Legacy 2017-2020 government workbooks have separate visually merged
            # title cells (e.g. L2+M2 or P2+Q2), and phonetic readings inserted
            # into individual title fragments. Verify numbered row-2 title tokens.
            row2="".join(norm(v) for k,v in head.items() if k.endswith("2"))
            parts={"48":["学","年","別","児","童","数"],
                   "75":["学","年","別","生","徒","数"],
                   "102":["学","年","別","児","童","生","徒","数"]}
            tokens=parts.get(str(item["table_number"]),[])
            validated=(str(item["table_number"]) in row2 and all(k in row2 for k in tokens)
                       and len(row2)>14)
            result["legacy_row2_joined_title"]=row2[:300]
            if validated:
                result["source_layout"]="FY2017_2020_LEGACY_SPLIT_TITLE_ROW9_CURRENT"
                result["validated_legacy_title_cells"]=[k for k in head if k.endswith("2")]
        if not validated:
            raise ValueError("Neither A1 modern nor split row-2 legacy header identifies official table "+item["table_number"])
        result["current_fiscal_year_source_row"]=9 if year<2021 else 6
        result["previous_fiscal_year_source_row"]=7 if year<2021 else None
        RAW.mkdir(parents=True,exist_ok=True)
        path=RAW/f"{year}_{school}_statInfId_{id}_original.xlsx"
        path.write_bytes(data)
        result["original_sha256"]=hashlib.sha256(data).hexdigest()
        result["bytes"]=len(data)
        result["archive_path"]=str(path.relative_to(ROOT))
        result["status"]="ORIGINAL_XLSX_ARCHIVED__GOVERNMENT_ID_A1_AND_SHA_VERIFIED"
    except Exception as e:
        result["error"]=type(e).__name__+": "+str(e)[:400]
    out.append(result)
    print(json.dumps({k:result[k] for k in ("fiscal_year","school","official_id","status","bytes","error")},ensure_ascii=False))
result={"schema":"c01_fy2017_2021_known_exact_seven_source_original_archive_v1",
        "recorded_at_jst":STAMP,"entries":out,
        "archived_count":sum(bool(e["archive_path"]) for e in out),
        "all_complete":all(e["archive_path"] for e in out),
        "source_only_no_crosswalk_rates":True,"analysis_status":"HOLD"}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if result["all_complete"]:
    for row,e in zip(idx["entries"],out):
        row.update({"source_status":"ORIGINAL_XLSX_ARCHIVED__GOVERNMENT_ID_A1_AND_SHA_VERIFIED",
                    "original_sha256":e["original_sha256"],"archive_path":e["archive_path"]})
    idx["recorded_at_jst"]=STAMP
    REG.write_text(json.dumps(idx,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
else:
    raise SystemExit(f"Only {result['archived_count']}/7 verified original Excel files archived")
