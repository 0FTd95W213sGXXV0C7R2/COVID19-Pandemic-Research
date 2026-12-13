#!/usr/bin/env python3
"""R449: obtain full original municipality table-3 files for FY2017–2019 and test rate exclusions.
Never promote formal QA from file presence or a single rate match.
"""
from __future__ import annotations
import csv
import hashlib
import io
import json
import re
import unicodedata
from collections import Counter
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/raw/research/r449"
AUDIT = ROOT / "data/audits/R449_H05_5_2017_2019_MUNICIPAL_EXCLUSIONS.json"
CURATED = ROOT / "data/curated/public_source_transcriptions/h05_mhlw_mch_health_checkups_fy2017_2024_260_published_cells_20261203.csv"
SOURCES = {2017: "000031806612", 2018: "000031963587", 2019: "000032101035"}
AGE_MAP = {
    "1_2_months": ("1~2", "乳児"),
    "3_5_months": ("3~5", "乳児"),
    "6_8_months": ("6~8", "乳児"),
    "9_12_months": ("9~12", "乳児"),
    "18_months": ("1歳6", "幼児"),
    "3_years": ("3歳", "幼児"),
    "4_6_years": ("4~6", "幼児"),
}
UNKNOWN = {"…", "...", "X", "x", "秘匿"}
NO_COUNT = {"-", "－", "―"}

def norm(s):
    return unicodedata.normalize("NFKC", str(s)).replace(" ", "").replace("　", "").replace("~", "~").replace("～", "~").replace("ヶ", "か").replace("カ月", "か月").replace("ケ月", "か月")

def read_original(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; Academic statistical archive)", "Accept": "text/csv,application/octet-stream,*/*"})
    with urlopen(request, timeout=50) as response:
        body = response.read(2_500_001)
        final_url = response.geturl()
        status = response.status
    if status != 200 or len(body) < 20000 or len(body) > 2_500_000:
        raise ValueError(f"Unexpected official response status or size: {status}/{len(body)}")
    for codec in ("utf-8-sig", "cp932", "shift_jis"):
        try:
            decoded = body.decode(codec)
            if "健康診査" in decoded and "市区町村" in decoded:
                return body, decoded, codec, final_url
        except UnicodeDecodeError:
            continue
    raise ValueError("Not a verified official health-screening CSV")

def curated_rates():
    out = {}
    with CURATED.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("original_measure") == "agency_published_attendance_rate":
                year = int(row["fiscal_year"])
                if year in SOURCES:
                    out[(year, row["target_group"])] = Decimal(row["original_value"])
    return out

def pick_columns(rows):
    # Early-year CSVs have multi-line header: one row for age, next for measure.
    best = None
    for i in range(2, min(16, len(rows))):
        line = [norm(x) for x in rows[i]]
        if line.count("対象人員") < 6 or line.count("受診実人員") < 6:
            continue
        for j in (i-1, i-2):
            if j < 0: continue
            age = [norm(x) for x in rows[j]]
            mapped = {}
            for key, (marker, group) in AGE_MAP.items():
                matches = []
                for k in range(min(len(age), len(line))):
                    a = age[k]
                    if marker in a and (group in a or key == "18_months" or key == "3_years"):
                        if line[k] in {"対象人員", "受診実人員"}:
                            matches.append((k,line[k]))
                den = next((col for col,m in matches if m == "対象人員"),None)
                num = next((col for col,m in matches if m == "受診実人員" and (den is None or col>den)),None)
                if den is not None and num is not None:
                    mapped[key] = (den,num)
            if len(mapped) == 7:
                return i, mapped
            if best is None or len(mapped)>len(best[1]):
                best=(i,mapped)
    if best is None: raise ValueError("Municipal original age/measure headers not found")
    return best

def parse_number(value):
    s=norm(value).replace(",", "")
    if s in UNKNOWN or s == "": return None, "unknown"
    if s in NO_COUNT: return 0, "no_count"
    if s == "・": return None, "not_applicable"
    if re.fullmatch(r"\d+",s): return int(s), "numeric"
    return None, "other:"+s[:15]

def compute(rows,header_row,mapped,year,published):
    municipalities=[]
    for index,row in enumerate(rows[header_row+1:],header_row+1):
        raw=row[0].strip() if row else ""
        # 2017–2019 official files use "01100札幌市" in one column;
        # later official files use "1100,札幌市" in separate columns.
        m=re.match(r"^(\d{5})(?!\d)\s*(.*)$",raw)
        code=m.group(1) if m else (raw.zfill(5) if re.fullmatch(r"\d{4,5}",raw) else None)
        if code is None or code.endswith("000"):
            continue
        municipality_name=(m.group(2).strip() if m and m.group(2).strip() else (row[1] if len(row)>1 else ""))
        municipalities.append((code,row,index,municipality_name))
    if len(municipalities)<1200:
        raise ValueError(f"Municipality observations unexpectedly low: {year}={len(municipalities)}, header_row={header_row}, first_rows={[(r[:3]) for r in rows[header_row+1:header_row+15]]}, last_rows={[(r[:2]) for r in rows[-5:]]}")
    result=[]
    for key in AGE_MAP:
        den_col,num_col=mapped.get(key,(None,None))
        if den_col is None or num_col is None:
            result.append({"age":key,"status":"column_not_identified","official_rate":str(published.get((year,key)))})
            continue
        total_den=total_num=0
        excl=[]
        symbols=Counter()
        for code,row,index,municipality_name in municipalities:
            d,ds=parse_number(row[den_col] if len(row)>den_col else "")
            n,ns=parse_number(row[num_col] if len(row)>num_col else "")
            if d is None or n is None:
                excl.append({"municipality_code":code,"municipality_name":municipality_name,"raw_denominator":row[den_col] if len(row)>den_col else "","raw_numerator":row[num_col] if len(row)>num_col else "","reason_codes":[ds,ns]})
                symbols[ds]+=1;symbols[ns]+=1
            else:
                total_den+=d;total_num+=n
        computed=(Decimal(total_num)*100/Decimal(total_den)) if total_den>0 else None
        printed=published.get((year,key))
        rounded=computed.quantize(Decimal("0.1"),rounding=ROUND_HALF_UP) if computed is not None else None
        result.append({"age":key,"status":"verified_formula" if printed is not None and rounded==printed else "rate_mismatch_or_unavailable","official_rate":str(printed) if printed is not None else None,"computed_unrounded":str(computed) if computed is not None else None,"computed_one_decimal":str(rounded) if rounded is not None else None,"known_numerator":total_num,"known_denominator":total_den,"excluded_rows":excl,"excluded_count":len(excl),"missing_reason_counts":dict(symbols),"num_col":num_col,"den_col":den_col})
    return {"fiscal_year":year,"municipality_rows":len(municipalities),"age_results":result,"official_rates_matched":sum(v["status"]=="verified_formula" for v in result)}

def main():
    if AUDIT.exists(): raise FileExistsError("Do not overwrite previous audit")
    rates=curated_rates()
    output=[]
    for year,inf in SOURCES.items():
        url=f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={inf}&fileKind=1"
        body,decoded,codec,final=read_original(url)
        raw=OUT/f"H05_5_municipal_table3_{year}_original.csv"
        converted=OUT/f"H05_5_municipal_table3_{year}_utf8.csv"
        raw.parent.mkdir(parents=True,exist_ok=True)
        raw.write_bytes(body)
        converted.write_text(decoded,encoding="utf-8")
        if hashlib.sha256(raw.read_bytes()).hexdigest()!=hashlib.sha256(body).hexdigest():
            raise ValueError("Source raw byte hash mismatch")
        rows=list(csv.reader(io.StringIO(decoded)))
        header,selection=pick_columns(rows)
        study=compute(rows,header,selection,year,rates)
        study.update({"official_url":url,"official_info_id":inf,"effective_url":final,"downloaded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"original_sha256":hashlib.sha256(body).hexdigest(),"original_bytes":len(body),"original_encoding":codec,"raw_original_path":raw.relative_to(ROOT).as_posix(),"utf8_transcription_path":converted.relative_to(ROOT).as_posix(),"source_rows":len(rows),"header_row_zero_based":header,"column_mapping":{a:list(b) for a,b in selection.items()}})
        output.append(study)
    receipt={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"item_id":"H05-5","method":"Downloaded original official municipal CSV (FY2017–19), reconstructed age-specific numerator/denominator from original header, excluded all municipality rows with unknown cell","years":output,"all_21_published_rate_checks":sum(y["official_rates_matched"] for y in output),"raw_original_sha256_checked":True,"official_source_all_years_verified":all(y["municipality_rows"]>1200 for y in output),"new_formal_QA_PASS":0,"formal_QA_status":"HOLD","next_gate":"If any rate differs, audit header selection, prefecture/municipality coverage and meanings of unknown markers. Never change approved 109 item QA without complete independent seven-condition review.","analysis":"NOT_RUN"}
    AUDIT.parent.mkdir(parents=True,exist_ok=True)
    AUDIT.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"recorded_at_jst":receipt["recorded_at_jst"],"rates_matched":receipt["all_21_published_rate_checks"],"source_years":[{"year":y["fiscal_year"],"municipalities":y["municipality_rows"],"checks":y["official_rates_matched"],"source_bytes":y["original_bytes"]} for y in output]},ensure_ascii=False))

if __name__=="__main__":
    main()
