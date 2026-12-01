#!/usr/bin/env python3
"""Discover exact FY2017-21 School Basic Survey e-Stat category IDs.

Only government-issued category IDs are accepted. Discovery DOES NOT assert
that source workbook cells or FY enrolment denominators have been reconciled.
"""
import hashlib,json,re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/c01"
OUT=META/"c01_fy2017_2021_school_basic_estat_official_discovery_20261201.json"
STAMP=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
BASE="https://www.e-stat.go.jp/stat-search/files"
ROOTS={2017:"000001110643",2018:"000001123176",2019:"000001135783",2020:"000001148386",2021:"000001161251"}
TARGETS=("小学校","中学校","義務教育学校","中等教育学校")
s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,*/*"})
out={"schema":"c01_fy2017_2021_estat_year_and_school_category_official_discovery_v1",
     "recorded_at_jst":STAMP,"years":[],"no_original_source_claim":True,
     "adoption":"HOLD"}
def extract(url):
    r=s.get(url,timeout=22)
    r.raise_for_status()
    soup=BeautifulSoup(r.text,"html.parser")
    links=[]
    for a in soup.select("a[href]"):
        href=a.get("href","")
        label=" ".join(a.get_text(" ",strip=True).split())
        if not label or "tclass" not in href:continue
        q=parse_qs(urlsplit(href).query)
        classes={k:v[0] for k,v in q.items() if re.fullmatch(r"tclass[1-5]",k) and v}
        if classes:
            links.append({"label":label[:140],"classes":classes,"href":href[:250]})
    return {"source_url":url,"sha256_html":hashlib.sha256(r.content).hexdigest(),
            "http":r.status_code,"links":links,"e_stat_file_ids":[
              {"name":" ".join(a.get_text(" ",strip=True).split())[:130],
               "statInfId":a.get("data-value")}
              for a in soup.select("a[data-value]")
              if re.fullmatch(r"\d{10,14}",a.get("data-value",""))][:15]}
def unique_by_class(candidates,cls):
    data={}
    for c in candidates:
        val=c["classes"].get(cls)
        if val:data.setdefault(val,c)
    return list(data.values())
for year,root in ROOTS.items():
    base={"toukei":"00400001","tstat":"000001011528","tclass1":root,"layout":"datalist"}
    def url(q):
        from urllib.parse import urlencode
        return BASE+"?"+urlencode(q)
    rec={"fiscal_year":year,"tclass1":root,"year_root_url":url(base),
         "stages":[],"school_categories":[],"errors":[]}
    try:
        v=extract(url(base))
        rec["stages"].append({"step":"root","sha256_html":v["sha256_html"],
                              "link_count":len(v["links"]),"root_anchor_examples":v["links"][:75],"candidate_labels":[
                              x["label"] for x in v["links"] if "初等中等" in x["label"]][:8]})
        # The year root already lists all exact published-school tclass4 leaves.
        # Restrict to the published branch identified by the root's 総括 table.
        summary=next((a for a in v["links"] if a["label"].startswith("総括") and a["classes"].get("tclass4")),None)
        if summary is None:raise ValueError("Published survey branch cannot be located from official 総括 link")
        pub2=summary["classes"]["tclass2"]
        pub3=summary["classes"]["tclass3"]
        rec["published_class2"]=pub2
        rec["published_class3"]=pub3
        for t in TARGETS:
            matches=[a for a in v["links"] if re.match(r"^"+re.escape(t)+r"(?:\s|\[|　)",a["label"])
                     and a["classes"].get("tclass2")==pub2 and a["classes"].get("tclass3")==pub3
                     and a["classes"].get("tclass4")]
            for a in matches:
                values=a["classes"]
                rec["school_categories"].append({"school":t,"tclass1":root,
                    "tclass2":pub2,"tclass3":pub3,"tclass4":values["tclass4"],
                    "official_url":url({**base,"tclass2":pub2,"tclass3":pub3,
                                        "tclass4":values["tclass4"],"page":1}),
                    "government_source_link_text":a["label"]})
            if len(matches)!=1:rec["errors"].append("Official "+t+" leaf not unique: "+str(len(matches)))
    except Exception as e:rec["errors"].append("root "+str(e)[:220])
    seen={}
    for c in rec["school_categories"]:
        seen[(c["school"],c["tclass4"])]=c
    rec["school_categories"]=list(seen.values())
    out["years"].append(rec)
    print(json.dumps({"year":year,"root":root,"categories":[(c["school"],c["tclass4"]) for c in rec["school_categories"]],
                      "stages":rec["stages"],"errors":rec["errors"]},ensure_ascii=False))
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if sum(len(r["school_categories"]) for r in out["years"])==0:
    raise SystemExit("No official school-level e-Stat categories identified; preserve scope diagnostics")
