"""Download official originals; preserve bytes, encoding and vintage. No analysis."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import hashlib, json, time, urllib.request, zipfile
sources = {
    "monthly_amount.csv": "https://www.e-stat.go.jp/stat-search/file-download?fileKind=1&statInfId=000040270646",
    "items_2015_2019.csv": "https://www.e-stat.go.jp/stat-search/file-download?fileKind=1&statInfId=000040270649",
    "items_2020_2024.csv": "https://www.e-stat.go.jp/stat-search/file-download?fileKind=1&statInfId=000040270650",
    "adjusted_growth.xls": "https://www.stat.go.jp/data/kakei/longtime/zuhyou/disc-adj.xls",
    "adjusted_amount.xls": "https://www.stat.go.jp/data/kakei/longtime/zuhyou/disc-adj-v.xls",
}
stamp = datetime.now(timezone(timedelta(hours=9)))
out = Path("kakei_originals_" + stamp.strftime("%Y%m%d_%H%M%S"))
out.mkdir()
report = []
for name, url in sources.items():
    record = dict(file=name, url=url)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"}), timeout=30) as response:
                data = response.read()
                ct = response.headers.get("Content-Type", "")
            if not data or "html" in ct.lower() or data.lstrip()[:1] == b"<":
                raise ValueError("Unexpected response")
            if name.endswith(".xls") and not data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
                raise ValueError("Not an OLE Excel file")
            if name.endswith(".csv"):
                import csv, io
                for enc in ("utf-8-sig", "cp932", "utf-16"):
                    try:
                        decoded = data.decode(enc)
                        break
                    except UnicodeError:
                        continue
                else:
                    raise ValueError("Unknown CSV encoding")
                rows = list(csv.reader(io.StringIO(decoded)))
                if len(rows) < 2 or max(map(len, rows)) < 2:
                    raise ValueError("Not a tabular CSV")
                record.update(encoding=enc, raw_rows=len(rows))
            (out/name).write_bytes(data)
            record.update(status="downloaded", bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), content_type=ct)
            break
        except Exception as exc:
            record.update(status="failed", error=str(exc))
            if attempt < 2:
                time.sleep(2**attempt)
    report.append(record)
(out/"manifest.json").write_text(json.dumps({"retrieved_jst":stamp.isoformat(),"sources":report},ensure_ascii=False,indent=2),encoding="utf-8")
with zipfile.ZipFile(str(out)+".zip","w",zipfile.ZIP_DEFLATED) as z:
    for p in out.iterdir():
        z.write(p,p.name)
print(json.dumps(report,ensure_ascii=False,indent=2))
print(str(out)+".zip")
