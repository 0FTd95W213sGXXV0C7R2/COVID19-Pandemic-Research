#!/usr/bin/env python3
"""A01: compare archived FDMA 2024fy PDFs against current public bytes, without changing the originals."""
from __future__ import annotations
import csv
import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "data/metadata/a01"
ARCHIVE = ROOT / "data/raw/fdma/weekly_pdf_2024fy"
DOCS = ROOT / "docs"
PREFIX = "fdma_2024fy_remote_binary_comparison_20261201"
FIELDS = ["week_start","source_url","archived_sha256","manifest_sha256","remote_sha256",
          "archived_bytes","remote_bytes","manifest_etag","remote_etag",
          "manifest_last_modified","remote_last_modified","http_status","comparison_status","error"]

def now_jst():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")

def manifest_records():
    paths = sorted(META.glob("fdma_2024fy_pdf_binary_manifest_*.json"))
    records = {}
    for path in paths:
        src = json.loads(path.read_text(encoding="utf-8"))
        for rec in src["records"]:
            wk = rec["week_start"]
            if wk in records:
                raise ValueError(f"Duplicate manifest week {wk}: {path}")
            records[wk] = rec
    expected = [(date(2024,4,8) + timedelta(days=7*i)).isoformat() for i in range(51)]
    if sorted(records) != expected:
        raise ValueError(f"Manifest coverage invalid. Missing: {sorted(set(expected)-set(records))}; extra: {sorted(set(records)-set(expected))}")
    return records

def validate_url(url):
    u = urlparse(url)
    if not (u.scheme == "https" and u.netloc == "www.fdma.go.jp"
            and re.fullmatch(r"/disaster/coronavirus-situ/items/r[67]/coronavirus_kekka_r[67][0-9]{4}\.pdf",u.path)
            and not u.query and not u.fragment):
        raise ValueError(f"Unapproved URL: {url}")

def compare_one(week, record):
    url=record["source_url"]
    out={k:"" for k in FIELDS}
    out.update(week_start=week,source_url=url,manifest_sha256=record.get("sha256",""),
               manifest_etag=record.get("etag",""),manifest_last_modified=record.get("last_modified",""))
    try:
        validate_url(url)
        archive_path=ARCHIVE/f"fdma_{week}.pdf"
        original=archive_path.read_bytes()
        out["archived_bytes"]=len(original)
        out["archived_sha256"]=hashlib.sha256(original).hexdigest()
        if not original.startswith(b"%PDF-") or out["archived_sha256"]!=out["manifest_sha256"]:
            out["comparison_status"]="ARCHIVE_INTEGRITY_ERROR"
            return out
        for attempt in range(3):
            try:
                with urlopen(Request(url,headers={"User-Agent":"COVID19-Pandemic-Research-A01-version-compare/1.0","Cache-Control":"no-cache"}),timeout=35) as response:
                    if urlparse(response.geturl()).netloc!="www.fdma.go.jp":
                        raise ValueError("Redirected outside official FDMA domain")
                    binary=response.read(8_000_001)
                    out["http_status"]=response.status
                    out["remote_etag"]=response.headers.get("ETag","")
                    out["remote_last_modified"]=response.headers.get("Last-Modified","")
                    content_type=response.headers.get("Content-Type","").lower()
                if len(binary)>8_000_000 or len(binary)<1000 or not binary.startswith(b"%PDF-") or "pdf" not in content_type:
                    raise ValueError("Current response is not a valid PDF within size limit")
                out["remote_bytes"]=len(binary)
                out["remote_sha256"]=hashlib.sha256(binary).hexdigest()
                out["comparison_status"]="MATCH" if out["remote_sha256"]==out["archived_sha256"] else "CONTENT_CHANGED"
                break
            except Exception as e:
                out["error"]=f"{type(e).__name__}: {e}"
                out["comparison_status"]="FETCH_ERROR"
                if attempt<2: time.sleep(2**attempt)
    except Exception as e:
        out["comparison_status"]="ARCHIVE_OR_URL_ERROR"
        out["error"]=f"{type(e).__name__}: {e}"
    return out

def main():
    began=now_jst()
    originals=manifest_records()
    results=[]
    with ThreadPoolExecutor(max_workers=6) as pool:
        tasks={pool.submit(compare_one,w,r):w for w,r in originals.items()}
        for f in as_completed(tasks): results.append(f.result())
    results.sort(key=lambda r:r["week_start"])
    counts={status:sum(r["comparison_status"]==status for r in results)
            for status in sorted({r["comparison_status"] for r in results})}
    if len(results)!=51: raise RuntimeError("Expected 51 results")
    csv_path=META/(PREFIX+".csv")
    with csv_path.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS)
        writer.writeheader();writer.writerows(results)
    payload={
        "schema":"a01_fdma_remote_binary_comparison_v1",
        "started_at_jst":began,"recorded_at_jst":now_jst(),
        "scope":"51 archived binary SHA256 vs public FDMA PDF binary fetched on comparison day",
        "records_checked":len(results),"counts":counts,
        "all_51_match":counts.get("MATCH",0)==51,
        "limitations":"Matching current bytes does not establish absence of earlier post-publication corrections. PDFs not rewritten; no CSV analysis or adoption.",
        "csv_path":str(csv_path.relative_to(ROOT))
    }
    (META/(PREFIX+".json")).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report=DOCS/"A01_FDMA_2024FY_REMOTE_BINARY_COMPARISON_20261201.md"
    report.write_text(
        "# A01 消防庁2024年度51週 原本の現行公開版とのバイナリ照合\n\n"
        f"記録日時（日本時間）：{payload['recorded_at_jst']}\n\n"
        f"対象：2024-04-08開始週から2025-03-24開始週まで、51週。\n\n"
        f"保存原PDF・SHA256マニフェストと消防庁公式URLから今回取得したPDFのSHA256をバイナリ単位で比較。結果：{json.dumps(counts,ensure_ascii=False)}。\n\n"
        "結果の詳細：data/metadata/a01/fdma_2024fy_remote_binary_comparison_20261201.csv。"
        "原PDFバイナリ・元CSV・人間による目視承認状態は一切変更しない。\n\n"
        "注意：一致しても過去の未記録の差し替えがなかったことを証明せず、"
        "訂正履歴・個別利用条件・原PDFページ全体の画像照合は別工程。"
        "正式採用0件、human_visual_verified=false、review_decision=PENDINGを維持する。\n\n"
        "出典：消防庁公式PDF各週URL（上記CSV）。\n",
        encoding="utf-8"
    )
    print(json.dumps(payload,ensure_ascii=False))
if __name__=="__main__": main()
