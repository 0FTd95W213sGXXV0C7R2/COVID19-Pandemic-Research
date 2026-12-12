"""Evaluate a reviewed full-scope QA record against the actual register and source bytes."""
import json
import re
from datetime import datetime
from urllib.parse import urlsplit

from source_first_pipeline import sha

IDS = set(range(1, 8))


def read_jst(value):
    try:
        return datetime.fromisoformat(value).strftime("%z") == "+0900"
    except (TypeError, ValueError):
        return False


def scope_digest(item):
    scope = {key: item.get(key) for key in ("required_scope", "period", "granularity")}
    return sha(json.dumps(scope, ensure_ascii=False, sort_keys=True).encode())


def evaluate(row, item, job, review, checks):
    """Promotion requires one reviewed, full-scope record bound to this exact source and output."""
    bound = bool(review and review["item_id"] == item["id"]
                 and review["job_id"] == job["id"]
                 and review["scope_sha256"] == scope_digest(item)
                 and review["source_sha256"] == job.get("source_sha256")
                 and review["output_sha256"] == job.get("output_sha256"))
    reviewed = review if bound else {}
    url = urlsplit(job.get("source_url") or "")
    required, observed = reviewed.get("required_coordinates"), reviewed.get("verified_coordinates")
    dimensions = {"period", "region", "population", "classification", "unit", "definition", "version"}
    axes = reviewed.get("verified_axes", {})
    expected_axes = reviewed.get("required_axes", {})
    return {
        1: bool(row) and all(isinstance(value, str) and value.strip()
                              and not re.search(r"不明|未確認|未確定|未取得|要確認|TBD|UNKNOWN", value, re.I)
                              for key, value in row.items() if key != "備考"),
        2: bool(required) and isinstance(required, list) and isinstance(observed, list)
           and len(set(required)) == len(required) == len(observed) == len(set(observed))
           and set(required) == set(observed),
        3: set(axes) == set(expected_axes) == dimensions and axes == expected_axes
           and all(axes.values()),
        4: url.scheme == "https" and bool(url.hostname) and not url.username
           and reviewed.get("official_url") == job.get("source_url"),
        5: read_jst(job.get("acquired_at_jst"))
           and reviewed.get("acquired_at_jst") == job.get("acquired_at_jst"),
        6: bool(bound and checks.get("review") and checks.get("raw_sha") and checks.get("output_sha")),
        7: job.get("technical") == "PASS" and bool(reviewed.get("independent_comparison") is True)
           and all(checks.get(key) for key in ("raw_path", "output", "raw_sha", "output_sha")),
    }
