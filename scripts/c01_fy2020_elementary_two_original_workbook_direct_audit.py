#!/usr/bin/env python3
"""FY2020 elementary owner census: verify original e-Stat tables 48 and 102.

Uses exact original byte-level SHA-256 and worksheet cells, not cached previews.
No rates, causal inference, other years, or unverified owner promotion.
"""
import hashlib,io,json,re,zipfile,xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
BASE=Path(__file__).resolve().parents[1]
M=BASE/"data/metadata/c01"
record=json.loads((M/"c01_fy2017_2021_school_basic_seven_exact_id_original_sha_archive_20261201.json").read_text(encoding="utf-8"))
prior=json.loads((M/"c01_fy2017_2024_school_stage_source_ownership_coverage_gate_20261201.json").read_text(encoding="utf-8"))
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
errors=[];checks=0
def check(ok,description):
    global checks
    checks+=1
    if not ok: errors.append(description)
def original(school):
    entries=[x for x in record["entries"] if x["fiscal_year"]==2020 and x["school"]==school]
    check(len(entries)==1,"Expected one independently archived 2020 "+school)
    x=entries[0]
    path=BASE/x["archive_path"]
    check(path.is_file(),"Missing original XLSX "+str(path))
    b=path.read_bytes()
    check(hashlib.sha256(b).hexdigest()==x["original_sha256"],
          "Original SHA256 mismatch "+school)
    check(x["status"].startswith("ORIGINAL_XLSX_ARCHIVED__"),
          "Original source identity not verified "+school)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        check(z.testzip() is None,"Corrupt original XLSX "+school)
        book=ET.fromstring(z.read("xl/workbook.xml"))
        names=[a.get("name") for a in book.findall(NS+"sheets/"+NS+"sheet")]
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            root=ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared=["".join(t.text or "" for t in q.iter(NS+"t")) for q in root.findall(NS+"si")]
        sheets={}
        for i,name in enumerate(names,1):
            root=ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            cells={}
            for c in root.iter(NS+"c"):
                key=c.get("r","")
                row=re.search(r"\d+$",key)
                if not row or int(row.group())>9: continue
                v=c.find(NS+"v")
                value=v.text if v is not None else None
                if c.get("t")=="inlineStr":
                    inside=c.find(NS+"is")
                    value="".join(t.text or "" for t in inside.iter(NS+"t")) if inside is not None else value
                if value is not None and c.get("t")=="s":
                    value=shared[int(value)]
                if value is not None:cells[key]=str(value)
            sheets[name]=cells
    return x,sheets
x48,w48=original("elementary")
x102,w102=original("compulsory_education")
def src_integer(cells,address,description):
    val=cells.get(address)
    check(val is not None and val.isdecimal(),description+" "+address+" invalid source cell")
    return int(val) if val is not None and val.isdecimal() else None
results=[]
for owner,s48,s102 in (("all","48(4-1)","102(2-1)"),
                       ("public","48(4-3)","102(2-2)")):
    a=w48[s48]; b=w102[s102]
    check(a.get("L2","").startswith("48") and "児" in a.get("M2",""),
          owner+" original elementary title incorrect")
    check(b.get("P2","").startswith("102") and "生" in b.get("Q2",""),
          owner+" original compulsory title incorrect")
    standalone=src_integer(a,"F9",owner+" standalone")
    grade_cols="IJKLMNOPQRSTUVWXYZ"
    grades=[src_integer(b,col+"9",owner+" grade") for col in grade_cols]
    total=src_integer(b,"F9",owner+" 9-grade total")
    check(all(x is not None for x in grades),owner+" missing grade cells")
    early=sum(grades[:12]); late=sum(grades[12:])
    check(total==early+late,owner+" sum of 9 grades != original total")
    matching=[r for r in prior["owner_rows"] if
              r["year"]==2020 and r["school_type"]=="elementary" and
              r["school_ownership"]==owner]
    check(len(matching)==1,owner+" original published denominator missing")
    target=matching[0]["published_C01_enrollment"]
    check(standalone+early==target,owner+" independent original sum differs from MEXT census")
    results.append({"fiscal_year":2020,"school_type":"elementary",
        "school_ownership":owner,"standalone_original":standalone,
        "original_48_cell":s48+"!F9","compulsory_grades_1_6_original":early,
        "original_102_cells":[s102+"!"+col+"9" for col in grade_cols[:12]],
        "compulsory_late_7_9_original":late,
        "MEXT_C01_original_enrollment":target,"independent_original_match":standalone+early==target,
        "original_48_sha256":x48["original_sha256"],
        "original_102_sha256":x102["original_sha256"],
        "official_original_urls":[x48["official_metadata_url"],x102["official_metadata_url"]]})
check(len(results)==2 and all(r["independent_original_match"] for r in results),
      "Need two verified FY2020 elementary owner direct comparisons")
out={"schema":"c01_fy2020_elementary_source_original_48_102_direct_audit_v1",
     "recorded_at_jst":now,"source_original_workbooks":2,
     "direct_owner_cases":results,"direct_count":len(results),
     "checks":checks,"errors":errors,"passed":not errors,
     "other_owner_scope":"HOLD_ORIGINAL_GRADES_NOT_ARCHIVED",
     "other_school_stage":"HOLD_SECONDARY_FIRST_STAGE",
     "statistics":"NOT_PERFORMED"}
p=M/"c01_fy2020_elementary_all_public_original_48_102_direct_cells_20261201.json"
p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# C01 2020年度小学校在籍分母の独立原Excel照合",
     "", "記録日時（日本時間）："+now, "",
     "原本：e-Stat学校基本調査2020年度の表48・102。GitHub原本SHA256再計算済み。",
     "照合対象：小学校単独＋義務教育学校1～6年（男女別12セル）。",
     "", "| 設置者 | 小学校単独 | 義務教育学校1～6年 | MEXT不登校調査在籍者数 |",
     "|---|---:|---:|---:|"]
for r in results:
    doc.append("| "+r["school_ownership"]+" | "+str(r["standalone_original"])+" | "+
               str(r["compulsory_grades_1_6_original"])+" | "+str(r["MEXT_C01_original_enrollment"])+" |")
doc+=["",f"監査項目 {checks}、不一致 {len(errors)}。",
      "国立・私立および中学校段階の原本構成成分は未完了。年度横断統計分析は禁止。",
      "出典： "+x48["official_metadata_url"]+" 、 "+x102["official_metadata_url"],
      "監査 JSON： "+str(p.relative_to(BASE))]
if errors:doc+=[""]+errors
(BASE/"docs/C01_FY2020_ELEMENTARY_ALL_PUBLIC_ORIGINAL_48_102_DIRECT_CELLS_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
print(json.dumps({"JST":now,"direct_count":len(results),"checks":checks,"errors":errors},ensure_ascii=False))
if errors: raise SystemExit("C01 FY2020 direct original source QA failed")
