#!/usr/bin/env python3
"""R466: close 2023 Aug-2024 Dec as-issued LFS PDF gap using OFFICIAL e-Stat facets.

Every month list URL originates from first-party R465 facet hrefs.
Extract numbers from the PDF itself WITHOUT selecting to match the saved API.
Preserve PDF raw bytes, source page, publication month, e-Stat ID, SHA, and
all numerical vintage differences. Household LFS is not establishment MLS.
"""
from __future__ import annotations
import hashlib,json,re,unicodedata,urllib.parse,urllib.request,time
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
import fitz
ROOT=Path(__file__).resolve().parents[2]
INDEX=ROOT/"data/audits/R465_C02_15_ESTAT_MONTH_QUERY_CODE_PROBES.json"
RAW=ROOT/"data/raw/research/issue20-followup/jpsre-v20-additional-responses.json"
BASE=ROOT/"data/audits/R459_C02_15_FULL_288_ARCHIVED_LFS_AND_2017_XLSX_VINTAGE_GATE.json"
ORIG=ROOT/"data/raw/research/r466_c02_15_2023aug_2024dec_as_issued_estat"
OUT=ROOT/"data/audits/R466_C02_15_2023AUG_2024DEC_17_OFFICIAL_MONTHLY_PDF_VINTAGE_QA.json"
TARGET=[(2023,m) for m in range(8,13)]+[(2024,m) for m in range(1,13)]
UA="Mozilla/5.0 (compatible; COVID19-Research-Original-Source-QA/1.0)"
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
def sha(data):return hashlib.sha256(data).hexdigest()
def fetch(url):
 last=None
 for t in range(3):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":UA}),timeout=35) as r:
    if r.status!=200:raise ValueError(f"HTTP {r.status}")
    return r.read(),r.geturl()
  except Exception as e:
   last=e
   if t<2:time.sleep((t+1)*2)
 raise RuntimeError(f"{type(last).__name__}: {last} URL={url}")
def archive():
 data=RAW.read_bytes();audit=json.loads(BASE.read_text(encoding="utf-8"))
 assert sha(data)==audit["official_saved_api"]["sha256"]
 j=json.loads(data)
 values=j["c0215data"]["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]
 lookup={}
 for v in values:
  y=int(v["@time"][:4]);m=int(v["@time"][6:8]);c=v["@cat01"]
  k=(y,m,c)
  assert k not in lookup
  lookup[k]=int(v["$"])
 assert len(lookup)==288
 return lookup,sha(data)
def official_month_pages():
 doc=json.loads(INDEX.read_text(encoding="utf-8"))
 assert doc["audit_id"]=="R465"
 maps={}
 for y in (2023,2024):
  row=next(z for z in doc["query_probes"] if z["year"]==y and z["query_month_code"] is None)
  assert row["http"]==200
  for link in row["month_query_facets"]:
   mt=re.fullmatch(r"(1[0-2]|[1-9])月",link["label"])
   if not mt:continue
   m=int(mt.group(1))
   path=urllib.parse.urljoin("https://www.e-stat.go.jp",link["href"])
   u=urllib.parse.urlsplit(path)
   params=urllib.parse.parse_qs(u.query)
   assert u.hostname=="www.e-stat.go.jp" and params.get("year")==[f"{y}0"]
   assert "month" in params and "tclass2" in params
   maps[(y,m)]=path
 assert all(x in maps for x in TARGET),sorted(set(TARGET)-set(maps))
 return maps
def locate_pdf(page,year,month):
 raw,url=fetch(page);soup=BeautifulSoup(raw,"html.parser")
 title=soup.title.get_text(" ",strip=True) if soup.title else ""
 assert re.search(rf"{year}年\s*{month}月",title),("wrong month page",page,title)
 downloads=[]
 for a in soup.find_all("a",href=True):
  href=a["href"]
  if "/stat-search/file-download?" not in href or a.get_text(" ",strip=True)!="PDF":continue
  params=urllib.parse.parse_qs(urllib.parse.urlsplit(href).query)
  id_=(params.get("statInfId") or [None])[0]
  if id_ and params.get("fileKind")==["2"]:downloads.append((id_,urllib.parse.urljoin("https://www.e-stat.go.jp",href)))
 assert len(downloads)>=1
 # Exactly the first entry of official filtered dataset is the monthly 結果の概要.
 # Inspect neighboring HTML text and original href to reject later reference PDFs.
 first_id,first_url=downloads[0]
 original_link=soup.find("a",href=re.compile(r"stat_infid="+first_id+"(?:\x26|$)"))
 assert original_link is not None and "結果の概要" in original_link.get_text(" ",strip=True),("not monthly overview",first_id)
 return {"monthly_index_url":page,"index_resolved_url":url,"index_sha256":sha(raw),
         "index_title":title,"first_pdf_id":first_id,"official_pdf_url":first_url,
         "pdf_results_in_month":len(downloads)}
def candidates_2018_2023(doc):
 # Reuse the original-PDF structural shape, not the API expected values.
 found={}
 for pidx,page in enumerate(doc):
  if "産業" not in page.get_text("text"):continue
  numeric_rows=defaultdict(list)
  for x0,y0,x1,y1,word,*_ in page.get_text("words",sort=False):
   if re.fullmatch(r"\d{1,5}",word):
    center=round(((y0+y1)/2)/2)*2
    numeric_rows[center].append((x0,int(word)))
  for y,items in numeric_rows.items():
   vals=[n for _,n in sorted(items)]
   for z in range(max(0,len(vals)-14)):
    a=vals[z:z+15]
    if len(a)==15 and 50<=a[0]<500 and 5000<=a[1]<8000 and 100<=a[2]<1000 and 500<=a[3]<2000 and 100<=a[10]<1000:
     found[(pidx+1,tuple(a))]={"page":pidx+1,"row":a,"pdf_y_rounded":y}
 return list(found.values())
def page1_label_value(page,needle):
 words=page.get_text("words",sort=False)
 width=page.rect.width;height=page.rect.height
 labels=[]
 for x0,y0,x1,y1,w,*_ in words:
  s=unicodedata.normalize("NFKC",str(w))
  if needle=="accommodation":
   ok=("宿泊" in s and "飲食" in s) or (s.startswith("宿泊業") and len(s)>3)
  else:ok=needle==s
  if ok and x0>width*.43 and height*.14<y0<height*.80:
   labels.append((x0,y0,x1,y1,s))
 selected=[]
 for x0,y0,x1,y1,label in labels:
  others=[]
  for a,b,c,d,s,*_ in words:
   val=unicodedata.normalize("NFKC",str(s)).replace(",","")
   if a<=x1+1 or abs((b+d-y0-y1)/2)>3:continue
   if re.fullmatch(r"\d{3,5}",val):
    others.append((a,int(val)))
  if others:
   val=sorted(others)[0][1]
   selected.append({"value":val,"label":label,"label_bbox":[x0,y0,x1,y1],"pdf_page":1,
                    "selection":"same PDF table row first numeric column to right of independently named industry label"})
 unique={(z["value"],round(z["label_bbox"][1])):z for z in selected}
 return list(unique.values())
def parse_pdf(blob,year,month):
 d=fitz.open(stream=blob,filetype="pdf")
 try:
  front=unicodedata.normalize("NFKC",d[0].get_text("text"))
  compact=re.sub(r"[\r\n 　]+","",front)
  year_id=str(year) in front
  month_id=bool(re.search(rf"(?<!\d)0?{month}月分",compact))
  matches=re.findall(r"就業者数[はが]([0-9]{4})万人",compact)
  total=int(matches[0]) if matches and len(set(matches))==1 else None
  old_rows=candidates_2018_2023(d) if year==2023 else []
  old=[r for r in old_rows if total is not None and abs(sum(r["row"][:2])-total)<=2]
  if len(old)==1:
   chosen=old[0]
   industry={"manufacturing":{"value":chosen["row"][3],"pdf_page":chosen["page"],"selection":"original 15-cell employed row, agriculture+nonagriculture balance to published headline"},
             "accommodation_food":{"value":chosen["row"][10],"pdf_page":chosen["page"],"selection":"original 15-cell employed row, agriculture+nonagriculture balance to published headline"}}
   path="old_employed_industry_row"
  else:
   made=page1_label_value(d[0],"製造業")
   hosp=page1_label_value(d[0],"accommodation")
   industry={"manufacturing":made[0] if len(made)==1 else None,
             "accommodation_food":hosp[0] if len(hosp)==1 else None}
   path="first_page_named_original_value_table"
  return {"year_verified":year_id,"month_verified":month_id,
          "pages":len(d),"independent_headline_total":total,
          "headline_total_candidates":matches[:10],
          "industry_extraction_method":path,"old_candidates":len(old_rows),"old_balance_matches":len(old),
          "industry":industry}
 finally:d.close()
def run():
 lookup,source_sha=archive();month_indexes=official_month_pages()
 ORIG.mkdir(parents=True,exist_ok=True);OUT.parent.mkdir(parents=True,exist_ok=True)
 originals=[];observations=[];comparisons=[];errors=[]
 for y,m in TARGET:
  try:
   idx=locate_pdf(month_indexes[(y,m)],y,m)
   dest=ORIG/f"{y}{m:02d}_estat_{idx['first_pdf_id']}.pdf"
   if dest.exists():blob=dest.read_bytes();url="REUSED_SAVED_ORIGINAL"
   else:blob,actual_url=fetch(idx["official_pdf_url"]);url=actual_url
   assert blob.startswith(b"%PDF") and 50000<=len(blob)<=3000000
   digest=sha(blob)
   q=parse_pdf(blob,y,m)
   if not dest.exists():dest.write_bytes(blob)
   assert sha(dest.read_bytes())==digest
   originals.append({"year":y,"month":m,**idx,
                     "local_path":str(dest.relative_to(ROOT)),"sha256":digest,
                     "bytes":len(blob),"retrieved_at_jst":jst(),"final_pdf_url":url})
   observations.append({"year":y,"month":m,**q})
   if not q["year_verified"] or not q["month_verified"]:
    errors.append({"year":y,"month":m,"stage":"PUBLICATION_MONTH_IDENTITY_UNVERIFIED"});continue
   original={"00":({"value":q["independent_headline_total"],"pdf_page":1,"selection":"first-page original employment headline"}) if q["independent_headline_total"] is not None else None,
             "10":q["industry"]["manufacturing"],"67":q["industry"]["accommodation_food"]}
   for cat,entry in original.items():
    if entry is None:continue
    val=entry["value"]
    compare=lookup[(y,m,cat)]
    comparisons.append({"year":y,"month":m,"industry_code":cat,"issued_value":val,
          "saved_api_value":compare,"saved_minus_issued":compare-val,
          "unit":"ten_thousand_persons","official_original_url":idx["official_pdf_url"],
          "official_statInfId":idx["first_pdf_id"],"source_pdf_sha256":digest,
          "pdf_page":entry["pdf_page"],"extraction_selection":entry["selection"]})
   if len(original)!=3 or any(z is None for z in original.values()):
    errors.append({"year":y,"month":m,"stage":"ORIGINAL_VALUE_CELL_UNRESOLVED",
                   "verified":list(original[k] is not None for k in original)})
  except Exception as e:
   errors.append({"year":y,"month":m,"stage":"OFFICIAL_ORIGINAL_SOURCE_OR_EXTRACT",
                  "error":f"{type(e).__name__}: {str(e)[:400]}"})
 stats=Counter("same" if r["saved_minus_issued"]==0 else "different" for r in comparisons)
 out={"audit_id":"R466","item_id":"C02-15","recorded_at_jst":jst(),
   "source_month_locator":"data/audits/R465_C02_15_ESTAT_MONTH_QUERY_CODE_PROBES.json",
   "source_archived_api":{"path":str(RAW.relative_to(ROOT)),"sha256":source_sha},
   "required_months":len(TARGET),"originals_saved":len(originals),
   "official_monthly_originals":originals,"source_extraction":observations,
   "direct_pdf_vs_archived_api_cells":comparisons,"direct_verified_cells":len(comparisons),
   "equal_count":stats["same"],"different_count":stats["different"],"errors":errors,
   "interpretation":"Directly published issue-month Labour Force Survey raw numbers are distinct from subsequently adjusted long-series versions. Never overwrite either.",
   "research_limits":["2023 Aug to 2024 Dec original source publication is first-party e-Stat government publication; the PDF is NOT Monthly Labour Survey establishment data.",
     "The current archived e-Stat LFS DB source is a saved wrapper; independently fetched upstream HTTP bytes not established by this LFS comparison.",
     "This verifies only national total/manufacturing/accommodation-food 3 monthly series, not full age/sex/region/establishment/industry/employment-type research scope.",
     "Original PDF extraction must not use target DB values for row selection."],
   "formal_qa":"HOLD","formal_adoption":"NOT_ADOPTED","analysis":"NOT_RUN"}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"R466":"ESTAT_AS_ISSUED_PDF_CLOSURE","originals":len(originals),"months":len(TARGET),
   "values":len(comparisons),"equal":stats["same"],"different":stats["different"],
   "errors":errors,"jst":out["recorded_at_jst"]},ensure_ascii=False))
 if len(originals)!=17 or len(comparisons)!=51 or errors:
  raise SystemExit("R466 incomplete source verification; raw binaries and diagnostics saved locally; HOLD")
if __name__=="__main__":run()
