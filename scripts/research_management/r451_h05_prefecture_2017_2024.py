#!/usr/bin/env python3
"""R451: compute and audit all official-definition 2017–2024 prefecture checkup rates.
Values are derived from original official municipal counts, NOT publisher-printed prefecture percentages.
"""
import csv,hashlib,io,json,re,unicodedata
from collections import Counter,defaultdict
from datetime import datetime
from decimal import Decimal,ROUND_HALF_UP
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
AUDIT=ROOT/"data/audits/R451_H05_5_8YEAR_47PREF_RATE_COVERAGE.json"
CSVOUT=ROOT/"data/processed/H05_5_PREFECTURE_RATES_FROM_OFFICIAL_MUNICIPAL_2017_2024_R451.csv"
R449=json.loads((ROOT/"data/audits/R449_H05_5_2017_2019_MUNICIPAL_EXCLUSIONS.json").read_text(encoding="utf-8"))
OLD=json.loads((ROOT/"data/audits/CODEX_ISSUE20_H05_5_DENOMINATOR_AND_REMAINING_YEARS.json").read_text(encoding="utf-8"))
CURATED=ROOT/"data/curated/public_source_transcriptions/h05_mhlw_mch_health_checkups_fy2017_2024_260_published_cells_20261203.csv"
AGE={"1_2_months":"乳児1~2","3_5_months":"乳児3~5","6_8_months":"乳児6~8","9_12_months":"乳児9~12","18_months":"幼児1歳6","3_years":"幼児3歳","4_6_years":"幼児4~6"}

def norm(s):
    return unicodedata.normalize("NFKC",str(s)).replace(" ","").replace("　","").replace("～","~")

def number(s):
    v=norm(s)
    if re.fullmatch(r"\d+",v):return int(v),"numeric"
    if v in {"-","－","―"}:return 0,"no_count"
    if v in {"…","..."}:return None,"unknown"
    if v in {"・"}:return None,"not_applicable"
    return None,"unclassified:"+v[:20]

def printed_rates():
    rate={}
    with CURATED.open(encoding="utf-8",newline="") as fp:
        for r in csv.DictReader(fp):
            if r["original_measure"]=="agency_published_attendance_rate" and 2017<=int(r["fiscal_year"])<=2024:
                rate[(int(r["fiscal_year"]),r["target_group"])]=Decimal(r["original_value"])
    if len(rate)!=56:raise ValueError("Official 56 published rates unavailable")
    return rate

def locate_columns(rows):
    for k in range(3,12):
        h=[norm(v) for v in rows[k]]
        if h.count("対象人員")<7 or h.count("受診実人員")<7:continue
        for age_row in (k-1,k-2):
            if age_row<0:continue
            a=[norm(v) for v in rows[age_row]]
            mappings={}
            for age,marker in AGE.items():
                hits=[i for i in range(2,min(32,len(a)-1,len(h)-1)) if marker in a[i] and h[i]=="対象人員" and h[i+1]=="受診実人員"]
                if hits:mappings[age]=(hits[0],hits[0]+1)
            if len(mappings)==7:return mappings
    raise ValueError("Can't identify all age-specific official numerator/denominator columns")

def original_file(year):
    if year<=2019:
        meta=next(y for y in R449["years"] if y["fiscal_year"]==year)
        path=ROOT/meta["raw_original_path"]
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=meta["original_sha256"]:
            raise ValueError(f"Old municipality source hash mismatch {year}")
        return path,raw,meta["original_sha256"],meta["original_encoding"]
    meta=OLD["municipal_csv"][str(year)]
    path=ROOT/meta["path"]
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=meta["sha256"]:
        raise ValueError(f"2020–24 municipality source hash mismatch {year}")
    return path,raw,meta["sha256"],"utf-8-sig"

def get_regions(rows):
    municipality=[]
    prefectures={}
    for row in rows:
        if len(row)<15:continue
        raw=row[0].strip()
        normalized=norm(raw)
        m=re.match(r"^(\d{5})(?!\d)(.+)$",normalized)
        code=None
        if m:
            code=m.group(1);name=m.group(2)
        elif re.fullmatch(r"\d{1,5}",normalized):
            code=normalized.zfill(5);name=row[1] if len(row)>1 else ""
        if code and not code.endswith("000"):
            municipality.append((code,name,row))
        elif code and code.endswith("000") and code!="00000":
            prefectures[code[:2]]=(name,row)
        elif not code:
            p=re.match(r"^(\d{2})(?!\d)(.+)$",normalized)
            if p and p.group(1)!="00":
                prefectures[p.group(1)]=(p.group(2),row)
    if len(prefectures)!=47 or len(municipality)<1700 or len(municipality)>1800:
        raise ValueError(f"Invalid regional roster: prefectures={len(prefectures)} city={len(municipality)}")
    if len(set(c for c,_,_ in municipality))!=len(municipality):
        raise ValueError("Duplicate municipality codes")
    return municipality,prefectures

def main():
    if AUDIT.exists() or CSVOUT.exists():raise FileExistsError("R451 already exists")
    published=printed_rates()
    results=[];region_rates=[];all_pref_checks=0;all_pref_mismatch=0;all_printed=0
    for year in range(2017,2025):
        path,raw,sha,encoding=original_file(year)
        rows=list(csv.reader(io.StringIO(raw.decode(encoding))))
        cols=locate_columns(rows)
        cities,pref=get_regions(rows)
        witness={"year":year,"source_path":path.relative_to(ROOT).as_posix(),"original_sha256":sha,"source_bytes":len(raw),"municipality_count":len(cities),"prefecture_count":len(pref),"age_rate_matches":0,"prefecture_cases_with_no_unknown_matching_original":0,"prefecture_cases_with_no_unknown_differing":0,"prefecture_cases_with_unreported_municipality":0,"exclusion_occurrences":0,"region_rate_rows":0}
        for age,(dc,nc) in cols.items():
            totals=[0,0]
            ps=defaultdict(lambda:[0,0]);excluded=Counter()
            for c,name,row in cities:
                d,_=number(row[dc]);n,_=number(row[nc])
                if d is None or n is None:
                    excluded[c[:2]]+=1
                    witness["exclusion_occurrences"]+=1
                    continue
                totals[0]+=d;totals[1]+=n
                ps[c[:2]][0]+=d;ps[c[:2]][1]+=n
            if totals[0]==0:raise ValueError("Invalid zero national denominator")
            rate=(Decimal(100)*Decimal(totals[1])/Decimal(totals[0])).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)
            if rate!=published[(year,age)]:raise ValueError(f"Published national rate mismatch {year},{age}: {rate} vs {published[(year,age)]}")
            witness["age_rate_matches"]+=1
            for pid,(pname,raw_pref) in pref.items():
                pref_d,_=number(raw_pref[dc]);pref_n,_=number(raw_pref[nc])
                complete=excluded[pid]==0
                matches=bool(complete and pref_d is not None and pref_n is not None and [pref_d,pref_n]==ps[pid])
                if complete:
                    if matches:witness["prefecture_cases_with_no_unknown_matching_original"]+=1
                    else:witness["prefecture_cases_with_no_unknown_differing"]+=1
                else:witness["prefecture_cases_with_unreported_municipality"]+=1
                d,n=ps[pid]
                rate_pref=(Decimal(100)*Decimal(n)/Decimal(d)).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP) if d>0 else None
                region_rates.append({"fiscal_year":year,"prefecture_code":pid,"prefecture_label":pname,"age_group":age,"known_target_people":d,"known_attending_people":n,"computed_rate_percent_one_decimal":str(rate_pref) if rate_pref is not None else "NA_DENOMINATOR_ZERO","excluded_municipalities":excluded[pid],"prefecture_aggregate_original_matches_when_complete":matches if complete else None,"derived_not_printed_by_publisher":True})
                witness["region_rate_rows"]+=1
        if witness["age_rate_matches"]!=7 or witness["region_rate_rows"]!=329 or witness["prefecture_cases_with_no_unknown_differing"]!=0:
            raise ValueError(f"Source inconsistency {year} {witness}")
        all_printed+=witness["age_rate_matches"]
        all_pref_checks+=witness["prefecture_cases_with_no_unknown_matching_original"]
        all_pref_mismatch+=witness["prefecture_cases_with_no_unknown_differing"]
        results.append(witness)
    if all_printed!=56 or len(region_rates)!=2632 or all_pref_mismatch:
        raise ValueError("H05 8-year national/regional completeness failed")
    CSVOUT.parent.mkdir(parents=True,exist_ok=True)
    with CSVOUT.open("w",encoding="utf-8",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(region_rates[0]))
        w.writeheader();w.writerows(region_rates)
    audit={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),"item_id":"H05-5","source_scope":"2017–2024 original e-Stat municipality general health checkups, 47 prefectures and 7 age groups with published rates","original_source_retrieved_at":"see preserved R449 and CODEX issue20 source receipts","official_published_national_rates_reproduced":56,"national_rate_expected":56,"prefecture_derived_rate_rows":len(region_rates),"prefecture_original_aggregate_cases_without_unknown_exact":all_pref_checks,"prefecture_original_aggregate_mismatches":all_pref_mismatch,"years":results,"derived_rates_csv":CSVOUT.relative_to(ROOT).as_posix(),"meaning_note":"Derived rates are formula-based from official municipal source and exclude unknown numerator OR denominator. They are not claims of 47-prefecture agency-printed rates. Official national printed 56 values checked separately. Unreported 8th age group retains raw original counts, but publisher does not publish a rate. Cities are counted once; no prefecture rows added to municipal denominator.","no_na_imputation":True,"raw_original_http_byte_sha256_verified_from_prior_records":True,"full_109_item_qa_automatically_promoted":False,"formal_QA_status":"HOLD awaiting explicit assessment of all seven conditions","analysis":"NOT_RUN"}
    AUDIT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"jst":audit["recorded_at_jst"],"national":all_printed,"prefecture_rate_rows":len(region_rates),"prefecture_subtotals_exact":all_pref_checks,"unexpected_mismatches":all_pref_mismatch},ensure_ascii=False))

if __name__=="__main__":
    main()
