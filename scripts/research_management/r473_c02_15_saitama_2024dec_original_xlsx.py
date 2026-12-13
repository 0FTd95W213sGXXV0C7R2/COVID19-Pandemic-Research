#!/usr/bin/env python3
"""R473 actual independent direct prefectural MLS original workbook source row audit.

The original 2024-12 Saitama monthly regional publication contains two distinct
industry×establishment-size labor-count tables (five-plus and thirty-plus).
Extract their source structure, retain original cell coordinates and compare
publisher headline independently where a matching definition exists.
No nationwide or 47-prefecture claim is allowed.
"""
from __future__ import annotations
import hashlib,json,re,urllib.request
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[2]
PAGE="https://www.pref.saitama.lg.jp/a0206/a031/202412.html"
OUT=ROOT/"data/audits/R473_C02_15_SAITAMA_2024DEC_INDEPENDENT_PREF_MLS_XLSX_TABLE_QA.json"
ORIG=ROOT/"data/raw/research/r473_c02_15_saitama_2024dec_original"
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def request(u):
 req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (COVID19-research-independent-prefectural-MLS-original)"})
 with urllib.request.urlopen(req,timeout=35) as r:
  assert r.status==200
  return r.read(),r.geturl()
def probe(wbbytes):
 from io import BytesIO
 wb=load_workbook(BytesIO(wbbytes),read_only=True,data_only=True)
 samples=[]
 for sheet in wb.worksheets:
  matches=[]
  for i,row in enumerate(sheet.iter_rows(min_row=1,max_row=min(140,sheet.max_row),max_col=min(36,sheet.max_column)),start=1):
   selected=[]
   for j,c in enumerate(row,start=1):
    v=c.value
    if v is not None and isinstance(v,(int,float,str)) and str(v).strip():
     selected.append({"coordinate":c.coordinate,"value":str(v)[:110]})
   if selected and (i<=15 or any("調査産業計" in x["value"] or "製造業" in x["value"] or "本月末" in x["value"] for x in selected)):
    matches.append({"row":i,"cells":selected[:15]})
  samples.append({"sheet":sheet.title,"rows":sheet.max_row,"cols":sheet.max_column,"selected_rows":matches[:35]})
 wb.close()
 return samples
def run():
 ORIG.mkdir(parents=True,exist_ok=True);OUT.parent.mkdir(parents=True,exist_ok=True)
 html,real=request(PAGE)
 soup=BeautifulSoup(html.decode("utf-8","replace"),"html.parser")
 original=ORIG/"publisher_202412.html";original.write_bytes(html)
 candidates=[]
 for a in soup.find_all("a",href=True):
  txt=a.get_text(" ",strip=True)
  if re.search(r"第[12]表",txt) and "推計常用労働者数" in txt:
   u=urljoin(real,a["href"]);candidates.append({"label":txt,"url":u})
 assert len(candidates)==2,("ambiguous original industry table",candidates)
 files=[];errors=[]
 for i,c in enumerate(candidates,1):
  try:
   raw,final=request(c["url"])
   assert raw.startswith(b"PK\x03\x04"),("not actual XLSX",c["url"])
   dst=ORIG/f"pref_saitama_202412_industry_size_table{i}.xlsx"
   dst.write_bytes(raw);assert hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(raw).digest()
   samples=probe(raw)
   files.append({**c,"final_url":final,"path":str(dst.relative_to(ROOT)),
    "sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),
    "retrieved_at_jst":now(),"original_sheet_structure":samples})
  except Exception as e:errors.append({"table":i,"error":f"{type(e).__name__}: {e}"})
 x={"audit_id":"R473","recorded_at_jst":now(),"item_id":"C02-15","publisher_page":PAGE,
    "publisher_original_path":str(original.relative_to(ROOT)),
    "publisher_original_sha256":hashlib.sha256(html).hexdigest(),"publisher_original_bytes":len(html),
    "independent_official_source_workbooks":files,"errors":errors,
    "interpretation":"This is a one-prefecture one-month independent 2024-12 original for two published size bands and industry subsets. It proves available monthly regional source bytes, NOT 47-prefecture 2017-24 full research scope.",
    "formal_qa":"HOLD","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n")
 print(json.dumps({"R473":"SAITAMA_DIRECT_MONTHLY_ORIGINAL_XLSX","files":len(files),
    "sizes":[z["bytes"] for z in files],"errors":errors,"jst":x["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":run()
