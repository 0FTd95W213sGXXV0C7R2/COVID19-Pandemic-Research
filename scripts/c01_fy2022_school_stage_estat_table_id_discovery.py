#!/usr/bin/env python3
"""Discover official FY2022 School Basic Survey XLSX file IDs by exact e-Stat listing row.

Visits the original government table listings (up to 5 pages). Discovered IDs
are candidates until original Excel byte integrity is independently checked.
"""
import hashlib,json,re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse,parse_qsl,urlencode,urlunparse
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
index=json.loads((M/"c01_fy2022_school_basic_stage_exact_worksheet_candidate_register_20261201.json").read_text(encoding="utf-8"))
now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
out={"schema":"c01_fy2022_school_stage_estat_paged_id_discovery_v2","recorded_at_jst":now,
     "source":"e-Stat official file listing, exact table row number and text","results":[]}
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/xhtml+xml,*/*"})
def pageurl(url,page):
    u=urlparse(url);q=dict(parse_qsl(u.query,keep_blank_values=True))
    # exact-statInfId filtering would exclude nearby rows; remove for discovery.
    q.pop("stat_infid",None);q["page"]=str(page);q["layout"]="datalist"
    return urlunparse(u._replace(query=urlencode(q)))
for item in index["tables"]:
    target=str(item["table_number"])
    record={"school":item["school"],"expected_table":target,"expected_title":item["table_name"],
            "page_results":[],"exact_row_hits":[],"related_high_school_course_tables":[],
            "resolved_exact_stat_infid":None,"errors":[]}
    for page in range(1,6):
        url=pageurl(item["e_stat_list"],page)
        try:
            resp=s.get(url,timeout=18)
            info={"page":page,"http":resp.status_code,"url":url,
                  "sha256":hashlib.sha256(resp.content).hexdigest(),
                  "html_bytes":len(resp.content),"table_links":0}
            resp.raise_for_status()
            soup=BeautifulSoup(resp.text,"html.parser")
            links=soup.select("a[data-value]")
            info["table_links"]=len(links)
            for a in links:
                content=" ".join(a.get_text(" ",strip=True).split())
                ident=a.get("data-value","")
                if not re.fullmatch(r"\d{10,14}",ident):continue
                if target!="TO_IDENTIFY_FROM_SECTION":
                    if re.match(rf"^{re.escape(target)}(?:\s|　)",content) and item["table_name"] in content:
                        record["exact_row_hits"].append({"page":page,"title":content,"stat_infid":ident,
                          "source_url":url,"detail_url":"https://www.e-stat.go.jp"+a.get("href","")})
                elif ("生徒数" in content and
                    ("課程" in content or "全日制" in content or "学年別" in content)):
                    record["related_high_school_course_tables"].append(
                        {"page":page,"title":content,"stat_infid":ident,"source_url":url})
            record["page_results"].append(info)
            # Avoid requesting repeated identical pages when e-Stat caps listing.
            if page>1 and info["sha256"]==record["page_results"][-2]["sha256"]:break
        except Exception as ex:
            record["errors"].append({"page":page,"type":type(ex).__name__,"message":str(ex)[:220]})
    unique=sorted(set(x["stat_infid"] for x in record["exact_row_hits"]))
    if len(unique)==1:record["resolved_exact_stat_infid"]=unique[0]
    if len(unique)>1:record["errors"].append({"type":"ambiguous_id","message":str(unique)})
    out["results"].append(record)
    print(json.dumps({"table":target,"exact":record["resolved_exact_stat_infid"],
        "hits":len(record["exact_row_hits"]),"course_candidates":len(record["related_high_school_course_tables"]),
        "pages":len(record["page_results"]),"errors":record["errors"]},ensure_ascii=False))
(M/"c01_fy2022_school_basic_stage_estat_discovery_20261201.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
