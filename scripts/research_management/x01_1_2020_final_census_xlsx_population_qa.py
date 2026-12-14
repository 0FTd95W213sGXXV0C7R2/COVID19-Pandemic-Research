#!/usr/bin/env python3
"""Inspect committed 2020 census XLSX against saved JPSRE API records.
Fail closed: diagnostic does not promote formal QA or normalize '-' to zero.
"""
import hashlib, json, re, sys, zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
XLSX=ROOT/"data/raw/research/x01_1_2020_census/major_results_2020.xlsx"
CODES=ROOT/"data/provisional/X01_1_2020_CENSUS_TWO_API_1965_AREA_CODE_HIERARCHY_CROSSWALK_20261215.jsonl"
POPS=ROOT/"data/provisional/X01_1_2020_CENSUS_1964_MUNICIPAL_POPULATION_API_CANDIDATE_20261215.jsonl"
OUT=ROOT/"data/audits/CHATGPT_X01_1_2020_FINAL_CENSUS_XLSX_POPULATION_INDEPENDENT_QA_20261215.json"
EXPECTED_SHA="8971701164fe44332767f648a591a9f6398d92f019857a9341298322b2a843b4"
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
def records(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
def column(ref):
    match=re.match(r"^([A-Z]+)\d+$",ref or "")
    if not match:return None
    n=0
    for c in match.group(1):n=n*26+ord(c)-64
    return n
def label(n):
    out=""
    while n:n,r=divmod(n-1,26);out=chr(r+65)+out
    return out
def integer(x):
    s=str(x or "").replace(",","").strip()
    if re.fullmatch(r"\d+",s):return int(s)
    if re.fullmatch(r"\d+\.0+",s):return int(float(s))
    return None
def excel_rows(path):
    result={}
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        ss=[]
        if "xl/sharedStrings.xml" in names:
            with z.open("xl/sharedStrings.xml") as handle:
                for _,e in ET.iterparse(handle,events=("end",)):
                    if e.tag==NS+"si":
                        ss.append("".join(t.text or "" for t in e.iter(NS+"t")))
                        e.clear()
        for name in sorted(x for x in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml",x)):
            rows={}
            with z.open(name) as handle:
                for _,e in ET.iterparse(handle,events=("end",)):
                    if e.tag!=NS+"row":continue
                    rid=int(e.attrib.get("r","0")); cells={}
                    for cell in e.findall(NS+"c"):
                        col=column(cell.attrib.get("r"))
                        if col is None or col>30:continue
                        v=cell.find(NS+"v"); inline=cell.find(NS+"is")
                        if v is not None and v.text is not None:
                            raw=v.text
                            if cell.attrib.get("t")=="s":raw=ss[int(raw)]
                        elif inline is not None:
                            raw="".join(t.text or "" for t in inline.iter(NS+"t"))
                        else:continue
                        cells[col]=raw
                    rows[rid]=cells
                    e.clear()
            result[name]=rows
    return result
def assess(name,rows,areas,bycode):
    start=max(rows)-len(areas)+1
    samples=[]
    for r in [1,5,6,7,8,9,10,11,12,13,100,500,max(rows)]:
        if r in rows:samples.append({"row":r,"cells":{label(c):str(v)[:100] for c,v in rows[r].items() if c<=16}})
    score=[]
    for c in range(1,31):
        nm=pop=marker=0;mismatches=[]
        for i,a in enumerate(areas):
            rownum=start+i;raw=rows.get(rownum,{}).get(c);ref=bycode.get(a["code"])
            if str(raw or "").strip().replace("\u3000"," ")==a["name"]:nm+=1
            if ref is None:continue
            if ref["population"] is None:
                if raw==ref["raw_value"]:pop+=1;marker+=1
            elif integer(raw)==ref["population"]:pop+=1
            elif raw not in (None,"") and len(mismatches)<5:
                mismatches.append({"code":a["code"],"row":rownum,"col":label(c),"xlsx":raw,"api":ref["raw_value"]})
        score.append({"column":label(c),"name_matches":nm,"population_matches":pop,"marker_matches":marker,"mismatch_examples":mismatches})
    return {"sheet":name,"row_count":len(rows),"candidate_data_start_row":start,"headers_and_sample_rows":samples,
            "name_column_candidates":sorted(score,key=lambda x:x["name_matches"],reverse=True)[:3],
            "population_column_candidates":sorted(score,key=lambda x:x["population_matches"],reverse=True)[:3]}
def main():
    actual=hashlib.sha256(XLSX.read_bytes()).hexdigest()
    areas=records(CODES);api=records(POPS);bycode={x["code"]:x for x in api}
    report={"id":"CHATGPT_X01_1_2020_FINAL_CENSUS_XLSX_POPULATION_INDEPENDENT_QA_20261215",
      "recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds"),
      "original":str(XLSX.relative_to(ROOT)),"original_bytes":XLSX.stat().st_size,
      "expected_sha256":EXPECTED_SHA,"measured_sha256":actual,"original_sha_pass":actual==EXPECTED_SHA,
      "api_source":str(POPS.relative_to(ROOT)),"api_table":"0003448299",
      "api_job_id":"0b0f2503329239dbc09d4f3123fa860a64ba14ce81cad373fb9ade0ac0a211db",
      "crosswalk":str(CODES.relative_to(ROOT)),"original_code_count":len(areas),"api_area_count":len(api),
      "literal_markers":[{"code":x["code"],"literal":x["raw_value"]} for x in api if x["population"] is None],
      "method":"Separate ZIP/OOXML original parse, evaluated against JPSRE API rows under explicit row-order hypothesis, with full column scores.",
      "qa":"HOLD","formal_source_pass_total":92,"C":"PARTIAL_ACQUISITION","I":"NOT_ASSESSED","A":"NOT_AUTHORIZED",
      "limits":["No JIS X 0402 normative original verification","Row order inferred, not independently guaranteed",
        "Data-selected columns are candidates requiring header interpretation","Original '-' stays literal",
        "No COVID integration or analysis; no formal PASS promotion"],"sheets":[]}
    if actual==EXPECTED_SHA and len(areas)==1965 and len(bycode)==1964:
        for name,rows in excel_rows(XLSX).items():report["sheets"].append(assess(name,rows,areas,bycode))
        best_name=max(((x["name_column_candidates"][0]["name_matches"],x["sheet"],x["name_column_candidates"][0]["column"]) for x in report["sheets"]),default=(0,None,None))
        best_pop=max(((x["population_column_candidates"][0]["population_matches"],x["sheet"],x["population_column_candidates"][0]["column"]) for x in report["sheets"]),default=(0,None,None))
        report["best_name"]={"matched":best_name[0],"sheet":best_name[1],"column":best_name[2]}
        report["best_population"]={"matched":best_pop[0],"sheet":best_pop[1],"column":best_pop[2],"total":1964}
        if best_name[0]>=1900 and best_pop[0]==1964 and best_name[1]==best_pop[1]:
            report["qa"]="BOUNDED_CANDIDATE_XLSX_API_AGREEMENT_NOT_FORMAL_PASS"
        else:report["qa"]="HOLD_ORIGINAL_CELL_ALIGNMENT_UNRESOLVED"
    else:report["qa"]="HOLD_ORIGINAL_SHA_OR_EXPECTED_COUNTS"
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"qa":report["qa"],"sha_pass":report["original_sha_pass"],"names":report.get("best_name"),"population":report.get("best_population"),"new_downloads":0},ensure_ascii=False))
    if not report["original_sha_pass"]:sys.exit(2)
if __name__=="__main__":main()
