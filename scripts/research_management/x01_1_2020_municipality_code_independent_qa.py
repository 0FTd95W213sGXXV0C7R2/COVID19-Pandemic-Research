#!/usr/bin/env python3
"""Bounded, reproducible X01-1 audit. No analysis, adoption, or QA promotion."""
import collections
import csv
import hashlib
import io
import json
import re
import sys
import time
import urllib.request
import zipfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "https://www.stat.go.jp/data/mesh/m_itiran.htm"
BASE = "https://www.stat.go.jp/data/mesh/csv/{:02}.csv"
XLSX = ROOT / "data/raw/research/x01_1_2020_census/major_results_2020.xlsx"
CROSSWALK = ROOT / "data/provisional/X01_1_2020_CENSUS_TWO_API_1965_AREA_CODE_HIERARCHY_CROSSWALK_20261215.jsonl"
RAW = ROOT / "data/raw/research/x01_1_2020_mesh/mesh_2020_47pref_originals.zip"
AUDIT = ROOT / "data/audits/CHATGPT_X01_1_2020_MESH_47PREF_INDEPENDENT_CODES_20261215.json"
CODES = ROOT / "data/provisional/X01_1_2020_MESH_INDEPENDENT_CODE_CROSSWALK_20261215.jsonl"
JST = timezone(timedelta(hours=9))
def sha(b): return hashlib.sha256(b).hexdigest()
def now(): return datetime.now(JST).isoformat(timespec="milliseconds")
def download(url, tries=2):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"COVID19-Pandemic-Research/1.0 research reproducibility"}),timeout=45) as r:
                if r.status!=200: raise ValueError("non-200 status "+str(r.status))
                data=r.read(16*1024*1024+1)
                if len(data)>16*1024*1024: raise ValueError("oversized original")
                return data
        except Exception:
            if attempt+1>=tries: raise
            time.sleep(2)
def decode_csv(b):
    for enc in ("utf-8-sig","cp932","shift_jis"):
        try:
            text=b.decode(enc)
            if text.count("\ufffd")==0: return list(csv.reader(io.StringIO(text))),enc
        except (UnicodeDecodeError, UnicodeError): pass
    raise ValueError("encoding not verified")
def extract_codes(rows,pref):
    found={}
    for i,row in enumerate(rows,1):
        candidates=[]
        for cell in row:
            cell=cell.strip()
            if re.fullmatch(r"\d{5}",cell) and cell.startswith(pref):
                candidates.append(cell)
        if not candidates: continue
        for code in set(candidates):
            obj=found.setdefault(code,{"lines":0,"first_line":i,"example":row[:7]})
            obj["lines"]+=1
    return found
def parse_xlsx(path, expected):
    """Streaming parse of original XLSX, only a bounded first-row preview and code occurrence checks."""
    x={"file":str(path.relative_to(ROOT)),"bytes":path.stat().st_size,"sha256":sha(path.read_bytes()),"sheets":[]}
    NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    try:
        with zipfile.ZipFile(path) as z:
            shared=[]
            if "xl/sharedStrings.xml" in z.namelist():
                with z.open("xl/sharedStrings.xml") as stream:
                    for event,el in ET.iterparse(stream,events=("end",)):
                        if el.tag==NS+"si":
                            shared.append("".join(t.text or "" for t in el.iter(NS+"t")))
                            el.clear()
            for sheet in sorted(n for n in z.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml",n)):
                sample=[]
                detected=set()
                row_count=0
                with z.open(sheet) as stream:
                    for event,el in ET.iterparse(stream,events=("end",)):
                        if el.tag!=NS+"row": continue
                        row_count+=1
                        vals=[]
                        for c in el.findall(NS+"c"):
                            v=c.find(NS+"v")
                            inline=c.find(NS+"is")
                            if v is not None and v.text is not None:
                                val=v.text
                                if c.get("t")=="s":
                                    try: val=shared[int(val)]
                                    except (IndexError,ValueError): val=""
                            elif inline is not None: val="".join(t.text or "" for t in inline.iter(NS+"t"))
                            else: continue
                            vals.append(val)
                            code=val.strip()
                            if re.fullmatch(r"\d{4,5}",code):
                                formatted=code.zfill(5)
                                if formatted in expected: detected.add(formatted)
                        if len(sample)<8: sample.append({"row":el.get("r"),"values":vals[:12]})
                        el.clear()
                x["sheets"].append({"xml":sheet,"rows":row_count,"candidate_codes_in_any_cell":len(detected),"sample_first_rows":sample})
    except Exception as e:
        x["parse_error"]=type(e).__name__+": "+str(e)
    return x
def main():
    prior=[json.loads(s) for s in CROSSWALK.read_text().splitlines() if s.strip()]
    expected={r["code"]:r for r in prior}
    sources=[]; seen={}; exceptions=[]; failed=[]
    RAW.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(RAW,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in range(1,48):
            url=BASE.format(p)
            try:
                b=download(url)
                rows,enc=decode_csv(b)
                vals=extract_codes(rows,f"{p:02}")
                if not vals: raise ValueError("no 5-digit prefecture-matching code in source CSV")
                z.writestr(f"{p:02}.csv",b)
                for code,v in vals.items():
                    if code in seen: exceptions.append({"type":"cross_pref_duplicate","code":code,"pref":p,"prior_pref":seen[code]["pref"]})
                    seen[code]={"pref":f"{p:02}","first_line":v["first_line"],"rows":v["lines"],"example":v["example"]}
                sources.append({"pref":f"{p:02}","url":url,"retrieved_at_jst":now(),"bytes":len(b),"sha256":sha(b),"encoding":enc,"csv_rows":len(rows),"distinct_codes":len(vals),"in_2020_census_codes":sum(c in expected for c in vals)})
                print("SOURCE",p,len(b),"codes",len(vals),"match",sum(c in expected for c in vals),flush=True)
            except Exception as e:
                failed.append({"pref":f"{p:02}","url":url,"error":type(e).__name__+": "+str(e)})
                print("SOURCE_FAIL",p,str(e)[:200],flush=True)
    records=[]
    for code in sorted(set(expected)|set(seen)):
        old=expected.get(code); source=seen.get(code)
        records.append({"code":code,"census_name":old["name"] if old else None,"census_level":old["level"] if old else None,"mesh_found":source is not None,"mesh_pref":source["pref"] if source else None,"mesh_first_line":source["first_line"] if source else None,"mesh_code_occurrences":source["rows"] if source else 0,"mesh_example":source["example"] if source else None,"source_code_match":old is not None and source is not None})
    CODES.parent.mkdir(parents=True,exist_ok=True)
    CODES.write_text("\n".join(json.dumps(v,ensure_ascii=False) for v in records)+"\n")
    summary={
        "id":"CHATGPT_X01_1_2020_MESH_47PREF_INDEPENDENT_CODES_20261215",
        "recorded_at_jst":now(),"research_item":"X01-1","qa_standard":"management/QA_STANDARD_20261214.md section 8",
        "source_landing_page":SOURCE,"source_coverage_date":"2020-10-01",
        "mesh_source_method":"Statistics Bureau municipal mesh code per municipality, based on MLIT administrative area boundaries. This is not an independent full JIS X0402 normative listing.",
        "sources":sources,"failed_sources":failed,
        "source_original_archive":str(RAW.relative_to(ROOT)),"source_zip_sha256":sha(RAW.read_bytes()),
        "source_code_crosswalk":str(CODES.relative_to(ROOT)),"crosswalk_sha256":sha(CODES.read_bytes()),
        "census_codes":len(expected),"census_municipal_like_codes":sum(r["level"] in (4,5,6) for r in prior),
        "mesh_distinct_codes":len(seen),"shared_codes":sum(c in expected for c in seen),
        "mesh_only_codes":sorted(set(seen)-set(expected)),
        "census_municipal_like_not_in_mesh":sorted(c for c,r in expected.items() if r["level"] in (4,5,6) and c not in seen),
        "duplicate_or_cross_pref_exceptions":exceptions,
        "xlsx_original_sheet_inspection":parse_xlsx(XLSX,expected),
        "limits":["Mesh source may use a different geographic scope than census including designated city aggregates and wards.","CSV header and names have not yet been independently verified; this task verifies machine-readable code sets only.","XLSX cell frequency scan is not an independent certified JIS match or full original population check.","Do not confuse 2020 municipal census preliminary values with later revised population.","Source QA currently only S-PASS for original X01-1 48-region scope; no new PASS adoption."],
        "qa":{"S":"UNCHANGED_BOUNDED_48_REGION_PASS","C":"PARTIAL_ACQUISITION","I":"NOT_ASSESSED","A":"NOT_AUTHORIZED","new_item_pass":0}
    }
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    print("SUMMARY",json.dumps({"sources":len(sources),"failed":len(failed),"expected":len(expected),"mesh":len(seen),"matched":summary["shared_codes"],"mesh_only":len(summary["mesh_only_codes"]),"municipal_missing":len(summary["census_municipal_like_not_in_mesh"]),"xlsx_sheets":len(summary["xlsx_original_sheet_inspection"]["sheets"]),"xlsx_sha256":summary["xlsx_original_sheet_inspection"]["sha256"]},ensure_ascii=False),flush=True)
    if failed: sys.exit(2)
if __name__=="__main__": main()
