"""Join the whole unresolved source queue to verified historical acquisition receipts."""
import collections
import json
from urllib.parse import urlsplit

from source_first_pipeline import ROOT, dump, now, sha
from source_first_scope import file_identity


def identity(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.username or parts.password:
        return None
    try:
        estat = file_identity(url)
    except ValueError:
        return None
    return ("estat-file", *estat) if estat else (parts.netloc.lower(), parts.path, parts.query)


def main():
    queue = ROOT / "data/audits/source_first/r368_acquisition_candidates.json"
    index = collections.defaultdict(list)
    for path in sorted((ROOT / "data/audits").glob("*.json")):
        raw = path.read_bytes()
        if b'"official_responses"' not in raw:
            continue
        report = json.loads(raw)
        if not isinstance(report, dict) or not isinstance(report.get("official_responses"), list):
            continue
        for row in report["official_responses"]:
            if not isinstance(row, dict):
                continue
            entry = row.get("archive")
            if not isinstance(entry, dict) or not entry.get("path") or not row.get("url"):
                continue
            key = identity(row["url"])
            source = (ROOT / entry["path"]).resolve()
            if not key or not source.is_relative_to(ROOT / "data/raw") or not source.is_file():
                continue
            expected = entry.get("sha256")
            if expected != row.get("sha256") or sha(source.read_bytes()) != expected:
                continue
            index[key].append({"path": entry["path"], "sha256": expected,
                               "receipt": str(path.relative_to(ROOT)), "receipt_sha256": sha(raw),
                               "items": row.get("ids", [])})
    results = []
    for candidate in json.loads(queue.read_bytes())["jobs"]:
        if candidate["decision"] != "HOLD_SOURCE_SCOPE_CONFIRMATION":
            continue
        found = index.get(identity(candidate["url"]), [])
        item_ids = {target["item"] for target in candidate["targets"]}
        matched = [r for r in found if item_ids.intersection(r["items"])]
        hashes = {r["sha256"] for r in matched}
        state = "HOLD_VERSION_CONFLICT" if len(hashes) > 1 else (
            "REUSE_ORIGINAL_SCOPE_PENDING" if hashes else "HOLD_NO_RECEIPT_MATCH"
        )
        results.append({"url": candidate["url"], "item_ids": sorted(item_ids), "matches": matched, "state": state})
    dump(ROOT / "data/audits/R386_CANDIDATE_REUSE_SCAN.json", {
        "recorded_at_jst": now(), "queue_sha256": sha(queue.read_bytes()), "candidates": results,
        "counts": dict(collections.Counter(row["state"] for row in results)),
        "downloaded": 0, "analysis": "NOT_RUN",
    })


if __name__ == "__main__":
    main()
