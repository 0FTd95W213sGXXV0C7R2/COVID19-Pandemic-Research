#!/usr/bin/env python3
"""2019 G4 conservative CSV audit; never assert a PASS without 47 unique prefectures."""
import argparse
import csv
import hashlib
import json
import pathlib
import re
import sys

PREFECTURES = [
    "北海道","青森","岩手","宮城","秋田","山形","福島","茨城","栃木","群馬",
    "埼玉","千葉","東京","神奈川","新潟","富山","石川","福井","山梨","長野",
    "岐阜","静岡","愛知","三重","滋賀","京都","大阪","兵庫","奈良","和歌山",
    "鳥取","島根","岡山","広島","山口","徳島","香川","愛媛","高知","福岡",
    "佐賀","長崎","熊本","大分","宮崎","鹿児島","沖縄"
]
EXPECTED_NATIONAL = 483562467
SOURCE = "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031978364&fileKind=1"

def normalize_pref(value):
    x = re.sub(r"[\s\u3000]+", "", value)
    x = re.sub(r"^(?:\d{1,2}|[０-９]{1,2})[.．、]?", "", x)
    for p in PREFECTURES:
        suffix = "都" if p == "東京" else "道" if p == "北海道" else "府" if p in ("京都", "大阪") else "県"
        if x in (p, p + suffix):
            return p
    return None

def parse_count(value):
    s = value.strip().replace(",", "").replace("，", "").replace(" ", "").replace("　", "")
    return int(s) if re.fullmatch(r"\d+", s) else None

def audit(path, encoding, region_col, total_col, header_row):
    data = path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    try:
        decoded = data.decode(encoding)
    except UnicodeDecodeError as exc:
        return {"status":"HOLD","reason":"decode_failed","sha256":sha,"error":str(exc)}
    rows = list(csv.reader(decoded.splitlines()))
    output = {"source":SOURCE,"file_name":path.name,"sha256":sha,"bytes":len(data),
              "encoding":encoding,"rows":len(rows),"expected_national":EXPECTED_NATIONAL,
              "region_column":region_col,"total_column":total_col,
              "header_row_1_based":header_row,"status":"HOLD"}
    if not (1 <= header_row <= len(rows)) or min(region_col,total_col)<0:
        return dict(output,reason="bad_arguments")
    output["header"] = rows[header_row-1]
    found = {}
    duplicates = []
    invalid = []
    for row_index,row in enumerate(rows[header_row:],header_row+1):
        if len(row) <= max(region_col,total_col):
            continue
        pref = normalize_pref(row[region_col])
        if pref is None:
            continue
        number = parse_count(row[total_col])
        if number is None:
            invalid.append({"row":row_index,"prefecture":pref,"raw":row[total_col]})
            continue
        if pref in found:
            duplicates.append({"prefecture":pref,"first_row":found[pref]["row"],"duplicate_row":row_index})
            continue
        found[pref] = {"row":row_index,"value":number}
    total = sum(v["value"] for v in found.values())
    output.update(prefecture_count=len(found),
                  missing_prefectures=[p for p in PREFECTURES if p not in found],
                  duplicate_prefecture_rows=duplicates,non_numeric_rows=invalid,
                  prefecture_values={p:found[p] for p in PREFECTURES if p in found},
                  observed_sum=total,difference=total-EXPECTED_NATIONAL)
    if len(found)==47 and not duplicates and not invalid and total==EXPECTED_NATIONAL:
        output["status"]="ARITHMETIC_PASS_REQUIRES_SEMANTIC_REVIEW"
        output["reason"]="exact_prefecture_sum_no_reprint_rows"
    else:
        output["reason"]="requires_47_unique_numeric_rows_and_zero_difference"
    return output

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path",type=pathlib.Path)
    parser.add_argument("--encoding",default="cp932")
    parser.add_argument("--region-column",type=int,required=True,help="0-based prefecture column")
    parser.add_argument("--total-column",type=int,required=True,help="0-based verified overall hospital total column")
    parser.add_argument("--header-row",type=int,required=True,help="1-based source header row")
    parser.add_argument("--output",type=pathlib.Path)
    args=parser.parse_args()
    if not args.csv_path.exists():
        print(json.dumps({"status":"HOLD","reason":"original_csv_missing","source":SOURCE},ensure_ascii=False,indent=2))
        return 3
    result=audit(args.csv_path,args.encoding,args.region_column,args.total_column,args.header_row)
    value=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(value,encoding="utf-8")
    print(value,end="")
    return 0 if result["status"]=="ARITHMETIC_PASS_REQUIRES_SEMANTIC_REVIEW" else 2
if __name__=="__main__":
    sys.exit(main())
