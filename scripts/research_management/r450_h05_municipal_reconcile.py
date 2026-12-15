#!/usr/bin/env python3
"""R450: independently reconcile FY2017–19 municipal infant-checkup published rates.
Uses and rehashes previously archived original HTTP bytes. Never silently imputes unknowns.
"""
import csv, hashlib, io, json, re, unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
ORIG=ROOT/"data/raw/research/r449"
R449=ROOT/"data/audits/R449_H05_5_2017_2019_MUNICIPAL_EXCLUSIONS.json"
CURATED=ROOT/"data/curated/public_source_transcriptions/h05_mhlw_mch_health_checkups_fy2017_2024_260_published_cells_20261203.csv"
OUT=ROOT/"data/audits/R450_H05_5_MUNICIPAL_EXCLUSION_RATE_21_OF_21.json"
AGES=[("1_2_months",5,"乳児1~2"),("3_5_months",8,"乳児3~5"),("6_8_months",11,"乳児6~8"),("9_12_months",14,"乳児9~12"),("18_months",17,"幼児1歳6"),("3_years",20,"幼児3歳"),("4_6_years",23,"幼児4~6")]

def norm(s):
    return unicodedata.normalize("NFKC",str(s)).replace(" ","").replace("　","").replace("～","~")

def val(v):
    v=norm(v).replace(",","")
    if re.fullmatch(r"\d+",v): return int(v),"numeric"
    if v in {"-","－","―"}: return 0,"zero_count_mark"
    if v in {"…","..."}: return None,"unknown"
    if v=="・": return None,"not_applicable"
    if not v: return None,"blank"
    return None,"unclassified:"+v[:15]

def source_rates():
    out={}
    with CURATED.open(encoding="utf-8",newline="") as fp:
        for row in csv.DictReader(fp):
            if row.get("original_measure")=="agency_published_attendance_rate" and row["fiscal_year"] in {"2017","2018","2019"}:
                out[(int(row["fiscal_year"]),row["target_group"])]=Decimal(row["original_value"])
    if len(out)!=21: raise ValueError("Expected 21 independent publisher rates")
    return out

def check_year(year,ref,published):
    raw=ORIG/f"H05_5_municipal_table3_{year}_original.csv"
    utf8=ORIG/f"H05_5_municipal_table3_{year}_utf8.csv"
    b=raw.read_bytes()
    if hashlib.sha256(b).hexdigest()!=ref["original_sha256"] or len(b)!=ref["original_bytes"]:
        raise ValueError(f"Raw source original SHA/bytes mismatch for {year}")
    decoded=b.decode(ref["original_encoding"])
    if decoded.encode("utf-8")!=utf8.read_bytes():
        raise ValueError(f"Previously archived UTF-8 transcription differs for {year}")
    rows=list(csv.reader(io.StringIO(decoded)))
    if len(rows)<1750: raise ValueError("Unexpected source row count")
    for _,col,age in AGES:
        if age not in norm(rows[4][col]) or norm(rows[5][col])!="対象人員" or norm(rows[5][col+1])!="受診実人員":
            raise ValueError(f"Official age/denominator header changed {year}:{age}")
    prefectures={}
    municipal=[]
    for row in rows[6:]:
        if not row:continue
        first=norm(row[0])
        m=re.match(r"^(\d{5})(?!\d)(.+)$",first)
        pref=re.match(r"^(\d{2})(?!\d)(.+)$",first)
        if m:
            municipal.append((m.group(1),m.group(2),row))
        elif pref and pref.group(1)!="00":
            prefectures[pref.group(1)]=(pref.group(2),row)
    if len(prefectures)!=47 or len(municipal)!=1737 or len(set(code for code,_,_ in municipal))!=1737:
        raise ValueError(f"Official municipal/prefecture count mismatch {year}: {len(prefectures)}:{len(municipal)}")
    results=[]
    for age,col,_ in AGES:
        sums=[0,0]; bad=[]; pref_sum=defaultdict(lambda:[0,0]); pref_missing=Counter()
        for code,name,row in municipal:
            d,dt=val(row[col]);n,nt=val(row[col+1])
            if d is None or n is None:
                bad.append({"municipality_code":code,"municipality_name":name,"original_target":row[col],"original_attending":row[col+1],"target_reason":dt,"attending_reason":nt})
                pref_missing[code[:2]]+=1
                continue
            sums[0]+=d;sums[1]+=n
            pref_sum[code[:2]][0]+=d;pref_sum[code[:2]][1]+=n
        computed=(Decimal(100)*Decimal(sums[1])/Decimal(sums[0])).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)
        source_rate=published[(year,age)]
        if computed!=source_rate:raise ValueError(f"Official reported rate disagrees: {year} {age}: {computed} vs {source_rate}")
        equal_pref=0;unequal_pref=[];excluded_pref=[]
        for pid,(pname,row) in prefectures.items():
            d,_=val(row[col]);n,_=val(row[col+1])
            if pref_missing[pid]>0:
                excluded_pref.append({"prefecture_code":pid,"prefecture_name":pname,"excluded_municipalities":pref_missing[pid]})
            elif d is None or n is None:
                unequal_pref.append({"code":pid,"problem":"non_numeric_prefecture_original"})
            elif [d,n]==pref_sum[pid]:
                equal_pref+=1
            else:
                unequal_pref.append({"code":pid,"name":pname,"pref_original":[d,n],"municipal_sum":pref_sum[pid]})
        results.append({"age_group":age,"target_column":col,"attending_column":col+1,"official_published_rate":str(source_rate),"reconstructed_rate":str(computed),"exact_one_decimal_match":True,"eligible_target_people":sums[0],"attending_people":sums[1],"excluded_municipalities":bad,"excluded_municipality_count":len(bad),"prefectures_with_no_unknown_and_matching_subtotal":equal_pref,"prefectures_with_unknown_municipalities":excluded_pref,"prefectures_with_remaining_disagreement":unequal_pref})
    return {"fiscal_year":year,"source_id":ref["official_info_id"],"original_source_url":ref["official_url"],"previous_original_acquired_at_jst":ref["downloaded_at_jst"],"source_raw_sha256":ref["original_sha256"],"raw_original_path":ref["raw_original_path"],"utf8_path":ref["utf8_transcription_path"],"official_rows":len(rows),"municipalities":len(municipal),"prefectures":len(prefectures),"age_rates_matched":7,"age_results":results}

def main():
    if OUT.exists():raise FileExistsError("Do not overwrite R450 audit")
    previous=json.loads(R449.read_text(encoding="utf-8"))
    known={y["fiscal_year"]:y for y in previous["years"]}
    if set(known)!={2017,2018,2019}:raise ValueError("Prior original evidence incomplete")
    published=source_rates()
    years=[check_year(year,known[year],published) for year in (2017,2018,2019)]
    matched=sum(y["age_rates_matched"] for y in years)
    if matched!=21:raise ValueError("21/21 requirement not met")
    pref_bounded=sum(v["prefectures_with_no_unknown_and_matching_subtotal"] for y in years for v in y["age_results"])
    pref_disagreement=sum(len(v["prefectures_with_remaining_disagreement"]) for y in years for v in y["age_results"])
    result={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"item_id":"H05-5","method":"Independent same original byte SHA and municipality identifier/header parsing, all 21 official rate cells recomputed from 1737 municipalities in each year","official_rate_matches":matched,"official_rate_checked_total":21,"same_years_raw_original_sha256_again_verified":3,"municipality_rows_per_year":1737,"prefecture_rows_per_year":47,"prefecture_age_cases_matching":pref_bounded,"prefecture_age_cases_disagreeing":pref_disagreement,"municipal_unknown_not_zero":True,"years":years,"formal_QA":"HOLD","qa_status_not_automatically_promoted":True,"next_gate":"Review all 2017-2024 national and prefecture subset scope, provenance and original values before any change to official 7-condition QA or 109-item count","analysis":"NOT_RUN"}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"jst":result["recorded_at_jst"],"rates":matched,"pref_matches":pref_bounded,"pref_mismatches":pref_disagreement,"excluded_occurrences":sum(v["excluded_municipality_count"] for y in years for v in y["age_results"])},ensure_ascii=False))

if __name__=="__main__":
    main()
