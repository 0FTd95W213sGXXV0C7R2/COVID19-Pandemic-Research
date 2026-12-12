"""Evaluate full research QA and prepare reviewable, pinned register updates."""
import csv
import io
import json
import os
import re
import subprocess

from source_first_c05_4_proof import build
from source_first_evidence_r360 import PREFIX, verify
from source_first_full_qa import evaluate
from source_first_pipeline import ROOT, dump, now, sha

REGISTER = "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
LEDGER = "data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
AUDITS = "data/audits/source_first"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def pin(revision, path, digest):
    if not path or not digest:
        return None
    commit = git("log", "-1", "--format=%H", revision, "--", path).decode().strip()
    if not commit:
        return None
    url = "https://github.com" + PREFIX + commit + "/" + path
    if verify(url, digest)["status"] != "VERIFIED_BYTES":
        return None
    return {"url": url, "commit": commit, "sha256": digest, "path": path}


def main():
    revision = os.environ["SOURCE_FIRST_EXTRACT_REV"]
    register_bytes = (ROOT / REGISTER).read_bytes()
    ledger_bytes = (ROOT / LEDGER).read_bytes()
    ledger = json.loads(ledger_bytes)
    rows = {r["変数ID"]: r for r in csv.DictReader(io.StringIO(register_bytes.decode("utf-8-sig")))}
    items = {item["id"]: item for item in ledger["items"]}
    assert len(rows) == len(items) == 109 and rows.keys() == items.keys()
    batch = json.loads(git("show", f"{revision}:{AUDITS}/batch.json"))
    mapping = json.loads((ROOT / "data/requests/r351_item_mapping.json").read_bytes())
    config = ROOT / "data/requests/source_first_full_reviews.json"
    reviews = json.loads(config.read_bytes()) if config.is_file() else {}
    results, proposals = [], []
    for job in batch["results"]:
        scope = job.get("bounded_scope")
        mapped = mapping.get(job["id"])
        item_id = scope["item_id"] if scope else (
            mapped["id"] if mapped and mapped["source_sha256"] == job.get("source_sha256")
            and mapped["source_url"] == job.get("source_url") else None
        )
        raw = pin(revision, job.get("raw_path"), job.get("source_sha256"))
        output = pin(revision, job.get("output"), job.get("output_sha256"))
        review_ref = reviews.get(job["id"])
        review = None
        if review_ref and verify(review_ref["url"], review_ref["sha256"])["status"] == "VERIFIED_BYTES":
            commit, path = review_ref["url"].split(PREFIX, 1)[1].split("/", 1)
            if subprocess.run(["git", "merge-base", "--is-ancestor", commit, revision],
                              cwd=ROOT, check=False).returncode == 0:
                candidate_review = json.loads(git("show", f"{commit}:{path}"))
                evidence_commit = candidate_review.get("evidence_commit")
                components = candidate_review.get("evidence_sha256", {})
                if evidence_commit and components and re.fullmatch(r"[0-9a-f]{40}", evidence_commit):
                    if subprocess.run(["git", "merge-base", "--is-ancestor", evidence_commit, revision],
                                      cwd=ROOT, check=False).returncode == 0 and all(
                        verify("https://github.com" + PREFIX + evidence_commit + "/" + name, digest)["status"]
                        == "VERIFIED_BYTES" for name, digest in components.items()
                    ):
                        review = candidate_review
        checks = {"raw_path": bool(raw), "raw_sha": bool(raw), "output": bool(output),
                  "output_sha": bool(output), "review": review is not None}
        if review and item_id is None:
            item_id = review["item_id"]
        proof = None
        if job["id"] == "r383_c05_4_income" and raw and output:
            detail = next(j for j in batch["results"] if j["id"] == "r383_c05_4_catalog")
            if detail["technical"] == "PASS":
                proof = build(items["C05-4"], job, detail, lambda path: git("show", f"{revision}:{path}"))
                item_id = "C05-4"
                dump(ROOT / AUDITS / "r383_c05_4_full_range.json", {
                    **proof, "revision": revision, "recorded_at_jst": now(), "analysis": "NOT_RUN",
                })
        conditions = {i: False for i in range(1, 8)}
        if item_id in items:
            conditions = evaluate(rows[item_id], items[item_id], job, review, checks, proof)
        decision = "PASS" if all(conditions.values()) else "HOLD"
        evidence = {"raw": raw, "output": output, "review": review_ref if review else None}
        snapshot = None
        if decision == "PASS" and proof and item_id == "C05-4":
            snapshot = {
                "observed_scope": "全国・2017～2024所得年・9指標72座標。2019所得年は調査なしの原記号9件を保持。",
                "remaining": "研究QA残件なし。正式採用・分析許可は別途承認。",
                "series_qa": "FULL_SCOPE_VERIFIED",
                "definition_treatment": "004～006は2018所得年前後を別区分として保持。無条件接続禁止。",
                "source_scope_check": f"公式第1表と正規化出力を{proof['counts']['match']}座標で照合。一致。"
            }
        if item_id in items and job.get("technical") == "PASS" and raw and output:
            proposals.append({
                "item_id": item_id, "job": job["id"], "decision": decision, "apply": True,
                "expected_row_sha256": sha(json.dumps(rows[item_id], ensure_ascii=False, sort_keys=True).encode()),
                "conditions": conditions, "evidence": evidence, "qa_scope_snapshot": snapshot,
            })
        results.append({"job": job["id"], "item_id": item_id, "conditions": conditions,
                        "decision": decision, "evidence": evidence})
    dump(ROOT / AUDITS / "research_gate.json", {
        "recorded_at_jst": now(), "extraction_revision": revision,
        "register_sha256": sha(register_bytes), "ledger_sha256": sha(ledger_bytes),
        "existing_counts": ledger["item_qa_counts"], "results": results, "proposals": proposals,
        "analysis": "NOT_RUN",
    })


if __name__ == "__main__":
    main()
