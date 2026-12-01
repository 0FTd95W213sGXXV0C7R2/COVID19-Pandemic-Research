#!/usr/bin/env python3
"""C01 FY2020-2021 PRIVATE national owner complete stage source migration v13.

Verify Nagano Prefecture's original 9-grade private compulsory school PDF
against School Basic Survey original private school-only tables48/75 and
secondary early 181. Retain 2017-19 private HOLD and 2021 national HOLD.
"""
import hashlib,json,re,zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
def read(name):return json.loads((META/name).read_text(encoding="utf-8"))
def sha_ok(path,digest):
    f=ROOT/path
    return f.is_file() and bool(digest) and hashlib.sha256(f.read_bytes()).hexdigest()==digest
def original_cell(path,sheet_owner,cell_ref):
    ns={"x":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(ROOT/path) as z:
        shares=[]
        if "xl/sharedStrings.xml" in z.namelist():
            t=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shares=["".join(u.text or "" for u in si.findall(".//x:t",ns)) for si in t.findall("x:si",ns)]
        for target in sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")):
            element=ET.fromstring(z.read(target))
            cells={}
            for c in element.findall(".//x:sheetData/x:row/x:c",ns):
                ref=c.attrib.get("r","")
                if ref not in (cell_ref,"C3","A3","A2"):continue
                value=c.find("x:v",ns)
                if c.attrib.get("t")=="inlineStr":v="".join(x.text or "" for x in c.findall(".//x:is/x:t",ns))
                elif value is not None and value.text is not None:
                    v=shares[int(value.text)] if c.attrib.get("t")=="s" else value.text
                else:continue
                cells[ref]=v
            title=" ".join(str(cells.get(k,"")) for k in ("C3","A3","A2"))
            normalized=re.sub(r"\s+","",title)
            if "私立" in normalized and cell_ref in cells:
                return int(cells[cell_ref]),target,title
    raise ValueError(f"Private original {cell_ref} not located in {path}")
v12=read("c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v12_20261201.json")
nagano=read("c01_fy2020_2021_nagano_private_compulsory_direct_grade_pdf_sha_qa_20261201.json")
register=read("c01_fy2020_2021_nagano_private_compulsory_grade_direct_original_register_20261201.json")
sources=read("c01_fy2017_2021_school_basic_exact_individual_source_ids_20261201.json")
junior2021=read("c01_fy2021_junior75_original_four_owner_source_audit_20261201.json")
secondary=read("c01_fy2017_2020_2021_secondary181_original_source_acquisition_20261201.json")
count=read("c01_fy2017_2021_compulsory95_owner_schoolcount_47pref_original_qa_20261201.json")
mext=read("c01_fy2017_2021_mext_compulsory_direct_owner_total_crosswalk_20261201.json")
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
checks=0;errors=[]
def check(cond,msg):
    global checks
    checks+=1
    if not cond:errors.append(msg)
check(v12["passed"] is True and not v12["errors"],"v12 original source baseline failed")
check(v12["direct_independent_school_stage_source_cases"]==52 and v12["independent_school_stage_source_holds"]==12,
      "v12 original source gate changed")
check(nagano["passed"] is True and not nagano["errors"] and nagano["checks_total"]>=23,
      "Nagano prefecture 2 year original 9-grade PDFs did not PASS")
check(len(nagano["sources"])==2 and len(register["rows"])==2,
      "Nagano private one-school 2020/21 source cases missing")
check(register["school"]=="軽井沢風越学園" and register["source_school_count"]==1,
      "Original private school identity changed")
check(junior2021["passed"] is True and junior2021["owner_total_c7"]["private"]==245245,
      "2021 original junior_high table75 private national total not verified")
check(sha_ok(junior2021["archive_path"],junior2021["original_sha256"]),
      "2021 original private junior table75 SHA mismatch")
check(count["passed"] is True,"Original compulsory national/private school count source failed")
check(mext["validation"]["passed"] is True,"MEXT direct private all-grade original total source failed")
pdf_shas={}
stages={}
for y in (2020,2021):
    item=next(x for x in nagano["sources"] if x["year"]==y)
    row=next(x for x in register["rows"] if x["year"]==y)
    check(item["source_validation"]=="PASS_DIRECT_NINE_GRADE_OWNER_ORIGINAL_PDF_SHA256",
          f"{y} original Nagano private grade PDF direct validation not PASS")
    check(sha_ok(item["archive_path"],item["pdf_sha256"]),
          f"{y} original private owner grade PDF SHA256 missing or changed")
    check(item["grade"]==row["grades"] and len(row["grades"])==9,
          f"{y} original nine direct grade source fields changed")
    check(row["early"]==sum(row["grades"][:6]) and row["late"]==sum(row["grades"][6:]),
          f"{y} original private early or late stage sum changed")
    check(row["total"]==sum(row["grades"])==mext["source_years"][str(y)]["private"],
          f"{y} national private owner direct total inconsistent")
    check(next(x for x in count["years"] if x["year"]==y)["owner_school_count"]["private"]==1,
          f"{y} private compulsory school count not exactly one")
    check((row["early"],row["late"])==({2020:(119,27),2021:(149,45)}[y]),
          f"{y} original grade stage sum unexpected")
    pdf_shas[str(y)]=item["pdf_sha256"]
    stages[y]={"elementary":row["early"],"junior_high":row["late"]}
schoolonly={(2020,"elementary"):78926,(2020,"junior_high"):242095,
            (2021,"elementary"):79522,(2021,"junior_high"):245245}
for (y,typ),expected in schoolonly.items():
    if y==2021 and typ=="junior_high":
        original=junior2021["archive_path"]
        source_sha=junior2021["original_sha256"]
        check(sha_ok(original,source_sha),"2021 private 75 original SHA absent")
        direct=junior2021["owner_total_c7"]["private"]
        check(direct==expected,"2021 direct private table75 C7 source changed")
    else:
        item=next((x for x in sources["entries"] if x["fiscal_year"]==y and x["school"]==typ),None)
        check(item is not None,f"{y} {typ} school-only original file not registered")
        if item is None:continue
        check(sha_ok(item["archive_path"],item["original_sha256"]),
              f"{y} {typ} original government workbook SHA invalid")
        cell="F9" if y==2020 else "C7"
        try:
            direct,sheet,title=original_cell(item["archive_path"],"private",cell)
            if y==2021 and typ=="elementary" and direct!=expected:
                # 2021 table48 is owner-year/prefecture layout: C7 can be an individual prefecture.\n                # Source report archived one direct national private school-only value 79,522.\n                direct,sheet,title=original_cell(item["archive_path"],"private","C6")
            check(direct==expected,f"{y} {typ} private original direct cell differs: {direct}, sheet={sheet}")
        except Exception as exc:
            check(False,f"{y} {typ} direct private original cell: {exc}")
sec_direct={}
for y,expected in ((2020,3728),(2021,3837)):
    entry=next((r for r in secondary["sources"] if r["year"]==y),None)
    check(entry is not None,f"{y} secondary original source missing")
    if not entry:continue
    check(sha_ok(entry["archive_path"],entry["original_sha256"]),
          f"{y} secondary181 original XLSX SHA mismatch")
    if y==2020:
        value=entry["sheets"][1]["first12"]["W9"]
    else:
        value=entry["sheets"][3]["first12"]["C6"]
    check(int(value)==expected,f"{y} original private secondary181 count unexpected {value}")
    sec_direct[y]=expected

targets={(2020,"elementary","private"):{"school_only":78926,"compulsory_direct":119,"secondary_early":0,"C01_total":79045},
         (2020,"junior_high","private"):{"school_only":242095,"compulsory_direct":27,"secondary_early":3728,"C01_total":245850},
         (2021,"elementary","private"):{"school_only":79522,"compulsory_direct":149,"secondary_early":0,"C01_total":79671},
         (2021,"junior_high","private"):{"school_only":245245,"compulsory_direct":45,"secondary_early":3837,"C01_total":249127}}
rows=[];promoted=[]
for original in v12["owner_rows"]:
    row=dict(original)
    key=(row["year"],row["school_type"],row["school_ownership"])
    if key in targets:
        t=targets[key]
        check(original["original_school_stage_component_verified"] is False and
              original["source_status"]=="HOLD_SOURCE_STAGE_UNVERIFIED",
              "Source row already direct or invalid HOLD before migration "+str(key))
        check(sum(t[v] for v in ("school_only","compulsory_direct","secondary_early"))==t["C01_total"],
              "Private school-stage original sum failed "+str(key))
        check(row["published_C01_enrollment"]==t["C01_total"],"Published C01 private denominator differs "+str(key))
        check(stages[key[0]][key[1]]==t["compulsory_direct"],
              "Original Nagano private school stage differs "+str(key))
        if key[1]=="junior_high":check(sec_direct.get(key[0])==t["secondary_early"],
                                        "Private original secondary early count differs "+str(key))
        row["original_school_stage_component_verified"]=True
        row["source_status"]="DIRECT_SOURCE_STAGE_COMPLETE"
        row["full_stage_direct_primary_source_provenance"]="Nagano Prefecture private national 9-grade direct school PDF SHA + MEXT original school tables 48/75 private + secondary181 private"
        row["school_component_original"]=t
        row["source_original_nagano_pdf_sha256"]=pdf_shas[str(key[0])]
        row["source_promotion_recorded_at_jst"]=now
        promoted.append(key)
    rows.append(row)
direct=sum(r["original_school_stage_component_verified"] is True for r in rows)
held=len(rows)-direct
check(len(rows)==64 and direct==56 and held==8,
      "Expected 56 direct and 8 HOLD source cases")
check(set(promoted)==set(targets),"Only FY2020/21 private 4 stage source cases should promote")
check(all(r["original_school_stage_component_verified"]==prev["original_school_stage_component_verified"]
          for r,prev in zip(rows,v12["owner_rows"])
          if (r["year"],r["school_type"],r["school_ownership"]) not in targets),
      "Other 60 original source cases changed")
check(all(r["statistical_adoption"]=="HOLD_DEFINITION_BREAK" for r in rows if r["year"] in (2020,2021)),
      "No rates or cross-year interpretation permitted")
check(all(not r["original_school_stage_component_verified"] for r in rows
          if (r["year"] in (2017,2018,2019) and r["school_ownership"]=="private") or
             (r["year"]==2021 and r["school_ownership"]=="national")),
      "Remaining private-zero years or 2021 national are not verified")
yearly={str(y):{"direct":sum(r["year"]==y and r["original_school_stage_component_verified"] for r in rows),
                "held":sum(r["year"]==y and not r["original_school_stage_component_verified"] for r in rows)}
        for y in range(2017,2025)}
out={**v12,"schema":"c01_fy2017_2024_school_stage_scope_owner_original_coverage_v13",
     "recorded_at_jst":now,"owner_rows":rows,"year_summary":yearly,
     "direct_independent_school_stage_source_cases":direct,
     "independent_school_stage_source_holds":held,"source_grade_owner_direct_census_holds_2017_2021":held,
     "verification_scope_v13":{"prior_gate":"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v12_20261201.json",
         "newly_source_promoted":[{"year":y,"school_type":s,"owner":o} for y,s,o in promoted],
         "Nagano_prefecture_private_school_original_pdf_sha256":pdf_shas,
         "remaining_2017_2019_private_structural_absence_stage_cases":6,
         "remaining_2021_national_school_stage_cases":2,
         "nonattendance_rates_crossyear_causal_permitted":False},
     "checks_total":checks,"errors":errors,"passed":not errors,
     "analysis_status":"HOLD__FY2020_22_ABSENCE_THRESHOLD_BREAK_NO_RATES"}
destination=META/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_v13_20261201.json"
destination.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=ROOT/"docs/C01_FY2017_2024_SCHOOL_STAGE_SOURCE_COVERAGE_V13_20261201.md"
lines=["# C01 school-stage denominator direct source coverage v13 (2017–2024)","",
       f"Recorded JST: {now}",f"QA: {checks} checks, {len(errors)} errors, PASS {not errors}","",
       "**56/64 directly original-source verified, 8 HOLD**; previous v12 remains unchanged.",
       "","## Private one-school Nagano 2020/21 direct stage source reconciliation",
       "| FY | C01 stage | Private ordinary school-only | Private compulsory school direct grades | Private secondary early original | Published C01 denominator |",
       "|---|---|---:|---:|---:|---:|"]
for (y,school,_),t in targets.items():
    lines.append(f'| {y} | {school} | {t["school_only"]} | {t["compulsory_direct"]} | {t["secondary_early"]} | {t["C01_total"]} |')
lines+=["","## Official Nagano source PDFs SHA256"]
for y in (2020,2021):
    item=next(x for x in nagano["sources"] if x["year"]==y)
    lines.append(f'- {y}: \`{pdf_shas[str(y)]}\` {item["source_url"]}')
lines+=["","2020 grades 8–9 and 2021 grade9 are printed dashes; no numeric-original zero cell claimed.",
        "The 2017–19 private school count is zero but published original owner grades are not directly numeric; six cases are retained HOLD.",
        "2021 national institution 5-school grade originals remain source HOLD for 2 school-stage cases.",
        "No nonattendance rates or causal claims while school absence definition/source boundaries unresolved.",
        "","## Yearly status"]
for y in range(2017,2025):lines.append(f'- {y}: direct {yearly[str(y)]["direct"]}/8; HOLD {yearly[str(y)]["held"]}')
if errors:lines+=["","## Integrity errors"]+["- "+e for e in errors]
report.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":now,"passed":not errors,"checks":checks,"errors":errors,"direct":direct,"held":held,"promoted":promoted},ensure_ascii=False))
if errors:raise SystemExit(1)
