#!/usr/bin/env python3
"""X01-1: audit 2020 census originals already in GitHub. No fresh download.
Fixed official XLSX coordinates: sheet1 B(code_name), E(total population).
No automatic promotion of 109-item QA or interpretation of a literal dash.
"""
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
XLSX=ROOT/"data/raw/research/x01_1_2020_census/major_results_2020.xlsx"
CODES=ROOT/"data/provisional/X01_1_2020_CENSUS_TWO_API_1965_AREA_CODE_HIERARCHY_CROSSWALK_20261215.jsonl"
API=ROOT/"data/provisional/X01_1_2020_CENSUS_1964_MUNICIPAL_POPULATION_API_CANDIDATE_20261215.jsonl"
OUT=ROOT/"data/audits/CHATGPT_X01_1_2020_FINAL_CENSUS_XLSX_POPULATION_INDEPENDENT_QA_20261215.json"
EXPECTED_SHA="8971701164fe44332767f648a591a9f6398d92f019857a9341298322b2a843b4"
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
def load(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
def hash_file(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b=f.read(1<<20)
            if not b:break
            h.update(b)
    return h.hexdigest()
def literal(cell, strings):
    v=cell.find(NS+"v")
    if v is not None and v.text is not None:
        s=v.text
        if cell.get("t")=="s":s=strings[int(s)]
        return str(s)
    i=cell.find(NS+"is")
    if i is not None:
        return "".join(x.text or "" for x in i.iter(NS+"t"))
    return None
def original_rows(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:raise ValueError("corrupt ZIP member")
        ss=[]
        if "xl/sharedStrings.xml" in z.namelist():
            with z.open("xl/sharedStrings.xml") as stream:
                for _,e in ET.iterparse(stream,events=("end",)):
                    if e.tag==NS+"si":
                        ss.append("".join(t.text or "" for t in e.iter(NS+"t")))
                        e.clear()
        rows={}
        with z.open("xl/worksheets/sheet1.xml") as stream:
            for _,e in ET.iterparse(stream,events=("end",)):
                if e.tag!=NS+"row":continue
                rid=int(e.get("r") or "0"); data={}
                for c in e.findall(NS+"c"):
                    ref=c.get("r") or ""
                    m=re.match(r"^([A-Z]+)\d+$",ref)
                    if m and m.group(1) in ("B","E"):
                        data[m.group(1)]=literal(c,ss)
                rows[rid]=data
                e.clear()
    return rows
def main():
    stamp=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
    sha=hash_file(XLSX)
    census=load(CODES); api=load(API); code_map={x["code"]:x for x in census}
    expected={x["code"]:x for x in api}
    report={
        "id":"CHATGPT_X01_1_2020_FINAL_CENSUS_XLSX_POPULATION_INDEPENDENT_QA_20261215",
        "recorded_at_jst":stamp,
        "item":"X01-1",
        "method":"Official archived XLSX fixed column B code_name and E total population, read independently via ZIP/OOXML stream; join by parsed five-digit code to separately archived JPSRE e-Stat API 0003448299, never by row order.",
        "official_xlsx_path":str(XLSX.relative_to(ROOT)),
        "official_xlsx_bytes":XLSX.stat().st_size,
        "official_xlsx_sha256_expected":EXPECTED_SHA,
        "official_xlsx_sha256_actual":sha,
        "original_sha256_pass":sha==EXPECTED_SHA,
        "api_source":str(API.relative_to(ROOT)),
        "api_table":"0003448299",
        "api_job_id":"0b0f2503329239dbc09d4f3123fa860a64ba14ce81cad373fb9ade0ac0a211db",
        "area_crosswalk":str(CODES.relative_to(ROOT)),
        "source_original_url":"https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032143614&fileKind=0",
        "source_api_url":"https://www.e-stat.go.jp/dbview?sid=0003448299",
        "qa_status":"HOLD",
        "qa_109_item_source_pass_count_before":92,
        "qa_109_item_source_pass_count_after":92,
        "coverage":"PARTIAL_ACQUISITION",
        "integration":"NOT_ASSESSED",
        "analysis":"NOT_AUTHORIZED",
        "limitations":[
            "Exact original XLSX bytes are independently SHA checked but API HTTP original bytes are not transferred in this audit.",
            "The 2020 JIS X 0402 normative original is still unverified.",
            "Original dash (07546 Futaba) is preserved as a literal, without interpreting its missing-value semantics.",
            "Separate municipality, designated-city ward and special-ward geographical categories are retained; hierarchy aggregates overlap.",
            "No external COVID infection/policy dataset join, no model analysis, and no new 109-item PASS promotion."
        ]
    }
    if sha!=EXPECTED_SHA or len(census)!=1965 or len(expected)!=1964:
        report["qa_status"]="HOLD_SOURCE_HASH_OR_COUNTS"
    else:
        rows=original_rows(XLSX)
        headers={"B9":rows.get(9,{}).get("B"),"E5":rows.get(5,{}).get("E"),"E7":rows.get(7,{}).get("E"),"E9":rows.get(9,{}).get("E")}
        header_ok=(headers["B9"] is not None and "市区町村名" in headers["B9"]
                   and headers["E5"] is not None and "総人口" in headers["E5"]
                   and headers["E7"] is not None and "総数" in headers["E7"])
        observed={}
        invalid_b=[]
        for rownum in range(10,1975):
            b=rows.get(rownum,{}).get("B")
            e=rows.get(rownum,{}).get("E")
            mt=re.fullmatch(r"(\d{5})_(.+)",b or "")
            if not mt:
                invalid_b.append({"row":rownum,"B":b,"E":e})
                continue
            code,name=mt.groups()
            if code in observed:
                invalid_b.append({"row":rownum,"code":code,"reason":"duplicate"})
                continue
            observed[code]={"row":rownum,"name":name,"E_literal":e,"coordinate":"E"+str(rownum)}
        missing_census=sorted(set(code_map)-set(observed))
        extra_census=sorted(set(observed)-set(code_map))
        census_name_mismatch=[
            {"code":c,"expected":code_map[c]["name"],"actual":v["name"],"row":v["row"]}
            for c,v in observed.items() if c in code_map and code_map[c]["name"]!=v["name"]
        ]
        literal_mismatches=[]
        exact_numeric=exact_marker=0
        for c,source in expected.items():
            v=observed.get(c)
            if v is None:
                literal_mismatches.append({"code":c,"reason":"missing_xlsx_row"})
            elif v["E_literal"]==source["raw_value"]:
                if source["population"] is None:exact_marker+=1
                else:exact_numeric+=1
            else:
                literal_mismatches.append({
                    "code":c,"xlsx":v["E_literal"],"api":source["raw_value"],
                    "original_coordinate":v["coordinate"]
                })
        prefecture_sum=sum(x["population"] for x in api if x["level"]==2 and x["population"] is not None)
        national=observed.get("00000")
        report["extraction"]={
            "total_sheet_rows":len(rows),
            "headers":headers,
            "header_semantics_pass":bool(header_ok),
            "first_region":{"code":"00000",**observed.get("00000",{})},
            "last_region":{"code":"47382",**observed.get("47382",{})},
            "parsed_region_rows":len(observed),
            "invalid_region_rows":invalid_b[:20],
            "missing_census_codes":missing_census,
            "unexpected_census_codes":extra_census,
            "census_code_name_equal":len(observed)-len(census_name_mismatch),
            "census_name_mismatches":census_name_mismatch[:30],
            "population_reference_codes":len(expected),
            "population_exact_numeric":exact_numeric,
            "population_exact_literal_marker":exact_marker,
            "population_exact_total":exact_numeric+exact_marker,
            "population_mismatches":literal_mismatches[:30],
            "national_2020_original_literal":national["E_literal"] if national else None,
            "sum_47_prefecture_api_populations":prefecture_sum,
            "national_sum_equal":bool(national and national["E_literal"]==str(prefecture_sum)),
            "futaba_literal":observed.get("07546"),
        }
        name_exceptions_ok=not census_name_mismatch or (
            len(census_name_mismatch)==1 and census_name_mismatch[0]["code"]=="39405"
            and set((census_name_mismatch[0]["expected"],census_name_mismatch[0]["actual"]))=={"檮原町","梼原町"}
        )
        if (header_ok and len(observed)==1965 and not invalid_b and not missing_census and not extra_census
            and name_exceptions_ok and exact_numeric+exact_marker==1964 and exact_marker==1
            and not literal_mismatches and report["extraction"]["national_sum_equal"]):
            report["qa_status"]="PASS_BOUNDED_1964_OFFICIAL_XLSX_POPULATION_LITERAL_CROSSSOURCE"
        else:
            report["qa_status"]="HOLD_OFFICIAL_XLSX_OR_KEY_OR_LITERAL_MISMATCH"
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"qa_status":report["qa_status"],"sha_pass":report["original_sha256_pass"],
                      "extraction":report.get("extraction"),"new_downloads":0},ensure_ascii=False))
    if not report["original_sha256_pass"]:sys.exit(2)
if __name__=="__main__":
    main()
