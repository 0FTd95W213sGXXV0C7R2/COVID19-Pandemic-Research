#!/usr/bin/env python3
"""Discover and byte-archive FY2022 e-Stat unpublished compulsory school grades 7/9.
Official exact listing-row IDs are required; do not guess identifier sequences.
Archive source OOXML unmodified and preserve inspectable structure and rows.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/school_basic_2022_stage_tables"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
URL="https://www.e-stat.go.jp/stat-search/files?cycle=0&layout=datalist&month=0&tclass1=000001172319&tclass2=000001203560&tclass3=000001203585&tclass4=000001203586&tclass5=000001203591&toukei=00400001&tstat=000001011528&year=20220"
TGT={"national":("7","学年別児童生徒数国立"),"private":("9","学年別児童生徒数私立")}
PRIMARY_CANDIDATES={"national":"000040042302","private":"000040042304"}  # lookup hypotheses, never auto-certified
ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
session=requests.Session();session.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*"})
out={"schema":"c01_2022_school_basic_unpublished_compulsory_owner_7_9_source_archive_v1",
"recorded_at_jst":STAMP,"official_listing_url":URL,"entries":[],"all_verified":False}
try:
    response=session.get(URL,timeout=25);out["listing_http"]=response.status_code;response.raise_for_status()
    out["listing_sha256"]=hashlib.sha256(response.content).hexdigest()
    soup=BeautifulSoup(response.text,"html.parser")
    found={}
    for a in soup.select("a[data-value]"):
        ident=a.get("data-value","")
        if not re.fullmatch(r"\d{10,14}",ident):continue
        title="".join(a.get_text(" ",strip=True).split())
        for owner,(n,caption) in TGT.items():
            if re.match(rf"^{re.escape(n)}(?!\d)",title) and caption in title:
                found.setdefault(owner,[]).append({"id":ident,"official_text":title,"href":urljoin(URL,a.get("href",""))})
    out["listing_matching_rows"]=found
    out["listing_anchor_sample"]=[{"text":"".join(a.get_text(" ",strip=True).split())[:100],"data_value":a.get("data-value"),"href":a.get("href")} for a in soup.find_all("a") if "学年別児童生徒数" in "".join(a.get_text(" ",strip=True).split())][:20]
    for owner,(num,title) in TGT.items():
        hits=found.get(owner,[])
        row={"ownership":owner,"expected_table":num,"expected_title":title,
             "official_file_id":None,"source_title":None,"original_xlsx_sha256":None,"original_bytes":None,
             "original_path":None,"sheets":[],"error":None}
        try:
            unique={x["id"] for x in hits}
            if len(unique)!=1:
                guess=PRIMARY_CANDIDATES[owner]
                detail=f"https://www.e-stat.go.jp/stat-search/files?stat_infid={guess}"
                detail_response=session.get(detail,timeout=25)
                row["official_id_candidate_details_http"]=detail_response.status_code
                detail_response.raise_for_status()
                details=BeautifulSoup(detail_response.text,"html.parser").get_text(" ",strip=True)
                flat="".join(details.split())
                # Require official table name, School Basic Survey, 2022, table number
                # and institution stage all together; mere numeric adjacency insufficient.
                row["official_detail_title_confirmed"]=(title in flat and "2022年" in flat and
                    "義務教育学校" in flat and re.search(r"表番号[^0-9]{0,4}"+num+r"(?![0-9])",flat) is not None)
                if not row["official_detail_title_confirmed"]:
                    raise ValueError(f"ID candidate {guess} does not independently identify official 2022 compulsory school {num} {title}")
                ident=guess
                row["identity_evidence_route"]="official_e_stat_exact_dataset_metadata_title_not_listing_sequence"
            else:
                ident=next(iter(unique))
                row["identity_evidence_route"]="exact_official_listing_row"
            row["official_file_id"]=ident
            fileurl=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={ident}&fileKind=0"
            resp=session.get(fileurl,timeout=40);row["download_http"]=resp.status_code;resp.raise_for_status()
            b=resp.content
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                if z.testzip():raise ValueError("Original XLSX ZIP corrupted")
                if not {"[Content_Types].xml","xl/workbook.xml"}.issubset(z.namelist()):
                    raise ValueError("Returned file not XLSX")
                book=ET.fromstring(z.read("xl/workbook.xml"))
                names=[x.get("name") for x in book.findall(ns+"sheets/"+ns+"sheet")]
                if not names:raise ValueError("No original worksheets")
                shared=[]
                if "xl/sharedStrings.xml" in z.namelist():
                    ss=ET.fromstring(z.read("xl/sharedStrings.xml"))
                    for i in ss.findall(ns+"si"):shared.append("".join(t.text or "" for t in i.iter(ns+"t")))
                for i,name in enumerate(names,1):
                    file=f"xl/worksheets/sheet{i}.xml"
                    if file not in z.namelist():continue
                    xml=ET.fromstring(z.read(file))
                    top=[];final=[]
                    dim=xml.find(ns+"dimension")
                    last_row=int(re.search(r"\d+$",dim.get("ref","A1")).group()) if dim is not None and re.search(r"\d+$",dim.get("ref","A1")) else 1
                    for c in xml.iter(ns+"c"):
                        coord=c.get("r","");match=re.search(r"\d+",coord)
                        if not match:continue
                        r=int(match.group())
                        val=c.find(ns+"v");v=val.text if val is not None else None
                        if c.get("t")=="inlineStr":
                            inline=c.find(ns+"is");v="".join(t.text or "" for t in inline.iter(ns+"t")) if inline is not None else v
                        if v is None:continue
                        if c.get("t")=="s" and v.isdigit() and int(v)<len(shared):v=shared[int(v)]
                        item={"cell":coord,"value":str(v)[:120]}
                        if r<=13:top.append(item)
                        if r>=max(1,last_row-9):final.append(item)
                    row["sheets"].append({"name":name,"top_13_rows":top[:170],"bottom_rows":final[:160]})
            row["source_title"]=row["sheets"][0]["top_13_rows"][0]["value"] if row["sheets"][0]["top_13_rows"] else ""
            # Strong listing verification is independent of workbook title. Preserve both for later semantic checks.
            RAW.mkdir(parents=True,exist_ok=True)
            path=RAW/f"2022_school_basic_unpublished_compulsory_table_{num}_{owner}_statInfId_{ident}.xlsx"
            path.write_bytes(b)
            row["original_path"]=str(path.relative_to(ROOT))
            row["original_xlsx_sha256"]=hashlib.sha256(b).hexdigest()
            row["original_bytes"]=len(b)
            row["identity_verified_from_listing"]=True
        except Exception as e:
            row["error"]=type(e).__name__+": "+str(e)[:300]
        out["entries"].append(row)
        print(json.dumps({k:row[k] for k in ("ownership","official_file_id","download_http","original_bytes","source_title","error") if k in row},ensure_ascii=False))
except Exception as e:
    out["listing_error"]=type(e).__name__+": "+str(e)[:300]
out["all_verified"]=len(out["entries"])==2 and all(r["original_path"] and not r["error"] for r in out["entries"])
p=META/"c01_fy2022_compulsory_education_unpublished_owner_7_9_original_sha_20261201.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if not out["all_verified"]:raise SystemExit("e-Stat exact original national/private grade table archive incomplete")
