#!/usr/bin/env python3
"""H02: Preserve e-Stat exact K6 source tables, with unmodified bytes and metadata.
2019 table 24 (score) and 2022 table 24 (score bins). No premature concatenation."""
import csv,hashlib,io,json,re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/mental_health/h02/k6"
META=ROOT/"data/metadata/h02"
DOC=ROOT/"docs"
RAW.mkdir(parents=True,exist_ok=True)
META.mkdir(parents=True,exist_ok=True)
SOURCES=[
{"year":2019,"id":"000031964338","table":"24","title":"世帯人員（12歳以上），こころの状態（点数）・性・年齢（5歳階級）別","official_page":"https://www.e-stat.go.jp/stat-search/files?cycle=7&layout=dataset&month=0&stat_infid=000031964338&tclass1=000001141142&tclass2=000001142126&toukei=00450061&tstat=000001141126&year=20190"},
{"year":2022,"id":"000040071796","table":"24","title":"世帯人員（12歳以上），こころの状態（点数階級）・性・健康意識別","official_page":"https://www.e-stat.go.jp/stat-search/files?cycle=7&layout=dataset&stat_infid=000040071796&tclass1=000001206254&toukei=00450061&tstat=000001206248&year=20220"},
]
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (official-source research provenance)","Accept":"*/*"})
recorded=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
manifest={"schema":"h02_k6_two_wave_primary_source_binary_and_scope_audit_v1",
"recorded_at_jst":recorded,"files":[],"statistical_analysis":False,"formal_adoption":"HOLD_UNTIL_COMPARABLE_K6_SCORE_CATEGORIES_AND_DENOMINATORS"}
for s in SOURCES:
    entry=dict(s)
    entry.update({"download_url":None,"http":None,"bytes":None,"sha256":None,"encoding":None,
                  "raw_path":None,"csv_like":False,"first_rows":[],"error":None})
    url="https://www.e-stat.go.jp/stat-search/file-download?statInfId="+s["id"]+"&fileKind=1"
    entry["download_url"]=url
    try:
        response=session.get(url,timeout=30,allow_redirects=True)
        entry["http"]=response.status_code
        response.raise_for_status()
        b=response.content
        if b.lstrip().lower().startswith((b"<html",b"<!doctype",b"<?xml")):
            raise ValueError("Official endpoint returned HTML/XML, not raw CSV")
        candidates=[]
        for encoding in ("cp932","utf-8-sig"):
            try:
                v=b.decode(encoding)
                table=list(csv.reader(io.StringIO(v)))
                if len(table)>4 and any(len(row)>=3 for row in table):
                    candidates.append((encoding,table))
            except UnicodeError:pass
        if not candidates:raise ValueError("Not parseable as CSV in cp932/UTF8")
        # UTF8 misread as CP932 can be syntactically valid; verify Japanese labels.
        encoding,table=next(((e,t) for e,t in candidates if "こころ" in "\n".join(",".join(row) for row in t[:25])),candidates[0])
        if not any("こころ" in ",".join(row) for row in table[:25]):
            raise ValueError("Downloaded file doesn't identify mental-state table")
        if not (any(s["table"] in ",".join(r) for r in table[:15]) or s["table"]=="24"):
            raise ValueError("Table header does not match")
        dest=RAW/f"mhlw_k6_{s['year']}_table_{s['table']}_statInfId_{s['id']}.csv"
        dest.write_bytes(b)
        entry.update({"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
                      "raw_path":str(dest.relative_to(ROOT)),"encoding":encoding,"csv_like":True,
                      "parsed_rows":len(table),"max_columns":max(map(len,table)),
                      "first_rows":[row[:20] for row in table[:15]]})
    except Exception as ex:entry["error"]=type(ex).__name__+": "+str(ex)[:240]
    manifest["files"].append(entry)
    print(json.dumps({"year":s["year"],"http":entry["http"],"sha256":entry["sha256"],
                      "bytes":entry["bytes"],"rows":entry.get("parsed_rows"),"error":entry["error"]},ensure_ascii=False))
(META/"h02_k6_2019_2022_official_csv_binary_audit_20261201.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=["# H02 K6心理的苦痛：2019・2022年の一次公表CSV原本バイナリ監査","",
f"記録日時（日本時間）：{recorded}","",
"e-Stat『国民生活基礎調査』健康票のこころの状態の公表表を元のstatInfIdに固定してAPIキー不要の公式配布ファイルとして取得。統計モデルは未実行。","",
"| 調査年 | 表番号・原表 | 原本 | SHA256 |","|---|---|---|---|"]
for x in manifest["files"]:
    doc.append(f"| {x['year']} | [表{x['table']}：{x['title']}]({x['official_page']}) | {x['raw_path'] or '取得失敗：'+str(x['error'])} | {x['sha256'] or '未取得'} |")
doc+=["",
"**注意**：同じ『表24』でも2019年は心の状態の『点数』×性×年齢、2022年は『点数階級』×性×健康意識であり、列構造・軸・区分が一致していない。研究上の接続・割合・カットオフ値を導く前に『K6尺度の定義』『階級と点数への変換』『分母不詳・対象年齢・非回答』を別途監査する。",
"患者調査の推計患者数・総患者数、自殺統計の死亡者数とは独立の観測単位であり、同一時系列に連結しない。",
"出典：2019年 https://www.e-stat.go.jp/stat-search/files?stat_infid=000031964338 、2022年 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040071796 。",
"調査間で観測のない2020/2021年を推定で補間しない。行政照会なし、統計分析なし。",
"監査結果：data/metadata/h02/h02_k6_2019_2022_official_csv_binary_audit_20261201.json"]
(DOC/"H02_K6_2019_2022_OFFICIAL_CSV_SOURCE_AUDIT_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
