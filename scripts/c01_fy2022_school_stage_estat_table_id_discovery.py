#!/usr/bin/env python3
"""Find exact 2022 e-Stat school-stage workbook identifiers, with strict provenance.
Discovery only: candidate identifiers are not treated as verified Excel contents.
"""
import json,re,html
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"data/metadata/c01/c01_fy2022_school_basic_stage_exact_worksheet_candidate_register_20261201.json"
O=ROOT/"data/metadata/c01/c01_fy2022_school_basic_stage_estat_discovery_20261201.json"
registry=json.loads(P.read_text(encoding="utf-8"))
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (compatible; COVID19ResearchOriginalSourceAudit/1.0)","Accept":"text/html,application/xhtml+xml,*/*"})
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
out={"schema":"c01_fy2022_estat_stage_table_id_discovery_v1","recorded_at_jst":now,"results":[],"candidate_only":True}
for item in registry["tables"]:
  name=item["table_name"]; number=item["table_number"]; url=item["e_stat_list"]
  r={"school":item["school"],"table_number":number,"expected_name":name,"listing_url":url,
     "http":None,"html_sha256":None,"title_present":False,"nearby_html_excerpt":None,"candidate_ids":[],
     "candidate_links":[],"confirmed_stat_infid":None,"error":None}
  try:
    import hashlib
    response=session.get(url,timeout=35);r["http"]=response.status_code
    response.raise_for_status()
    source=response.text;r["html_sha256"]=hashlib.sha256(response.content).hexdigest()
    soup=BeautifulSoup(source,"html.parser")
    phrase=name.replace("（","(").replace("）",")")
    candidates=[]
    for tag in soup.find_all(string=True):
      s=str(tag).strip()
      if not s or (number!="TO_IDENTIFY_FROM_SECTION" and not (name in s or (number in s and len(s)<50))):
        continue
      parent=tag.parent
      for depth in range(1,8):
        if parent is None:break
        block=str(parent)
        text=parent.get_text(" ",strip=True)
        if name in text and len(text)<2500:
          ids=re.findall(r"(?:stat[_-]?inf[_-]?id|statInfId)[^0-9]{0,35}(\d{10,14})",block,re.I)
          links=[urljoin(url,a.get("href")) for a in parent.find_all("a",href=True)
                 if ("stat" in a.get("href","") or "download" in a.get("href",""))]
          if ids or links:
            candidates.append({"depth":depth,"ids":list(dict.fromkeys(ids))[:10],
                               "links":links[:10],"text":text[:400],"html_excerpt":block[:1600]})
        parent=parent.parent
    if not candidates:
      position=source.find(name)
      if position>=0:
        r["title_present"]=True
        r["nearby_html_excerpt"]=source[max(0,position-1800):position+3000]
    else:
      r["title_present"]=True
      r["candidate_links"]=list(dict.fromkeys(x for q in candidates for x in q["links"]))[:15]
      r["candidate_ids"]=list(dict.fromkeys(x for q in candidates for x in q["ids"]))[:15]
      r["nearby_html_excerpt"]=candidates[:3]
    # A listing-level identifier cannot be trusted if more than one item uses the same ID.
    # Preserve unverified status until file is downloaded and workbook title independently checked.
  except Exception as e:
    r["error"]=type(e).__name__+": "+str(e)[:300]
  out["results"].append(r)
  print(json.dumps({k:r[k] for k in ("school","table_number","http","title_present","candidate_ids","error")},ensure_ascii=False))
O.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
