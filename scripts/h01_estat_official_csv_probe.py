#!/usr/bin/env python3
"""H01: verify official e-Stat 5-4 file CSV direct-access endpoints and schema.
No guessing values; report immutable checks and preserve raw CSV only if validated."""
import csv,hashlib,io,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlencode
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"data/metadata/h01"
RAW=ROOT/"data/raw/mortality/h01"
DOC=ROOT/"docs"
TABLE="0003411651"
FID="000040502537"
BASE="https://www.e-stat.go.jp/stat-search/file-download"
TARGETS=[
 {"id":"csv_primary","url":BASE+"?"+urlencode({"statInfId":FID,"fileKind":"1"})},
 {"id":"csv_default","url":BASE+"?"+urlencode({"statInfId":FID})},
 {"id":"csv_kind0","url":BASE+"?"+urlencode({"statInfId":FID,"fileKind":"0"})}
]
now=lambda:datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (compatible; public vital statistics provenance verification)","Accept":"text/csv,application/octet-stream,*/*;q=0.5","Referer":"https://www.e-stat.go.jp/stat-search/files?kikan=00450&layout=dataset&stat_infid="+FID})
results=[]
saved=None
for target in TARGETS:
    record={"id":target["id"],"source_url":target["url"],"tested_jst":now(),"http_status":None,"final_url":None,"content_type":None,"bytes":None,"sha256":None,"csv_valid":False,"columns_first_rows":[],"error":None}
    try:
        r=session.get(target["url"],timeout=25,allow_redirects=True)
        record.update({"http_status":r.status_code,"final_url":r.url,"content_type":r.headers.get("Content-Type",""),"bytes":len(r.content),"sha256":hashlib.sha256(r.content).hexdigest()})
        r.raise_for_status()
        if r.content[:200].lstrip().lower().startswith((b"<!doctype html",b"<html",b"<?xml")):
            raise ValueError("HTML/XML rather than raw data")
        decoded=None
        for charset in ["utf-8-sig","cp932"]:
            try:decoded=r.content.decode(charset);break
            except UnicodeDecodeError:pass
        if decoded is None:raise ValueError("No UTF8/CP932 decode")
        table=list(csv.reader(io.StringIO(decoded)))
        record["columns_first_rows"]=[row[:12] for row in table[:8]]
        if len(table)<15:raise ValueError("Fewer than 15 data rows")
        record["csv_valid"]=True
        if saved is None:
            RAW.mkdir(parents=True,exist_ok=True)
            saveto=RAW/("h01_estat_5_4_"+FID+"_"+target["id"]+".csv")
            saveto.write_bytes(r.content)
            saved={"path":str(saveto.relative_to(ROOT)),"bytes":len(r.content),"sha256":record["sha256"],"row_count":len(table),"encoding":charset,"url":r.url}
    except Exception as exc:
        record["error"]=type(exc).__name__+": "+str(exc)[:350]
    results.append(record)
    print(json.dumps({"id":record["id"],"http":record["http_status"],"bytes":record["bytes"],"csv":record["csv_valid"],"error":record["error"]},ensure_ascii=False))
    if saved:break
result={"schema":"h01_estat_mortality_5_4_official_csv_direct_access_probe_v1",
"recorded_at_jst":now(),"original_database":"https://www.e-stat.go.jp/dbview?sid="+TABLE,
"official_file_page":"https://www.e-stat.go.jp/stat-search/files?kikan=00450&layout=dataset&stat_infid="+FID,
"file_id":FID,"table_id":TABLE,"probes":results,"archived_raw":saved,
"notes":"File page year must be verified independently; do not assume statInfId dataset is identical to DB table or covers all years. Saved CSV is raw byte copy only; no value adoption or analysis.",
"statistical_analysis":False,"formal_adoption":"HOLD_PENDING_TABLE_AND_YEAR_VALIDATION"}
OUT.mkdir(parents=True,exist_ok=True)
(OUT/"h01_estat_5_4_official_csv_probe_20261201.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=[
"# H01 e-Stat死亡上巻5-4表：公式ファイルの直取得検査",
"",f"記録日時（日本時間）：{result['recorded_at_jst']}","",
"公式DB表：https://www.e-stat.go.jp/dbview?sid=0003411651",
"公式ファイル配布ID：000040502537  https://www.e-stat.go.jp/stat-search/files?kikan=00450&layout=dataset&stat_infid=000040502537",
"",
"## 取得試験"]
for a in results:report.append(f"- {a['id']}: HTTP {a['http_status']}、bytes {a['bytes']}、CSV形式確認 {a['csv_valid']}、SHA256 {a['sha256']}、error {a['error']}、URL {a['final_url']}")
if saved:report.extend(["","原CSVバイト保存："+saved["path"],"SHA256："+saved["sha256"],"表番号とデータ対象年はまだ照合していない。"])
else:report.extend(["","**公式CSV原本は取得に成功していない**。再取得用エンドポイントとレスポンス結果のみ保全。","代替出典・e-Stat公開ファイル一覧を追跡し、民間ミラーの数字を公式原本と偽らない。"])
report.extend(["","e-Stat APIでのDB表取得は原則appIdが必要。API ID不要の公式公開ファイルと、API認証が必要なDBを区別する。",
"2026-11-19の訂正対象は2024年『死亡 上巻5-3表』であり、本件5-4表の訂正と混同しない。",
"2017年の報告漏れに関する過年度再集計は別途版確認が必要。",
"2017～2024の月次死亡件数96セル、年計8セルを検証完了とは断定しない。",
"行政機関への照会なし、統計分析なし、原数値の正式採用保留。"])
(DOC/"H01_ESTAT_5_4_OFFICIAL_CSV_ACCESS_AUDIT_20261201.md").write_text("\n".join(report)+"\n",encoding="utf-8")
