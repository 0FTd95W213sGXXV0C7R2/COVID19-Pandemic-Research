#!/usr/bin/env python3
"""R477: archive original first-party Statistics Bureau 2024 population PDF
and independently compare Table 1's 2017-2024 national values with the
already retained national annual candidate. Fail closed on any mismatch.
"""
from __future__ import annotations
import csv, hashlib, json, re, subprocess, urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[2]
URL="https://www.stat.go.jp/data/jinsui/2024np/pdf/2024np.pdf"
RAW=ROOT/"data/raw/research/r477_a05_2_2024_population_annual_firstparty.pdf"
SOURCE=ROOT/"data/processed/demography/national_population_2017_2024.csv"
OUT=ROOT/"data/audits/R477_A05_2_2017_2024_NATIONAL_8_DIRECT_OFFICIAL_PDF_TABLE1.json"
def stamp():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def main():
 req=urllib.request.Request(URL,headers={
    "User-Agent":"Mozilla/5.0 (compatible; public academic provenance verification)",
    "Accept":"application/pdf,*/*"})
 with urllib.request.urlopen(req,timeout=90) as resp:
  code=resp.status
  raw=resp.read(15_000_001)
 assert code==200 and raw.startswith(b"%PDF-") and 20000<len(raw)<=15_000_000,(code,len(raw),raw[:60])
 RAW.parent.mkdir(parents=True,exist_ok=True)
 RAW.write_bytes(raw)
 retrieved=stamp()
 pdf_sha=sha(RAW)
 proc=subprocess.run(["pdftotext","-f","1","-l","1","-layout",str(RAW),"-"],
  capture_output=True,text=True,check=True)
 text=proc.stdout.replace("\u00a0"," ")
 assert "表１" in text or "表1" in text or "表 １" in text, "Publisher table-one heading missing in page one"
 published={}
 locations={}
 for line_number,line in enumerate(text.splitlines(),start=1):
  match=re.match(r"\s*(20(?:17|18|19|20|21|22|23|24))\s+(\d{1,3}(?:,\d{3})+)\b",line)
  if not match:continue
  y=int(match.group(1))
  assert y not in published,("duplicate annual source year",y)
  published[y]=int(match.group(2).replace(",",""))
  locations[y]={"pdf_page":1,"pdftotext_layout_line":line_number,"original_text":line.strip()[:420]}
 expected_years=set(range(2017,2025))
 assert set(published)==expected_years,("Official Table1 2017-2024 original values not uniquely extracted",published,"text head",text[:2200])
 candidates={}
 with SOURCE.open(encoding="utf-8",newline="") as f:
  for row in csv.DictReader(f):
   y=int(row["year"])
   if y in expected_years:
    assert y not in candidates,("duplicate saved candidate year",y)
    assert row["geography"]=="Japan" and row["date"]==f"{y}-10-01"
    assert row["source_url"]==URL and row["source_table"]=="1"
    candidates[y]=int(row["population_thousands"])
 assert set(candidates)==expected_years
 checks=[{"year":y,"direct_official_pdf_thousand":published[y],
          "archived_candidate_thousand":candidates[y],
          "matches":published[y]==candidates[y],"source_coordinate":locations[y]}
          for y in range(2017,2025)]
 assert all(c["matches"] for c in checks),("National total source conflict",checks)
 audit={
   "audit_id":"R477","item_id":"A05-2","recorded_at_jst":stamp(),
   "first_party_publisher":"総務省統計局（人口推計）",
   "official_source_url":URL,"publisher_report_date":"2025-04-14",
   "source_page":1,"source_table":"表１ 男女別総人口の推移（2005年～2024年）",
   "original_archive_path":str(RAW.relative_to(ROOT)),
   "original_retrieved_at_jst":retrieved,"http_status":code,
   "original_bytes":len(raw),"original_sha256":pdf_sha,
   "comparison_candidate_path":str(SOURCE.relative_to(ROOT)),
   "comparison_candidate_sha256":sha(SOURCE),
   "years":list(range(2017,2025)),"original_years_found":len(published),
   "direct_original_matches":sum(c["matches"] for c in checks),
   "original_value_checks":checks,
   "unit":"千人","reference_date":"各年10月1日",
   "limitations":[
      "An independently stored April 2025 2024-report retrospective Table1, not eight individually as-issued annual editions.",
      "National total population for eight years only; does not verify age-sex-nationality intersections or all prefectures.",
      "2020 national census pivot and pre-2020 intercensal revision must retain their edition meanings.",
      "Only the original first page Table1 is compared; other pages or tables are not audited.",
      "Do not alter formal item HOLD or run analysis."
   ],
   "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"
 }
 OUT.parent.mkdir(parents=True,exist_ok=True)
 OUT.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R477":"PASS_BOUNDED_SOURCE","source_url":URL,"year_matches":8,
       "pdf_sha256":pdf_sha,"JST":audit["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":main()
