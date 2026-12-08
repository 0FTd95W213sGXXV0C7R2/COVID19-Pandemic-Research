#!/usr/bin/env python3
"""Screen the priority register and archive official source files."""
import argparse
import csv
import fcntl
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
AUDITS = ROOT / "data/audits"
CRITERIA = AUDITS / "P01_SEVEN_CONDITION_QA_20261208.json"
BASELINE = AUDITS / "REGISTER_RECONCILIATION_R141_20261208.json"
JST = ZoneInfo("Asia/Tokyo")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temp = Path(output.name)
        try:
            output.write(data)
            output.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def write_json(path, value):
    atomic_write(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


DATE_PREFIX = re.compile(
    r"(?P<year>[0-9]{4})(?P<sep>[-/])(?P<month>[0-9]{1,2})"
    r"(?P=sep)(?P<day>[0-9]{1,2})"  # dash and slash must match
    r"|(?P<jy>[0-9]{4})年(?P<jm>[0-9]{1,2})月(?P<jd>[0-9]{1,2})日"
)
TIME_RANGE = re.compile(r" [0-9]{2}:[0-9]{2}:[0-9]{2}[–〜～][0-9]{2}:[0-9]{2}:[0-9]{2} JST")
URL_PATTERN = re.compile(r'https://[^\s；、，（）<>"]+')


def acquisition_dates(value):
    """Validate each recorded calendar date, preserving the original field as evidence context."""
    dates = []
    for entry in re.split(r"[;；]", value.strip()):
        # The register stores trailing parenthetical provenance annotations.
        entry = re.split(r"[（(]", entry.strip(), maxsplit=1)[0].rstrip()
        match = DATE_PREFIX.match(entry)
        if not match:
            return []
        year, month, day = (match.group("jy", "jm", "jd") if match.group("jy")
                            else match.group("year", "month", "day"))
        suffix = entry[match.end():]
        try:
            calendar_day = date(int(year), int(month), int(day))
            if suffix:
                if match.group("sep") != "-" or len(month) != 2 or len(day) != 2:
                    return []
                if TIME_RANGE.fullmatch(suffix):
                    for clock in re.split("[–〜～]", suffix.strip().removesuffix(" JST")):
                        datetime.strptime(clock.strip(), "%H:%M:%S")
                elif re.fullmatch(r"[T ][0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:[.,][0-9]+)?)?(?:Z|[+-][0-9]{2}:[0-9]{2})?", suffix):
                    if re.search(r"[+-](?:2[4-9]|[3-9][0-9]):|[+-][0-9]{2}:[6-9][0-9]$", suffix):
                        return []
                    datetime.fromisoformat(entry.replace("Z", "+00:00"))
                else:
                    return []
        except ValueError:
            return []
        dates.append(calendar_day.isoformat())
    return dates


def screen_register():
    with REGISTER.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        rows = list(reader)
    ids = {row["変数ID"] for row in rows}
    if len(reader.fieldnames) != 18 or len(rows) != 109 or len(ids) != 109 or "" in ids:
        raise ValueError("Register shape or IDs")
    criteria = json.loads(CRITERIA.read_text())["criteria"]
    records = []
    pass_ids = []
    by_condition = defaultdict(list)
    by_source = defaultdict(set)
    by_route = defaultdict(set)
    contradictions = []
    for row in rows:
        if None in row or None in row.values():
            raise ValueError(f'Malformed row {row["変数ID"]}')
        registered_pass = bool(re.search(r"(?:指定)?7条件(?:品質保証|QA)合格", row["GitHub保存確認"]))
        if registered_pass:
            pass_ids.append(row["変数ID"])
        blanks = [key for key, value in row.items() if not value.strip() or value.strip() == "不明"]
        dates = acquisition_dates(row["取得年月日"])
        presence = [
            not blanks, bool(row["対象期間"].strip()), bool(row["粒度"].strip()),
            "https://" in row["ソースURL"], bool(dates),
            "https://github.com/" in row["GitHub証拠リンク"], bool(row["GitHub保存確認日時（JST）"]),
        ]
        if registered_pass and not all(presence):
            contradictions.append(row["変数ID"])
        if not registered_pass:
            for i, present in enumerate(presence, 1):
                if not present:
                    by_condition[i].append(row["変数ID"])
            for url in URL_PATTERN.findall(row["ソースURL"]):
                by_source[url].add(row["変数ID"])
                parsed = urlsplit(url)
                path = parsed.path.lower()
                if parsed.hostname == "www.e-stat.go.jp" and ("dbview" in path or "database" in path):
                    route = "e-Stat API / database"
                elif "file-download" in path and parsed.hostname == "www.e-stat.go.jp":
                    route = "e-Stat official file"
                else:
                    route = Path(path).suffix.lower().removeprefix(".")
                    if route not in {"csv", "xlsx", "xls", "pdf", "zip", "json"}:
                        route = "catalog or landing page"
                by_route[route].add(row["変数ID"])
        records.append({
            "id": row["変数ID"], "title": row["README変数"],
            "registered_qa": "PASS" if registered_pass else "HOLD",
            "formal_adoption": "HOLD", "empty_or_unknown_columns": blanks,
            "acquisition_date_form": "VALID" if dates else "MISSING_OR_INVALID",
            "acquisition_dates": dates, "acquisition_date_field": row["取得年月日"],
            "acquisition_evidence": "PRIOR_PASS_RECORDED" if registered_pass else "EVIDENCE_REVIEW_REQUIRED",
            "conditions": [
                {"id": i, "criterion": criterion,
                 "state": "MISSING_REGISTER_FIELD" if not present else
                 "PRIOR_PASS_RECORDED" if registered_pass else "EVIDENCE_REVIEW_REQUIRED"}
                for i, (criterion, present) in enumerate(zip(criteria, presence, strict=True), 1)
            ],
            "status": row["取得状況"], "period": row["対象期間"],
            "official_urls": row["ソースURL"], "evidence_links": row["GitHub証拠リンク"],
        })
    reference = json.loads(BASELINE.read_text())
    return {"register_sha256": digest(REGISTER.read_bytes()), "rows": len(rows),
            "pass_count": len(pass_ids), "hold_count": len(rows) - len(pass_ids),
            "matches_r141_pass_ids": set(reference["pass_ids"]) == set(pass_ids),
            "registered_pass_metadata_conflicts": contradictions,
            "hold_ids_by_missing_condition": dict(by_condition),
            "hold_groups_by_source_url": {url: sorted(members) for url, members in sorted(by_source.items())},
            "hold_groups_by_route": {route: sorted(members) for route, members in sorted(by_route.items())},
            "records": records}


def parse_csv(raw):
    for encoding in ("utf-8-sig", "cp932"):
        try:
            return list(csv.reader(io.StringIO(raw.decode(encoding), newline=""), strict=True))
        except UnicodeDecodeError:
            continue
    raise ValueError("CSV encoding")


def inspect_file(path, kind):
    raw = path.read_bytes()
    if kind == "csv":
        return {"rows": len(parse_csv(raw))}
    if kind == "xlsx":
        from openpyxl import load_workbook
        with path.open("rb") as stream:
            book = load_workbook(stream, read_only=True, data_only=True)
            try:
                return {"sheets": {sheet.title: sum(1 for _ in sheet.values) for sheet in book}}
            finally:
                book.close()
    if kind == "pdf":
        output = subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True,
                                capture_output=True, timeout=30).stdout.decode("utf-8")
        return {"text_characters": len(output.strip()), "image_review_required": not output.strip()}
    raise ValueError(f"Unsupported file format {kind}")


def acquire(spec, archive, refresh):
    url = spec["url"]
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in {"www.e-stat.go.jp", "www.mhlw.go.jp"}:
        raise ValueError("Unapproved official source")
    key = digest(url.encode())
    archive.mkdir(parents=True, exist_ok=True)
    with (archive / f".{key}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return acquire_locked(spec, archive, refresh, key, parts)


def acquire_locked(spec, archive, refresh, key, parts):
    url = spec["url"]
    checkpoint = archive / f"{key}.json"
    previous = json.loads(checkpoint.read_text()) if checkpoint.exists() else None
    if previous and not refresh and previous["catalog_revision"] == spec.get("catalog_revision"):
        path = archive / previous["file"]
        if path.is_file() and digest(path.read_bytes()) == previous["sha256"]:
            return previous
    for attempt in range(1, 4):
        try:
            request = Request(url, headers={"User-Agent": "ResearchSourceAudit/1.0"})
            with urlopen(request, timeout=20) as response:
                final = urlsplit(response.url)
                if final.scheme != "https" or final.hostname != parts.hostname:
                    raise ValueError("Unexpected download redirect")
                raw = response.read(16_000_001)
                if not raw or len(raw) > 16_000_000 or "html" in response.headers.get_content_type():
                    raise ValueError("Unexpected download size or media type")
                modified = response.headers.get("Last-Modified")
                etag = response.headers.get("ETag")
            break
        except HTTPError as exc:
            if attempt == 3 or exc.code not in (408, 429, 500, 502, 503, 504):
                raise
            retry_after = exc.headers.get("Retry-After")
            if retry_after:
                if not retry_after.isdecimal() or int(retry_after) > 30:
                    raise
                time.sleep(int(retry_after))
                continue
        except (OSError, TimeoutError):
            if attempt == 3:
                raise
        time.sleep(2 ** attempt)
    checksum = digest(raw)
    filename = f"{checksum}.{spec['kind']}"
    path = archive / filename
    atomic_write(path, raw)
    inspection = inspect_file(path, spec["kind"])
    result = {"url": url, "parameters": dict(parse_qsl(parts.query)),
              "retrieved_at_jst": datetime.now(JST).isoformat(), "file": filename,
              "sha256": checksum, "bytes": len(raw), "last_modified": modified,
              "etag": etag, "catalog_revision": spec.get("catalog_revision"),
              "previous_sha256": previous["sha256"] if previous else None, "inspection": inspection}
    if previous and previous["sha256"] != checksum:
        write_json(archive / f"{key}-{previous['sha256']}.json", previous)
    write_json(checkpoint, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    if args.sources and not args.archive:
        parser.error("--archive is required with --sources")
    report = screen_register()
    if args.sources:
        sources = {spec["url"]: spec for spec in json.loads(args.sources.read_text())}

        def run(spec):
            try:
                return acquire(spec, args.archive, args.refresh)
            except (OSError, ValueError, ImportError, RuntimeError, subprocess.SubprocessError) as exc:
                return {"url": spec["url"], "status": "HOLD", "error": str(exc)}

        with ThreadPoolExecutor(max_workers=2) as pool:
            report["acquisitions"] = list(pool.map(run, sources.values()))
    write_json(args.report, report)


if __name__ == "__main__":
    main()
