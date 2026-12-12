"""Resolve exact e-Stat catalog profiles and log every unresolved legacy candidate."""
import json
import re
from urllib.parse import parse_qs, urlsplit

from source_first_pipeline import ROOT, dump, now, sha


def read(path):
    return json.loads((ROOT / path).read_bytes())


def file_identity(url):
    parsed = urlsplit(url)
    if (parsed.scheme, parsed.netloc, parsed.path) != (
        "https", "www.e-stat.go.jp", "/stat-search/file-download"
    ):
        return None
    query = parse_qs(parsed.query.lstrip("&"), strict_parsing=True)
    file_id, kind = query.get("statInfId", []), query.get("fileKind", [])
    if len(file_id) != 1 or len(kind) != 1 or not re.fullmatch(r"[0-9]{12}", file_id[0]):
        return None
    return file_id[0], kind[0]


def select(matches, profile):
    candidates = [
        match for match in matches
        if match["catalogId"] == profile["catalog_id"]
        and match["resourceTitle"] == profile["title"]
        and match["datasetTitle"] == profile["dataset"]
        and match["format"] == "CSV"
        and file_identity(match["sourceURL"]) == (match["statInfId"], "1")
    ]
    if len(candidates) != 1:
        raise ValueError("catalog match absent or ambiguous")
    return candidates[0]


def scope_check(rows, profile):
    title = profile["title"].split("_", 2)[-1]
    if rows[1][1] != title or rows[15][0] != "所得の種類":
        raise ValueError("source table or axis differs")
    years = {}
    for column, label in enumerate(rows[15][1:], 1):
        match = re.fullmatch(r"([0-9]{4})\(.+\)年", label)
        if not match or int(match[1]) in years:
            raise ValueError("invalid or duplicate reference year")
        years[int(match[1])] = column
    columns = {year: years[year] for year in profile["reference_years"]}
    total = rows[17]
    if (total[0] != "総所得" or "単位：万円" not in rows[16][0]
            or "令和元年の所得" not in rows[13][0]):
        raise ValueError("measure definition or non-survey note differs")
    return {
        "reference_year_cells": {year: {"row": 18, "column": index + 1, "raw": total[index]}
                                 for year, index in columns.items()},
        "item_id": profile["item_id"], "definition": profile["definition"], "geography": profile["geography"],
        "granularity": profile["granularity"], "status": "BOUNDED_SUPPORTING_EVIDENCE",
    }


def prepare():
    catalog_path = "data/requests/r377_estat_catalog.json"
    catalog = read(catalog_path)
    profiles = read("data/requests/r377_source_profiles.json")["profiles"]
    queue = read("data/audits/source_first/r368_acquisition_candidates.json")
    jobs, decisions = [], []
    for profile in profiles:
        try:
            match = select(catalog["response"]["matches"], profile)
            receipt = read(profile["receipt"])
            acquisition = receipt["acquisition"]
            if file_identity(acquisition["sourceURL"]) != (match["statInfId"], "1"):
                raise ValueError("receipt refers to a different official file")
            chunk = receipt["chunks"][0]
            raw = f'data/raw/source_first_trials/estat_{match["statInfId"]}.csv'
            jobs.append({
                "id": profile["job_id"], "format": "csv", "raw": raw,
                "url": acquisition["sourceURL"], "sha256": chunk["originalSha256"],
                "provenance_sha256": chunk["provenanceSha256"], "jpsre_receipt": profile["receipt"],
                "acquired_at_jst": acquisition["retrievedAtJST"], "scope_profile": profile,
                "encoding": profile["encoding"], "expected_rows": profile["expected_rows"],
                "expected_cells": profile["expected_cells"],
            })
            decisions.append({"profile": profile, "match": match, "decision": "QUEUE_BOUNDED_SCOPE"})
        except (KeyError, ValueError) as exc:
            decisions.append({"profile": profile, "decision": "HOLD", "reason": str(exc)})
    legacy = [
        {"url": candidate["url"], "targets": candidate["targets"],
         "decision": "REUSE_CONFIGURED_JOB" if candidate["existing_job_ids"] else "HOLD_SCOPE_UNPROVEN"}
        for candidate in queue["jobs"]
    ]
    dump(ROOT / "data/audits/source_first/r377_scope.json", {
        "recorded_at_jst": now(), "catalog_sha256": sha((ROOT / catalog_path).read_bytes()),
        "catalog_coverage": catalog["response"]["coverage"], "candidates": legacy,
        "profile_decisions": decisions, "generated_jobs": [job["id"] for job in jobs],
        "analysis": "NOT_RUN",
    })
    return jobs
