#!/usr/bin/env python3
"""R469: preserve primary government's nationwide-vs-prefectural Monthly Labour Survey scope evidence."""
import hashlib,json,urllib.request,re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data/audits/R469_C02_15_NATIONAL_REGIONAL_MLS_PUBLICATION_SCOPE_GATE.json"
SRC=ROOT/"data/raw/research/r469_c02_15_mls_scope"
OFFICIAL={
 "method_mhlw":"https://www.mhlw.go.jp/toukei/list/dl/maikin-kaisetsu-20240408.pdf",
 "monthly_national_list":"https://www.e-stat.go.jp/stat-search/files?tstat=000001011791",
 "regional_release_index":"https://www.mhlw.go.jp/toukei/list/30-1a.html",
 "pref_local_hokkaido":"https://www.pref.hokkaido.lg.jp/ss/tuk/007mls/"
}
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def run():
 OUT.parent.mkdir(parents=True,exist_ok=True);SRC.mkdir(parents=True,exist_ok=True)
 records=[];errors=[]
 for name,url in OFFICIAL.items():
  try:
   req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (COVID19-Pandemic-Research first-party audit)"})
   with urllib.request.urlopen(req,timeout=40) as resp:
    data=resp.read()
    assert resp.status==200
    actual=resp.geturl()
   mime="pdf" if data.startswith(b"%PDF") else "html"
   assert mime=="pdf" or b"<html" in data[:3000].lower() or b"<!doctype" in data[:3000].lower()
   path=SRC/(name+"."+mime)
   path.write_bytes(data)
   assert hashlib.sha256(path.read_bytes()).digest()==hashlib.sha256(data).digest()
   if mime=="pdf":
    import fitz
    doc=fitz.open(stream=data,filetype="pdf")
    selection=[{"page":i+1,"text_sample":doc[i].get_text("text")[:4500]} for i in range(min(4,len(doc)))]
    doc.close()
    indicators={k:any(k in x["text_sample"] for x in selection) for k in ["地方調査","全国調査","都道府県","雇用","事業所"]}
   else:
    soup=BeautifulSoup(data.decode("utf-8","replace"),"html.parser")
    text=soup.get_text(" ",strip=True)
    selection=[]
    for word in ["地方調査（月別結果）","地方調査","全国調査","ベンチマーク","都道府県別","就業形態","雇用"]:
     pos=text.find(word)
     if pos>=0:selection.append({"phrase":word,"context":text[max(0,pos-100):pos+280]})
    indicators={k:k in text for k in ["地方調査","全国調査","都道府県","雇用","事業所"]}
   records.append({"name":name,"source_url":url,"actual_url":actual,"original_path":str(path.relative_to(ROOT)),
                   "sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),"obtained_at_jst":jst(),
                   "format":mime,"source_terms":indicators,"selected_direct_source_excerpts":selection[:15]})
  except Exception as e:errors.append({"name":name,"url":url,"error":f"{type(e).__name__}: {e}"})
 out={"audit_id":"R469","item_id":"C02-15","recorded_at_jst":jst(),"sources":records,"errors":errors,
  "interpretation":"Nationwide MLS original candidate cannot certify prefectural MLS regional survey: distinct national and regional publication systems; do not infer an unavailable prefecture×industry×size×employment type joint panel.",
  "next_required_action":"Identify region-level official publications covering 2017-2024; inspect exact published coordinate availability, definitions, classification and revision across years. Only acquire real primary data, and mark nonpublished intersections explicitly.",
  "formal_qa":"HOLD","adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
 print(json.dumps({"R469":"GOVERNMENT_NATIONAL_REGIONAL_SCOPE", "source_count":len(records),
   "errors":errors,"jst":out["recorded_at_jst"]},ensure_ascii=False))
if __name__=="__main__":run()
