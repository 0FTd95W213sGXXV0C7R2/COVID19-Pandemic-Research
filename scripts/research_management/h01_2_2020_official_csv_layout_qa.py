#!/usr/bin/env python3
"""Independent 2020 COVID infectious-death original CSV source QA.

The 2021-issued CP932 e-Stat raw CSV table 8 is parsed using the Python stdlib.
Read all 47 prefectures by ORIGINAL row label and match 13 original literal
cells per prefecture against the separately archived e-Stat API response.
Source raw marker '-' is never silently converted to numeric zero.
This verification does not authorize rates or any new 109-item S-PASS.
"""
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
CSV=ROOT/"data/raw/research/h01_2_2020_infectious_mortality/estat_jch080000_2020_final.csv"
API=ROOT/"data/raw/research/R502_H01_2_INFECTIOUS_COVID_PREF_MONTH_2020.json"
OUT=ROOT/"data/audits/CHATGPT_H01_2_2020_OFFICIAL_CSV_611_CELL_ORIGINAL_QA_20261215.json"
DIAG=ROOT/"data/audits/CHATGPT_H01_2_2020_OFFICIAL_CSV_LAYOUT_DIAGNOSTIC_20261215.json"
EXPECTED_SHA="3088e828ee8162e5ae399a2f09b3e911e2cb54c55a51f7396e7615bb59f813b1"
CAUSE="In60300009990000"
def norm(s):
    return re.sub(r"[\s\u3000]+","",str(s or ""))
def source_row(n,row):
    return {"row_1based":n,"nonempty_cells":[{"column_1based":j+1,"literal":v} for j,v in enumerate(row) if v.strip()][:14]}
def main():
    stamp=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
    sha=hashlib.sha256(CSV.read_bytes()).hexdigest()
    with CSV.open("r",encoding="cp932",newline="") as f:
        rows=list(csv.reader(f))
    api_obj=json.loads(API.read_text(encoding="utf-8"))
    doc=api_obj["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]
    values=doc["DATA_INF"]["VALUE"]
    area_obj=next(x for x in doc["CLASS_INF"]["CLASS_OBJ"] if x["@id"]=="area")
    area_cls=area_obj["CLASS"]
    names={x["@code"]:x["@name"] for x in area_cls}
    expected={(v["@area"],v["@cat01"]):v for v in values}
    valid_all=(len(values)==611 and len(expected)==611 and
      all(v["@time"]=="2020000000" and v["@cat02"]==CAUSE and
          v["@tab"]=="10100" and v["@unit"]=="人" for v in values))
    headings=[i for i,r in enumerate(rows) if "新型コロナウイルス感染症" in norm(r[0])]
    header_expected=["総数"]+[str(n)+"月" for n in range(1,13)]
    header_actual=[norm(v) for v in rows[4][1:14]] if len(rows)>4 else []
    source_title_pass=(rows[0][0]=="令和２年" and
      "保管統計表" in rows[1][0] and "第８表" in rows[1][0] and
      "感染症分類" in rows[1][0] and "ICD分類名" in rows[3][0] and header_actual==header_expected)
    section=rows[headings[0]+1:] if len(headings)==1 else []
    codes={};duplicate=[];pref=[]
    for index,r in enumerate(section,headings[0]+2):
        match=re.fullmatch(r"\s*(\d{2})\s+(.+?)\s*",r[0])
        if not match:continue
        prefix,region=match.groups()
        n=int(prefix)
        if not 1<=n<=47:continue
        code=f"{n:02d}000"
        if code in codes:duplicate.append(code)
        record={"code":code,"original_row":index,"original_name":region,
                "literal_values":r[1:14],"api_name":names.get(code)}
        codes[code]=record;pref.append(record)
    missing=sorted(set(f"{n:02d}000" for n in range(1,48))-set(codes))
    unexpected=sorted(set(codes)-set(f"{n:02d}000" for n in range(1,48)))
    name_mismatch=[{"code":v["code"],"original_row":v["original_row"],"original":v["original_name"],"api":v["api_name"]}
                   for v in pref if norm(v["original_name"])!=norm(v["api_name"])]
    literal_mismatches=[]
    checked=0
    marker=0
    numeric=0
    extracted_coordinates=[]
    for record in sorted(pref,key=lambda x:x["code"]):
        for pos,raw in enumerate(record["literal_values"]):
            monthcode="00100" if pos==0 else f"{100+pos*10:05d}"
            api=expected.get((record["code"],monthcode))
            coordinate={"region_code":record["code"],"year":2020,"month_code":monthcode,
                "original_row_1based":record["original_row"],"original_col_1based":pos+2,
                "original_literal":raw,"api_literal":api["$"] if api else None}
            extracted_coordinates.append(coordinate)
            checked+=1
            if raw=="-":marker+=1
            elif re.fullmatch(r"\d+",raw or ""):numeric+=1
            if api is None or raw!=api["$"]:
                literal_mismatches.append(coordinate)
    national=section[0] if section else []
    national_literal=national[1] if len(national)>1 and norm(national[0])=="全国" else None
    sum_47_numeric_annual=sum(int(v["literal_values"][0]) for v in pref if v["literal_values"][0].isdigit())
    report={
      "id":"CHATGPT_H01_2_2020_OFFICIAL_CSV_611_CELL_ORIGINAL_QA_20261215",
      "recorded_at_jst":stamp,
      "official_url":"https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032119489&fileKind=1",
      "original_path":str(CSV.relative_to(ROOT)),
      "original_released_jst_date":"2021-09-10",
      "official_csv_last_modified_date":"2022-02-25",
      "original_bytes":CSV.stat().st_size,
      "original_sha256_expected":EXPECTED_SHA,
      "original_sha256_computed":sha,
      "original_sha256_match":sha==EXPECTED_SHA,
      "csv_encoding":"cp932",
      "csv_rows":len(rows),
      "csv_column_width_distribution":dict(Counter(map(len,rows))),
      "headers":header_actual,
      "table_header_pass":source_title_pass,
      "target_heading_rows_1based":[i+1 for i in headings],
      "covid_section_rows":len(section),
      "original_prefecture_count":len(codes),
      "original_prefecture_duplicate_codes":duplicate,
      "original_missing_prefecture_codes":missing,
      "original_unexpected_prefecture_codes":unexpected,
      "prefecture_name_mismatches":name_mismatch,
      "api_source_path":str(API.relative_to(ROOT)),
      "api_table_id":"0003412007",
      "api_original_2020_selection_exact":valid_all,
      "api_expected_coordinates":len(values),
      "original_cells_compared":checked,
      "original_cells_matched":checked-len(literal_mismatches),
      "original_literal_mismatches":literal_mismatches[:80],
      "original_dash_literals":marker,
      "original_numeric_literals":numeric,
      "original_national_2020_COVID_literal":national_literal,
      "original_47pref_annual_numeric_sum":sum_47_numeric_annual,
      "source_notes":"The statutory infection cause category is not necessarily identical to ICD classification per source rows 3-4.",
      "evidence_samples":{"source_heading":source_row(headings[0]+1,rows[headings[0]]) if len(headings)==1 else None,
        "source_national":source_row(headings[0]+2,national) if national and len(headings)==1 else None,
        "source_first_pref":source_row(pref[0]["original_row"],rows[pref[0]["original_row"]-1]) if pref else None,
        "source_last_pref":source_row(pref[46]["original_row"],rows[pref[46]["original_row"]-1]) if len(pref)>46 else None},
      "all_prefecture_cells_full_coordinate_evidence":extracted_coordinates,
      "verification_scope":"2020 infection-law COVID cause In603, 47 prefecture annual plus 12 months, 611 literal cells in original 2020 published CSV.",
      "quality_state":"HOLD",
      "formal_109_source_pass_before":92,
      "formal_109_source_pass_after":92,
      "integration_rate":"HOLD_FOR_NAMED_USE",
      "analysis":"NOT_AUTHORIZED",
      "limitations":[
        "2020 cause classification is infection-law based; ICD cause equivalence is not established.",
        "47-prefecture CSV cells do not cover unknown/foreign/national beyond the separately checked published national and e-Stat API rows.",
        "Original CSV must not be interpreted as a Japanese-population denominator for an unapproved rate.",
        "Source PDF/CSV release 2021-09-10, amended 2022-02-25; API table metadata updated 2026-11-30; any data-vintage equivalence is bounded to the 611 cells actually compared."
      ]}
    eligible=(sha==EXPECTED_SHA and len(rows)==8213 and set(map(len,rows))=={14} and
              len(headings)==1 and source_title_pass and valid_all and len(codes)==47 and
              not duplicate and not missing and not unexpected and not name_mismatch and
              checked==611 and not literal_mismatches and marker==317 and numeric==294 and
              national_literal=="3466" and sum_47_numeric_annual==3465)
    if eligible:report["quality_state"]="PASS_BOUNDED_2020_47PREF_611_ORIGINAL_CSV_LITERAL_CELLS"
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    diagnostic={"id":"CHATGPT_H01_2_2020_OFFICIAL_CSV_LAYOUT_DIAGNOSTIC_20261215",
      "recorded_at_jst":stamp,"source_path":str(CSV.relative_to(ROOT)),
      "original_sha256_calculated":sha,"sha256_pass":sha==EXPECTED_SHA,
      "row_count":len(rows),"row_width_distribution":report["csv_column_width_distribution"],
      "cause_heading_rows_1based":report["target_heading_rows_1based"],
      "cause_section_first_rows":[source_row(i+1,rows[i]) for i in range(headings[0],min(headings[0]+6,len(rows))) ] if headings else [],
      "full_original_literal_qa_file":str(OUT.relative_to(ROOT)),
      "full_original_qa_state":report["quality_state"]}
    DIAG.write_text(json.dumps(diagnostic,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"quality_state":report["quality_state"],"matched":report["original_cells_matched"],
      "expected":611,"dash":marker,"numeric":numeric,"name_mismatches":name_mismatch,
      "mismatches":literal_mismatches[:5],"year_total":national_literal,
      "source_sha_pass":report["original_sha256_match"]},ensure_ascii=False))
    if sha!=EXPECTED_SHA:sys.exit(2)
if __name__=="__main__":main()
