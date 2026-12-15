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
import zipfile
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qsl, unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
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
            "pass_ids_added_since_r141": sorted(set(pass_ids) - set(reference["pass_ids"])),
            "pass_ids_removed_since_r141": sorted(set(reference["pass_ids"]) - set(pass_ids)),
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


SOURCE_PATHS = {
    "www.e-stat.go.jp": ("/dbview", "/stat-search/"),
    "www.mhlw.go.jp": ("/stf/", "/content/", "/toukei/", "/bunya/"),
    "covid19.mhlw.go.jp": ("/public/opendata/", "/extensions/public/"),
    "www.fdma.go.jp": ("/publication/", "/pressrelease/"),
    "www.mext.go.jp": ("/content/", "/component/", "/sports/"),
    "www.caicm.go.jp": ("/citizen/", "/emergency/", "/expert-meeting/", "/news/"),
    "www.cao.go.jp": ("/kodoku_koritsu/", "/minister/"),
    "www8.cao.go.jp": ("/shougai/",), "www5.cao.go.jp": ("/j-j/",),
    "www.cas.go.jp": ("/jp/seisakukaigi/",), "www.kantei.go.jp": ("/jp/singi/",),
    "www.caa.go.jp": ("/policies/",), "www.stat.go.jp": ("/data/", "/info/"),
    "www.chusho.meti.go.jp": ("/koukai/chousa/", "/pamflet/hakusyo/"),
    "www.mlit.go.jp": ("/hakusyo/",), "www.nier.go.jp": ("/04_kenkyu_annai/", "/23chousakekkahoukoku/"),
    "www.niid.go.jp": ("/niid/images/cepr/",), "id-info.jihs.go.jp": ("/surveillance/",),
    "www.bunka.go.jp": ("/seisaku/",), "www.jil.go.jp": ("/press/documents/",),
    "www.ipss.go.jp": ("/syoushika/bunken/",), "ipss.repo.nii.ac.jp": ("/record/",),
    "report.jbaudit.go.jp": ("/org/",), "hakusyo1.moj.go.jp": ("/jp/",),
    "www.bousai.metro.tokyo.lg.jp": ("/1009757/",),
    "www.sangyo-rodo.metro.tokyo.lg.jp": ("/information/topics/",),
    "www.spt.metro.tokyo.lg.jp": ("/seisakukikaku/",),
    "ganjoho.jp": ("/public/qa_links/report/",), "www.who.int": ("/data/",),
    "pmc.ncbi.nlm.nih.gov": ("/articles/",), "pubmed.ncbi.nlm.nih.gov": ("/34715458/",),
    "www.jstage.jst.go.jp": ("/article/",), "ndownloader.figshare.com": ("/files/",),
    "doi.org": ("/10.",), "academic.oup.com": ("/fampra/article/",),
    "jamanetwork.com": ("/journals/",), "cegh.net": ("/article/",),
    "www.fujipress.jp": ("/jdr/",), "square.umin.ac.jp": ("/biomedicalethics/",),
    "www.tsr-net.co.jp": ("/news/status/detail/",), "www.med.or.jp": ("/dl-med/",),
    "www.nurse.or.jp": ("/nursing/home/publication/",),
    "onlinelibrary.wiley.com": ("/doi/10.1002/ams2.584", "/doi/10.1002/jja2.12603"),
    "link.springer.com": ("/10.1007/s11150-024-09715-8", "/10.1186/s12910-026-01442-2",
                          "/article/10.1007/s11150-024-09715-8", "/article/10.1186/s12910-026-01442-2"),
    "www.cambridge.org": ("/core/product/identifier/S0950268826102234/type/journal_article",),
    "bmjpaedsopen.bmj.com": ("/lookup/doi/10.1136/bmjpo-2025-003832",),
    "journals.sagepub.com": ("/doi/10.1177/03000605221097375",),
    "dx.plos.org": ("/10.1371/journal.pone.0252468",),
    "journals.plos.org": ("/plosone/article",),
    "www.ssph-journal.org": ("/articles/10.3389/ijph.2024.1607639/full",),
    "figshare.com": ("/articles/dataset/Japan_s_Voluntary_Lockdown/14658618/1",),
    "www.gender.go.jp": ("/policy/no_violence/e-vaw/",), "www.cfa.go.jp": ("/assets/contents/",),
}
MAX_FILE = 16_000_000


def allowed_url(url):
    parts = urlsplit(url)
    path = unquote(parts.path)
    if (parts.scheme != "https" or parts.netloc != parts.hostname or parts.fragment
            or any(ord(c) <= 32 for c in path) or any(c in path for c in "%\\")
            or any(segment in {".", ".."} for segment in path.split("/"))):
        return False
    return any(path.startswith(prefix) if prefix.endswith(("/", ".")) else path == prefix
               for prefix in SOURCE_PATHS.get(parts.hostname, ()))


class OfficialRedirect(HTTPRedirectHandler):
    max_redirections = 4
    max_repeats = 2

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed_url(newurl):
            raise ValueError("REDIRECT_TARGET_NOT_ALLOWLISTED")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def zip_inventory(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = archive.infolist()
        if (len(members) > 2000 or sum(m.file_size for m in members) > 64_000_000
                or any(m.flag_bits & 1 for m in members)):
            raise ValueError("ARCHIVE_MEMBER_LIMIT_OR_ENCRYPTION")
        for m in members:
            name = m.filename.replace(chr(92), "/")
            if name.startswith("/") or ".." in name.split("/") or ":" in name:
                raise ValueError("UNSAFE_ARCHIVE_MEMBER_PATH")
        return {m.filename for m in members}


def detect_format(raw, media_type):
    head = raw[:2048].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    if raw.startswith(b"%PDF-"):
        return "pdf"
    if raw.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        return "xls"
    if raw.startswith(b"PK"):
        names = zip_inventory(raw)
        return "xlsx" if "xl/workbook.xml" in names else "zip"
    if "html" in media_type or head.startswith((b"<!doctype html", b"<html", b"<head")):
        return "html"
    if head.startswith((b"{", b"[")):
        return "json"
    if b"," in head:
        return "csv"
    raise ValueError("UNRECOGNIZED_RESPONSE_FORMAT")


def inspect_file(path, kind):
    raw = path.read_bytes()
    if kind == "csv":
        rows = parse_csv(raw)
        if not rows or max(map(len, rows)) < 2:
            raise ValueError("CSV_HAS_NO_TABULAR_FIELDS")
        return {"rows": len(rows)}
    if kind == "html":
        from lxml import html
        page = html.fromstring(raw)
        return {"title": " ".join(page.xpath("//title/text()"))[:250],
                "links": len(page.xpath("//a[@href]")), "tables": len(page.xpath("//table"))}
    if kind == "json":
        value = json.loads(raw)
        return {"root": type(value).__name__, "entries": len(value) if isinstance(value, (dict, list)) else None}
    if kind == "zip":
        return {"members": len(zip_inventory(raw))}
    if kind == "xlsx":
        from openpyxl import load_workbook
        zip_inventory(raw)
        book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            return {"sheets": {sheet.title: sheet.max_row for sheet in book}}
        finally:
            book.close()
    if kind == "xls":
        import xlrd
        book = xlrd.open_workbook(file_contents=raw, on_demand=True)
        try:
            return {"sheets": {sheet.name: sheet.nrows for sheet in book.sheets()}}
        finally:
            book.release_resources()
    if kind == "pdf":
        output = subprocess.run(["pdfinfo", str(path)], check=True, capture_output=True, timeout=15).stdout
        pages = re.search(rb"(?m)^Pages:\s+(\d+)", output)
        if not pages:
            raise ValueError("PDF_PAGE_COUNT_UNAVAILABLE")
        return {"pages": int(pages.group(1)), "coordinate_review_required": True}
    raise ValueError(f"Unsupported file format {kind}")


def acquire(spec, archive, refresh):
    url = spec["url"]
    if not allowed_url(url):
        raise ValueError("SOURCE_NOT_ALLOWLISTED")
    key = digest(url.encode())
    archive.mkdir(parents=True, exist_ok=True)
    with (archive / f".{key}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return acquire_locked(spec, archive, refresh, key)


def acquire_locked(spec, archive, refresh, key):
    url = spec["url"]
    checkpoint = archive / f"{key}.json"
    previous = json.loads(checkpoint.read_text()) if checkpoint.exists() else None
    if previous and not refresh and previous["catalog_revision"] == spec.get("catalog_revision"):
        path = archive / previous["file"]
        if (path.is_file() and digest(path.read_bytes()) == previous["sha256"]
                and spec["kind"] in ("auto", previous.get("kind", path.suffix[1:]))):
            return previous
    for attempt in range(1, 4):
        try:
            request = Request(url, headers={"User-Agent": "ResearchSourceAudit/1.0"})
            deadline = time.monotonic() + 22
            with build_opener(OfficialRedirect()).open(request, timeout=10) as response:
                final = response.url
                media_type = response.headers.get_content_type()
                length = response.headers.get("Content-Length")
                if length and int(length) > MAX_FILE:
                    raise ValueError("RESPONSE_SIZE_LIMIT")
                payload = bytearray()
                while len(payload) <= MAX_FILE:
                    if time.monotonic() > deadline:
                        raise TimeoutError("RESPONSE_DEADLINE")
                    chunk = response.read1(min(65536, MAX_FILE + 1 - len(payload)))
                    if not chunk:
                        break
                    payload.extend(chunk)
                if not payload or len(payload) > MAX_FILE:
                    raise ValueError("EMPTY_RESPONSE_OR_SIZE_LIMIT")
                raw = bytes(payload)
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
    kind = detect_format(raw, media_type)
    if spec["kind"] not in ("auto", kind):
        raise ValueError(f"EXPECTED_{spec['kind']}_GOT_{kind}")
    filename = f"{checksum}.{kind}"
    path = archive / filename
    atomic_write(path, raw)
    inspection = inspect_file(path, kind)
    result = {"url": url, "parameters": dict(parse_qsl(urlsplit(url).query)),
              "retrieved_at_jst": datetime.now(JST).isoformat(), "file": filename,
              "sha256": checksum, "bytes": len(raw), "kind": kind, "final_url": final, "last_modified": modified,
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
            except (OSError, ValueError, ImportError, RuntimeError, subprocess.SubprocessError,
                    zipfile.BadZipFile, csv.Error) as exc:
                return {"url": spec["url"], "status": "HOLD", "checked_at_jst": datetime.now(JST).isoformat(), "error": str(exc)}

        with ThreadPoolExecutor(max_workers=2) as pool:
            report["acquisitions"] = list(pool.map(run, sources.values()))
    write_json(args.report, report)


if __name__ == "__main__":
    main()
