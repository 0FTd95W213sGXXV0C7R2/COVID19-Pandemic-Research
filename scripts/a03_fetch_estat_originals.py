"""Acquire official CSV bytes; no statistical analysis. Created 2026-12-05T13:53:04.738+09:00."""
import argparse, csv, hashlib, io, json, re, time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from urllib.request import Request, urlopen

def now():
    return datetime.now(timezone(timedelta(hours=9))).isoformat()

def validate(data):
    for encoding in ("utf-8-sig", "cp932"):
        try:
            s = data.decode(encoding)
        except UnicodeError:
            continue
        if not s.strip() or s.lstrip().startswith(("<", "{", "[")) or "\x00" in s:
            raise ValueError("not CSV")
        rows = list(csv.reader(io.StringIO(s), strict=True))
        if len(rows) < 2 or max(map(len, rows)) < 2:
            raise ValueError("insufficient CSV structure")
        return encoding
    raise ValueError("unknown encoding")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="data/metadata/A03_ESTAT_UNIFIED_ACQUISITION_20261205.json")
    ap.add_argument("--output", default="data/raw/a03/estat")
    ap.add_argument("--execute", action="store_true")
    args = ap.parse_args()
    rows = json.loads(Path(args.manifest).read_text(encoding="utf-8"))["rows"]
    ids = [x["statInfId"] for x in rows]
    if len(ids) != 32 or len(set(ids)) != 32:
        raise ValueError("expected 32 unique files")
    for row in rows:
        u = urlsplit(row["url"])
        if u.scheme != "https" or u.hostname != "www.e-stat.go.jp" or not re.fullmatch(r"\d{12}", row["statInfId"]) or parse_qs(u.query).get("statInfId") != [row["statInfId"]]:
            raise ValueError("invalid source")
    if not args.execute:
        print("Validated manifest: 32 unique sources; no network used")
        return 0
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for row in rows:
        ident = row["statInfId"]
        record = dict(id=ident, url=row["url"], started_jst=now())
        try:
            with urlopen(Request(row["url"], headers={"User-Agent":"Research CSV acquisition/1.0"}), timeout=30) as response:
                if response.status != 200 or urlsplit(response.url).hostname != "www.e-stat.go.jp":
                    raise ValueError("unexpected response")
                data = response.read(50_000_001)
                if len(data) > 50_000_000:
                    raise ValueError("size cap exceeded")
                length = response.headers.get("Content-Length")
                if length is not None and int(length) != len(data):
                    raise ValueError("length mismatch")
                record["final_url"] = response.url
            encoding = validate(data)
            digest = hashlib.sha256(data).hexdigest()
            target = out / (ident + "_" + digest + ".csv")
            if target.exists():
                if target.read_bytes() != data:
                    raise ValueError("existing file mismatch")
            else:
                with target.open("xb") as f:
                    f.write(data)
            if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
                raise ValueError("readback mismatch")
            record.update(status="saved", sha256=digest, bytes=len(data), encoding=encoding, file=str(target))
        except Exception as exc:
            record.update(status="failed", error=str(exc))
        record["finished_jst"] = now()
        results.append(record)
        with (out / "acquisition_log.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False)+"\n")
        time.sleep(1)
    return 0 if all(x["status"] == "saved" for x in results) else 1

if __name__ == "__main__":
    raise SystemExit(main())
