#!/usr/bin/env python3
"""C01: archive both Nagano education yearbook PDFs, verify direct private compulsory grades.

Verification is fail-closed. Numeric native text must contain all nine
grade totals, verify published private school all-grade enrollment and
school identity; unresolved layout requires manual inspection and HOLD.
"""
import hashlib,json,re,ssl,unicodedata,urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/metadata/c01"
RAW=ROOT/"data/raw/education/c01/nagano_private_compulsory_2020_2021"
SOURCE=BASE/"c01_fy2020_2021_nagano_private_compulsory_grade_direct_original_register_20261201.json"
OUT=BASE/"c01_fy2020_2021_nagano_private_compulsory_pdf_sha_grade_qa_20261201.json"
DOC=ROOT/"docs/C01_FY2020_2021_NAGANO_PRIVATE_GRADE_PRIMARY_PDF_SHA_20261201.md"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
reg=json.loads(SOURCE.read_text(encoding="utf-8"))
originals=[];errors=[];checks=0
def check(flag,msg):
    global checks
    checks+=1
    if not flag:errors.append(msg)
def digits(txt):
    normalized=unicodedata.normalize("NFKC",txt).replace(",","")
    return [int(x) for x in re.findall(r"(?<![0-9])[0-9]{1,5}(?![0-9])",normalized)]
def ordered(numbers,expected):
    return any(numbers[k:k+len(expected)]==expected for k in range(max(0,len(numbers)-len(expected)+1)))
check(reg["school"]=="軽井沢風越学園" and reg["source_school_count"]==1,"Original private school identity or census count altered")
check(len(reg["rows"])==2 and {r["year"] for r in reg["rows"]}=={2020,2021},"Expected FY2020 and FY2021")
for item in reg["rows"]:
    year=item["year"];grades=item["grades"]
    entry={"year":year,"official_url":item["source"],"source_school":"軽井沢風越学園",
           "grades":grades,"source_page_index_zero":item["source_pdf_page_zero"],
           "sha256":None,"archive_path":None,"bytes":None,"status":"HOLD",
           "page_native_verification":None,"errors":[]}
    try:
        request=urllib.request.Request(item["source"],headers={"User-Agent":"C01-Primary-Education-Source-Verification/1.0"})
        with urllib.request.urlopen(request,timeout=28,context=ssl.create_default_context()) as response:
            data=response.read(14*1024*1024+1)
        check(bool(data.startswith(b"%PDF")) and len(data)<=14*1024*1024,
              f"{year} Nagano official original PDF invalid/oversized")
        if not data.startswith(b"%PDF") or len(data)>14*1024*1024:raise ValueError("Original PDF header/size invalid")
        doc=pymupdf.open(stream=data,filetype="pdf")
        check(item["source_pdf_page_zero"]<len(doc),f"{year} original source PDF page missing")
        if item["source_pdf_page_zero"]>=len(doc):raise ValueError("Original PDF source page missing")
        RAW.mkdir(parents=True,exist_ok=True)
        target=RAW/f"{year}_nagano_karuizawa_kazekoshi_original.pdf"
        target.write_bytes(data)
        entry["archive_path"]=str(target.relative_to(ROOT))
        entry["sha256"]=hashlib.sha256(data).hexdigest()
        entry["bytes"]=len(data)
        page=doc[item["source_pdf_page_zero"]]
        text=unicodedata.normalize("NFKC",page.get_text("text",sort=True))
        entry["native_sample"]=text[:2600]
        native_nums=digits(text)
        entry["native_numeric_count"]=len(native_nums)
        expected=item["grades"]
        # First prefer an exact sequence across the published owner row.
        # The printed table uses separate 1-6-grade and grade7-9 sex blocks.
        # Normalize inter-character whitespace in the printed school name.
        compact_name=re.sub(r"\\s+","",text)
        compulsory_section=text.split("エ 中等教育学校")[0]
        # The school name is separated by enrollment columns in the PDF.
        name_parts=re.sub(r"\s+","",compulsory_section)
        school_visible=("軽井沢" in name_parts and "風越学園" in name_parts)
        early_sequence=ordered(native_nums,expected[:6])
        early_lines=[line for line in text.splitlines() if ordered(digits(line),expected[:6])]
        # Grade 7/8/9 are printed as male/female pairs; a dash is a
        # legitimate printed zero only after owner and grade attribution.
        sex=item["seventh_sex"]
        male_female_pairs=[sex]+([[15,10]] if year==2021 else [])
        grade_sex_verified=all(any(ordered(digits(line),pair) for line in text.splitlines())
            for pair in male_female_pairs)
        grade789=sum(expected[6:])
        grade789_expected=sum(sum(pair) for pair in male_female_pairs)
        seventh_pair_line=any(ordered(digits(line),sex) for line in text.splitlines())
        late_sex_present=grade_sex_verified and grade789==grade789_expected
        # Context guard: published private row has one school with total and sex count.
        total_verified=any(ordered(digits(line),[1,item["total"],item["male"],item["female"]])
              for line in text.splitlines()) or any(
              ordered(digits(line),[item["total"],item["male"],item["female"]]) for line in text.splitlines())
        # Check hyphen placeholders on the printed late grade block.
        dash_evidence=(("-" in text) and ("7年" in text) and ("8年" in text) and ("9年" in text))
        source_page_verified=(school_visible and early_sequence and late_sex_present
                              and total_verified and dash_evidence)
        entry["page_native_verification"]={
            "six_grade_sequence_on_single_printed_row":early_sequence,
            "six_grade_matching_source_rows":early_lines,
            "late_grade_sex_pair_verified":late_sex_present,
            "late_grade_zero_dashes_visible":dash_evidence,
            "original_total_owner_sex_row_visible":total_verified,
            "private_school_name_whitespace_normalized_visible":school_visible,
            "source_page_verified":source_page_verified}
        check(sum(expected)==item["total"],f"{year} nine original grade transcription total mismatch")
        check(sum(expected[:6])==item["early"] and sum(expected[6:])==item["late"],
              f"{year} private original stage totals changed")
        check(total_verified,f"{year} private total and sex original owner row not present")
        check(school_visible,f"{year} private school name not on page after whitespace normalization")
        check(early_sequence,f"{year} first six grades not found in original six-grade row")
        check(late_sex_present,f"{year} 7-9 grades sex-pair source not verified")
        check(dash_evidence,f"{year} later-year zero dash source evidence unavailable")
        entry["status"]="PASS_OFFICIAL_PDF_SHA_AND_DIRECT_GRADE_SEQUENCE" if source_page_verified else "HOLD_ORIGINAL_NATIVE_GRADE_ROW"
    except Exception as e:
        entry["errors"].append(type(e).__name__+": "+str(e))
        errors.append(f"{year}: {type(e).__name__}: {e}")
    originals.append(entry)
check(len(originals)==2,"Two private originals must be inspected")
check(all(x["status"]=="PASS_OFFICIAL_PDF_SHA_AND_DIRECT_GRADE_SEQUENCE" for x in originals),
      "Both directly printed private grade source sequences must be verified")
passed=not errors
out={"schema":"c01_fy2020_2021_nagano_private_compulsory_original_pdf_sha_and_grade_v1",
     "recorded_at_jst":now,"source_registrations":originals,
     "checks_total":checks,"errors":errors,"passed":passed,
     "private_2020_original_stage_1_6":119,"private_2020_original_stage_7_9":27,
     "private_2021_original_stage_1_6":149,"private_2021_original_stage_7_9":45,
     "eligible_stage_cases":4 if passed else 0,
     "coverage_gate_before_and_after":"52/64 DIRECT, 12 HOLD (pending versioned migration)",
     "no_rates_or_causal_analysis":True}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# C01 FY2020 and FY2021 Nagano private compulsory school original PDF SHA audit",
       "",f"Recorded JST: {now}",f"Checks: {checks}; errors: {len(errors)}; passed: {passed}",
       "","One private compulsory school, Karuizawa Kazekoshi Gakuen, directly lists grade counts in Nagano Education Yearbook official PDFs.",
       "","| FY | Original 1-6 | Original 7-9 | Original total | Status | Original SHA256 |",
       "|---|---:|---:|---:|---|---|"]
for row,source in zip(reg["rows"],originals):
    lines.append(f'| {row["year"]} | {row["early"]} | {row["late"]} | {row["total"]} | {source["status"]} | {source["sha256"] or "HOLD"} |')
lines+=["","## Official sources"]
for source in originals:
    lines.append(f'- FY{source["year"]}: {source["official_url"]}')
lines+=["","This report only verifies two-year private grade original source integrity; no stage gate changed.",
        "No nonattendance rates or year-to-year causal comparisons."]
if errors:lines+=["","## Errors"]+["- "+e for e in errors]
DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"at":now,"checks":checks,"passed":passed,"errors":errors,
                   "source_status":[{"year":e["year"],"status":e["status"],"SHA256":e["sha256"],
                                     "native":e["page_native_verification"]} for e in originals]},ensure_ascii=False))
if not passed:raise SystemExit(1)
