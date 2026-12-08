"""Offline, reproducible audit of the R173–R191 evidence snapshots."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from acquisition_qa import AUDITS, JST, REGISTER, ROOT, digest, write_json
from recompute_qa import evaluate, evidence_bytes
from resume_estat import validate_row

API_BATCH = re.compile(r"R18[2-8]_(?:ESTAT_DATA_BATCH\d(?:_CONTINUATION)?|ESTAT_(?:HOSPITAL|SCREENING)_DATA|TARGETED_ESTAT_DATA)\.json")
SOURCE_ROOT = AUDITS.relative_to(ROOT)


def read(path):
    return json.loads(evidence_bytes(str(path)))


def walk(value):
    if isinstance(value, dict):
        yield value
        for key, child in value.items():
            if key == "text" and isinstance(child, str) and child.lstrip().startswith(("{", "[")):
                try:
                    child = json.loads(child)
                except ValueError:
                    continue
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def coordinate(row):
    return tuple(sorted((k, str(v)) for k, v in row.items() if k.startswith("@") and k != "@unit"))


def numeric(value):
    try:
        return bool(value is not None and Decimal(str(value).strip()).is_finite())
    except InvalidOperation:
        return False


def canonical(url):
    p = urlsplit(url)
    return p.hostname, p.path.rstrip("/"), tuple(sorted(parse_qsl(p.query)))


def file_id(url):
    p = urlsplit(url)
    if p.hostname != "www.e-stat.go.jp":
        return None
    return next((v for k, v in parse_qsl(p.query) if k.lower().replace("_", "") == "statinfid"), None)


def number(obj, label):
    return int(obj.get(label) or 0)


def api_audit(documents):
    pages, errors, groups = [], [], defaultdict(list)
    exact, base_values, structural = Counter(), defaultdict(set), defaultdict(set)
    source_markers = Counter()
    missing_axes = 0
    filter_violations = Counter()
    for path, doc in documents.items():
        if not API_BATCH.fullmatch(Path(path).name):
            continue
        for envelope in walk(doc):
            body = envelope.get("data")
            if not isinstance(body, dict) or "GET_STATS_DATA" not in body:
                continue
            upstream = envelope["data"]["GET_STATS_DATA"]
            stats = upstream.get("STATISTICAL_DATA", {})
            prov = envelope.get("provenance", {})
            params = prov.get("parameters", {})
            info = stats.get("RESULT_INF") or {}
            table = stats.get("TABLE_INF") or {}
            table_id = str(table.get("@id") or params.get("statsDataId") or "")
            status = upstream.get("RESULT", {}).get("STATUS")
            if str(status) != "0":
                errors.append({"path": path, "table_id": table_id, "status": status})
                continue
            data = stats.get("DATA_INF") or {}
            rows = data.get("VALUE", [])
            rows = rows if isinstance(rows, list) else [rows]
            scope = tuple(sorted((k, str(v)) for k, v in params.items()
                                 if k not in {"statsDataId", "startPosition", "limit", "metaGetFlg", "annotationGetFlg"}))
            version = str(table.get("UPDATED_DATE") or "UNKNOWN")
            start, stop, total = [number(info, k) for k in ("FROM_NUMBER", "TO_NUMBER", "TOTAL_NUMBER")]
            next_key = number(info, "NEXT_KEY") or number(prov.get("pagination") or {}, "NEXT_KEY")
            bounds_ok = (1 <= start <= stop <= total and stop-start+1 == len(rows)
                         and (not params.get("startPosition") or start == int(params["startPosition"]))
                         and (stop == total and not next_key or stop < total and next_key == stop+1))
            binding_ok = (upstream.get("PARAMETER", {}).get("STATS_DATA_ID", table_id) == table_id
                          and str(params.get("statsDataId", table_id)) == table_id)
            page_keys = Counter()
            page_markers = Counter()
            for row in rows:
                try:
                    validate_row(row, dict(scope))
                except ValueError as exc:
                    filter_violations[str(exc)] += 1
                    bounds_ok = False
                coord = coordinate(row)
                value = row.get("$")
                unit = row.get("@unit")
                if not coord or "@time" not in row or "$" not in row:
                    missing_axes += 1
                if not numeric(value):
                    page_markers[str(value) if value is not None else "<absent>"] += 1
                key = (table_id, version, coord, unit)
                exact[key] += 1
                page_keys[(coord, unit)] += 1
                base_values[(table_id, coord)].add((version, unit, str(value)))
                structural[coord].add(table_id)
            source_markers.update(page_markers)
            page = {"path": path, "table": table_id, "scope": dict(scope), "vintage": version,
                    "rows": len(rows), "numeric": len(rows)-sum(page_markers.values()),
                    "markers": dict(page_markers), "within_page_duplicate_extra_rows": sum(n-1 for n in page_keys.values()),
                    "from": start, "to": stop, "total": total, "next": next_key or None,
                    "bounds_verified": bounds_ok, "table_binding_verified": binding_ok,
                    "acquired_at_jst": prov.get("retrievedAtJST"), "response_sha256": prov.get("apiResponseSha256"),
                    "notes": data.get("NOTE", []), "all_filters": params}
            pages.append(page)
            groups[(table_id, version, scope)].append((page, set(page_keys)))
    result = []
    for (table_id, version, scope), values in groups.items():
        all_pages = [p for p, _ in values]
        totals = {p["total"] for p in all_pages}
        total = next(iter(totals)) if len(totals) == 1 else None
        ranges = sorted({(p["from"], p["to"]) for p in all_pages if p["bounds_verified"]})
        end = overlap = 0
        gaps = []
        for start, stop in ranges:
            if start > end+1:
                gaps.append([end+1,start-1])
            overlap += max(0, min(stop,end)-start+1)
            end = max(end,stop)
        if total and end < total:
            gaps.append([end+1,total])
        distinct = set().union(*(keys for _, keys in values))
        stored = sum(p["rows"] for p in all_pages)
        result.append({"table": table_id, "vintage": version, "scope": dict(scope), "expected_total": total,
                       "stored_rows": stored, "distinct_coordinates": len(distinct),
                       "duplicate_rows": stored-len(distinct), "ranges": ranges, "gaps": gaps, "position_overlap": overlap,
                       "pagination_complete": bool(total and not gaps and not overlap and len(distinct)==total
                           and all(p["bounds_verified"] and p["table_binding_verified"] for p in all_pages)),
                       "page_sources": sorted({p["path"] for p in all_pages})})
    conflicts = [{"table": k[0], "coordinates": dict(k[1]), "vintages_units_values": sorted(v, key=str)}
                 for k,v in base_values.items() if len({(u,x) for _,u,x in v})>1]
    return {"pages": pages, "failed_responses": errors, "slices": result, "tables": sorted({p["table"] for p in pages}),
            "rows": sum(p["rows"] for p in pages), "numeric_rows": sum(p["numeric"] for p in pages),
            "markers": dict(source_markers), "coordinate_schema_exceptions": missing_axes, "filter_violations": dict(filter_violations),
            "same_table_vintage_repeat_rows": sum(n-1 for n in exact.values()),
            "same_table_value_or_unit_conflicts": conflicts,
            "cross_table_structural_coordinate_candidates": sum(len(ts)>1 for ts in structural.values()),
            "cross_table_warning": "同形コードの候補数。コード定義の対応が未確定のため同じ実測値として扱わない。"}


def original_audit(documents, register, source_queue, tree):
    owners, by_file = defaultdict(set), defaultdict(set)
    for group in source_queue["groups"]:
        for url, entries in group["sources"].items():
            for entry in entries:
                owners[canonical(url)].add(entry["id"])
    for row in register:
        for url in re.findall(r"https://[^；\s]+", row["ソースURL"]):
            owners[canonical(url)].add(row["変数ID"])
            if file_id(url):
                by_file[file_id(url)].add(row["変数ID"])
    refs = defaultdict(list)
    index_records = {}
    for path, doc in documents.items():
        for entry in walk(doc):
            if entry.get("sourceUrl") and entry.get("originalSha256") and entry.get("acquiredAt"):
                index_records[(canonical(entry["sourceUrl"]), entry["originalSha256"])] = entry
            if (entry.get("state") == "ORIGINAL_AND_PROVENANCE_READBACK_VERIFIED"
                    or entry.get("originalReadbackState") == "ORIGINAL_AND_PROVENANCE_READBACK_VERIFIED"):
                sha = entry.get("originalSha256") or entry.get("sha")
                url = entry.get("sourceUrl") or entry.get("url")
                prov = entry.get("provenance")
                if isinstance(prov, str):
                    prov = {}
                prov = prov or {}
                url = prov.get("sourceURL") or url
                if sha and url and re.fullmatch(r"[0-9a-f]{64}", sha):
                    refs[(url, sha)].append((path, entry, prov))
    basename = defaultdict(set)
    for path in tree:
        if "/raw/" in path:
            basename[Path(path).name].add(path)
            basename[Path(path).stem].add(path)
    # Previous rounds stored some originals under semantic names instead of download names.
    aliases = defaultdict(set)
    cache_manifest = read(SOURCE_ROOT / "ACQUISITION_CACHE_INDEX_R147_20261208.json")
    for record in cache_manifest["sources"]:
        if record.get("github_path") in tree:
            aliases[record["sha256"]].add(record["github_path"])
    for path in tree:
        if re.search(r"/(?:G4_201[78]|new_admissions_20(?:17|18|19|20))\.csv$", path):
            aliases[digest(evidence_bytes(path))].add(path)
    for path in (ROOT / "data/raw/research/r192").glob("*.pdf"):
        aliases[path.stem].add(str(path.relative_to(ROOT)))
    cached_hashes = {}
    results = []
    for (url, sha), evidence in sorted(refs.items()):
        details = max((pv for _,_,pv in evidence),key=len)
        indexed = index_records.get((canonical(url), sha), {})
        retrieved = details.get("retrievedAtJST") or indexed.get("acquiredAt")
        if retrieved:
            retrieved = datetime.fromisoformat(retrieved.replace("Z","+00:00")).astimezone(JST).isoformat()
        ident = file_id(url)
        provider = "e-stat" if urlsplit(url).hostname == "www.e-stat.go.jp" else "MHLW" if urlsplit(url).hostname.endswith("mhlw.go.jp") else "other"
        matches = owners[canonical(url)] | (by_file[ident] if ident else set())
        paths = aliases[sha] | basename[sha] | basename[details.get("fileName") or indexed.get("fileName","")] | basename[Path(urlsplit(url).path).name]
        valid = []
        for path in sorted(paths):
            if path not in cached_hashes:
                cached_hashes[path] = digest(evidence_bytes(path))
            if cached_hashes[path] == sha:
                valid.append(path)
        declared_format = (details.get("structure") or {}).get("format") or indexed.get("format")
        inferred_format = next((Path(p).suffix[1:] for p in valid if Path(p).suffix), None)
        results.append({"url": url, "file_id": ident, "provider": provider, "sha256": sha,
                        "format": declared_format or inferred_format, "format_from_local_filename_only": bool(inferred_format and not declared_format),
                        "acquired_at_jst": retrieved,
                        "provenance_sha256": [x for x in sorted({r.get("provenanceSha256") or (r.get("provenance") if isinstance(r.get("provenance"),str) else "") for _,r,_ in evidence}) if x],
                        "evidence_paths": sorted({p for p,_,_ in evidence}), "local_sha256_verified": valid,
                        "variable_ids": sorted(matches), "archive_receipt_only": not valid,
                        "numeric_extraction_verified_by_this_receipt": False})
    # Owner-index summaries can repeat the same original under URL parameter order or fragments.
    dedup = {}
    for row in results:
        key = (canonical(row["url"]), row["sha256"])
        if key not in dedup:
            dedup[key] = row
            continue
        current = dedup[key]
        for field in ("evidence_paths","local_sha256_verified","variable_ids","provenance_sha256"):
            current[field] = sorted(set(current[field] + row[field]))
        current["archive_receipt_only"] = not current["local_sha256_verified"]
        for field in ("format","acquired_at_jst"):
            current[field] = current[field] or row[field]
    return list(dedup.values())


def rebind(entry, hashes):
    for path, expected in entry.get("evidence_git_blob_sha", {}).items():
        sha256, git_sha = hashes(path)
        if git_sha == expected:
            entry.setdefault("evidence", {})[path] = sha256
    evidence = entry.get("evidence") or {}
    legacy = entry.get("evidence_git_blob_sha", {})
    return bool(evidence) and all(hashes(p)[0] == sha for p,sha in evidence.items()) and all(
        hashes(p)[1] == sha for p,sha in legacy.items())


def run(output, baseline):
    timestamp = datetime.now(JST).isoformat()
    tree = subprocess.check_output(["git","ls-tree","-r","--name-only",baseline], cwd=ROOT, text=True).splitlines()
    paths = sorted(p for p in tree if p.startswith("data/audits/") and
                   re.search(r"R(?:17[3-9]|18\d|19[01])(?:_|\.)", Path(p).name) and p.endswith(".json"))
    documents = {p: read(p) for p in paths}
    sha_cache = {}

    def hashes(path):
        if path not in sha_cache:
            try:
                raw = evidence_bytes(path)
                sha_cache[path] = (digest(raw), hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest())
            except (OSError, ValueError, subprocess.SubprocessError):
                sha_cache[path] = (None, None)
        return sha_cache[path]

    series = documents[str(SOURCE_ROOT / "SERIES_QA_R173_20261208.json")]
    conditions = documents[str(SOURCE_ROOT / "CONDITION_EVIDENCE_R173_20261208.json")]
    queue = documents[str(SOURCE_ROOT / "SOURCE_FIRST_ACQUISITION_QUEUE_R174_20261208.json")]
    with REGISTER.open(encoding="utf-8-sig", newline="") as stream:
        register = list(csv.DictReader(stream))
    ids = {row["変数ID"] for row in register}
    if len(register) != 109 or ids != set(conditions) or ids != {r["id"] for r in series["items"]}:
        raise ValueError("109-item ledger keys disagree")
    audited_api = api_audit(documents)
    table_items = defaultdict(set)
    for group in queue["groups"]:
        for url, bindings in group["sources"].items():
            parsed = urlsplit(url)
            if parsed.hostname != "www.e-stat.go.jp":
                continue
            query = dict(parse_qsl(parsed.query))
            ident = query.get("sid") or query.get("statdisp_id")
            if ident:
                table_items[str(ident)].update(x["id"] for x in bindings)
    for row in audited_api["slices"]:
        row["registered_variable_candidates"] = sorted(table_items[row["table"]])
    originals = original_audit(documents, register, queue, tree)

    discrepancies = []
    for item, review in conditions.items():
        for condition, gate in review["conditions"].items():
            verified = rebind(gate, hashes)
            if gate["status"] == "PASS" and not verified:
                gate.update(status="HOLD",reason="R192: 証拠ファイルの実体又はピン留めハッシュを検証できない。")
                discrepancies.append({"type":"item_evidence_not_verified","id":item,"condition":condition})
            gate["register_compared_at_jst"] = timestamp
    item_qa = evaluate(register, conditions)
    states = {r["id"]:r for r in item_qa["records"]}
    for item in series["items"]:
        review = states[item["id"]]
        item.update(variable_acquisition_qa=review["acquisition_qa"], formal_adoption="HOLD",
                    register_compared_at_jst=timestamp)
        for row in item["series"]:
            proxy = {"evidence":row.get("evidence_sha256",{}), "evidence_git_blob_sha":row.get("evidence_git_blob_sha",{})}
            if rebind(proxy, hashes):
                row["evidence_sha256"] = proxy["evidence"]
                row["r192_binding_verified"] = True
            else:
                row["r192_binding_verified"] = False
                if row["series_qa"] == "PASS":
                    row["series_qa"] = "HOLD"
                    discrepancies.append({"type":"series_evidence_not_verified","id":item["id"],"series_id":row["series_id"]})
    series.update(recorded_at_jst=timestamp, baseline_commit=baseline)
    by_item = defaultdict(list)
    for original in originals:
        for item in original["variable_ids"]:
            by_item[item].append({"url": original["url"],"sha256": original["sha256"],"format": original["format"],
                                  "acquired_at_jst": original["acquired_at_jst"],"archive_only": original["archive_receipt_only"]})
    crosswalk = []
    for row in register:
        item = row["変数ID"]
        crosswalk.append({"id":item, "registered_acquisition_date":row["取得年月日"],
                          "register_compared_at_jst":timestamp,"registered_urls": row["ソースURL"],
                          "original_bindings":by_item[item], "api_table_candidates":sorted(code for code, members in table_items.items() if item in members and code in audited_api["tables"]),"item_qa": states[item]["acquisition_qa"],
                          "formal_adoption":"HOLD"})
    originals_counts = Counter(x["provider"] for x in originals)
    summary = {"items":len(register), "item_pass":item_qa["pass_count"], "item_hold":109-item_qa["pass_count"],
               "series_pass":sum(r["series_qa"]=="PASS" for i in series["items"] for r in i["series"]),
               "api_table_count":len(audited_api["tables"]), "api_rows":audited_api["rows"],
               "api_numeric_rows":audited_api["numeric_rows"], "original_receipts":len(originals),
               "originals_by_provider":dict(originals_counts),
               "originals_locally_rehashed":sum(bool(r["local_sha256_verified"]) for r in originals),
               "documents_checked":len(paths)}
    for key, expected in {"items":109,"item_pass":15,"series_pass":41,"api_table_count":38,
                          "api_rows":34088,"original_receipts":29}.items():
        if summary[key] != expected:
            discrepancies.append({"type":"baseline_difference","field":key,"expected":expected,"actual":summary[key]})
    for page in audited_api["pages"]:
        if not page["bounds_verified"] or not page["table_binding_verified"]:
            discrepancies.append({"type":"page_binding_or_bounds","page":page})
    for pair in audited_api["same_table_value_or_unit_conflicts"]:
        discrepancies.append({"type":"same_table_value_or_unit_conflict",**pair})
    for original in originals:
        if original["archive_receipt_only"]:
            discrepancies.append({"type":"original_bytes_not_available_locally","url":original["url"],
                                  "sha256":original["sha256"],"evidence_paths":original["evidence_paths"]})
    pending = [{"table":x["table"],"vintage":x["vintage"],"parameters":x["scope"],
                "expected_total":x["expected_total"],"page_sources":x["page_sources"],"variable_candidates":x["registered_variable_candidates"],
                "missing_position_ranges":x["gaps"],
                "resume_start_position":x["gaps"][0][0] if x["gaps"] else None,
                "status":"REVIEW_REQUIRED" if not x["gaps"] else "PARTIAL"}
               for x in audited_api["slices"] if not x["pagination_complete"]]
    remaining_groups = []
    for group in queue["groups"]:
        sources = {}
        for url, entries in group["sources"].items():
            linked = sorted({e["id"] for e in entries if states[e["id"]]["acquisition_qa"] == "HOLD"})
            if linked:
                sources[url] = linked
        if sources:
            remaining_groups.append({"provider_key":group["provider_key"],"sources":sources})
    products = {
        "R192_INDEPENDENT_AUDIT.json":{"summary":summary,"input_sha256":{p:hashes(p)[0] for p in paths},
                                       "register_sha256":hashes(str(REGISTER.relative_to(ROOT)))[0],"api":audited_api},
        "R192_DISCREPANCIES.json":{"items":discrepancies},
        "CROSS_ACQUISITION_REGISTER_R192_20261208.json":{"items":crosswalk,"originals":originals},
        "SERIES_QA_R192_20261208.json":series,
        "CONDITION_EVIDENCE_R192_20261208.json":conditions,
        "REGISTER_QA_R192_20261208.json":item_qa,
        "R192_REMAINING_SOURCE_QUEUE.json":{"groups":remaining_groups,"api_pending":pending,"unmapped_api_tables":[code for code in audited_api["tables"] if not table_items[code]],
             "originals_receipt_only":[r for r in originals if r["archive_receipt_only"]],
             "unmapped_originals":[r for r in originals if not r["variable_ids"]],
             "cross_table_overlap_review":{"count":audited_api["cross_table_structural_coordinate_candidates"],"action":"対応する分類名、定義、単位、公表版を比較する。コード一致だけで統合しない。"},
             "items":[{"id":r["id"],"conditions":[c for c in r["conditions"] if c["decision"]=="HOLD"]}
                      for r in item_qa["records"] if r["acquisition_qa"]=="HOLD"]},
    }
    for path, product in products.items():
        if path.startswith("CONDITION_EVIDENCE"):
            write_json(output/path, product)
        else:
            write_json(output/path,{"recorded_at_jst":timestamp,"baseline_commit":baseline,**product})
    print(json.dumps(summary,ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--baseline",default="6385a2f2632778b306726d3e09073f7e4553e1d9")
    args = parser.parse_args()
    run(args.output,args.baseline)
