"""Evaluate a reviewed full-scope QA record against the actual register and source bytes."""
import json
import re
from datetime import datetime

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


def evaluate(row, item, job, review, checks, proof=None):
    """Promotion requires one reviewed, full-scope record bound to this exact source and output."""
    bound = bool(review and review["item_id"] == item["id"]
                 and review["job_id"] == job["id"]
                 and review["scope_sha256"] == scope_digest(item)
                 and review["source_sha256"] == job.get("source_sha256")
                 and review["output_sha256"] == job.get("output_sha256"))
    reviewed = review if bound else {}
    proof = proof or {}
    counts = proof.get("counts", {})
    coverage = bool(proof.get("required_count") and
                    counts.get("match", 0) + counts.get("mismatch", 0) == proof["required_count"]
                    and all(counts.get(field) == 0 for field in ("missing", "extra", "indeterminate")))
    clean_comparison = (coverage and counts.get("mismatch") == 0
                        and proof.get("extraction_matches") is True)
    return {
        1: bool(row) and all(isinstance(value, str) and value.strip()
                              and not re.search(r"不明|未確認|未確定|未取得|要確認|TBD|UNKNOWN", value, re.I)
                              for key, value in row.items() if key != "備考"),
        2: coverage,
        3: proof.get("headers_match") is True and proof.get("definition_resolved") is True,
        4: proof.get("official") is True,
        5: read_jst(job.get("acquired_at_jst"))
           and (proof.get("acquisition_receipt_verified") is True
                or reviewed.get("acquired_at_jst") == job.get("acquired_at_jst")),
        6: bool(bound and checks.get("review") and checks.get("raw_sha") and checks.get("output_sha")),
        7: job.get("technical") == "PASS" and clean_comparison
           and all(checks.get(key) for key in ("raw_path", "output", "raw_sha", "output_sha")),
    }
