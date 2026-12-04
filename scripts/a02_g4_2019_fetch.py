#!/usr/bin/env python3
"""Download the 2019 G4 official CSV as raw bytes and retain an auditable manifest."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

SOURCE = "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031978364&fileKind=1"
OUT = Path("a02_g4_2019_original")
OUT.mkdir(exist_ok=True)
report={"source":SOURCE,"downloaded":False,"status":"ORIGINAL_BYTES_HOLD","attempts":[]}
for attempt in range(1,4):
    try:
        req=urllib.request.Request(SOURCE,headers={"User-Agent":"Mozilla/5.0 (compatible; ResearchSourceAudit/1.0)","Accept":"text/csv,application/octet-stream,*/*"})
        with urllib.request.urlopen(req,timeout=25) as response:
            raw=response.read(10_000_001)
            kind=response.headers.get("Content-Type","")
            report["attempts"].append({"attempt":attempt,"http_status":response.status,"content_type":kind,"bytes":len(raw)})
        if len(raw)>10_000_000:
            raise ValueError("response_exceeds_10MB_guard")
        if len(raw)<100 or raw.lstrip()[:10].lower().startswith((b"<!doctype",b"<html")) or "text/html" in kind.lower():
            raise ValueError("unexpected_html_or_too_short_for_official_csv")
        encoding=None
        for candidate in ("cp932","utf-8-sig","utf-8"):
            try:
                decoded=raw.decode(candidate)
                encoding=candidate
                break
            except UnicodeDecodeError:
                continue
        if encoding is None:
            raise ValueError("unsupported_text_encoding")
        lines=list(csv.reader(io.StringIO(decoded)))
        if len(lines)<48:
            raise ValueError("insufficient_csv_rows")
        path=OUT/"G4_2019_000031978364.csv"
        path.write_bytes(raw)
        report.update(downloaded=True,status="BYTES_CAPTURED_COLUMNS_UNVERIFIED",sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),encoding=encoding,row_count=len(lines),first_rows=[r[:10] for r in lines[:8]],row_widths=sorted(set(map(len,lines)))[:15])
        break
    except Exception as exc:
        report["attempts"].append({"attempt":attempt,"error_type":type(exc).__name__,"error":str(exc)[:300]})
        if attempt!=3:time.sleep(2*attempt)
(OUT/"inspection.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(0 if report["downloaded"] else 2)
