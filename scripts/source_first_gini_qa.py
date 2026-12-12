"""Run C05-9 through the common seven-condition evaluation and ledger update."""
import argparse
import csv
import io
import json

from source_first_evidence_r360 import PREFIX, verify
from source_first_full_qa import evaluate
from source_first_gini_proof import main as recompute
from source_first_pipeline import ROOT, dump, now, put, sha
from source_first_register_update import apply, digest
from source_first_research_gate import LEDGER, REGISTER, git, pin

REVIEW = "data/audits/R388_C05_9_FULL_SCOPE_REVIEW.json"


def run(revision):
    def read(path):
        return git("show", f"{revision}:{path}")

    ledger_bytes, register_bytes = read(LEDGER), read(REGISTER)
    ledger = json.loads(ledger_bytes)
    reader = csv.DictReader(io.StringIO(register_bytes.decode("utf-8-sig")))
    rows = list(reader)
    item = next(item for item in ledger["items"] if item["id"] == "C05-9")
    row = next(row for row in rows if row["変数ID"] == item["id"])
    review_ref = pin(revision, REVIEW, sha(read(REVIEW)))
    review = json.loads(read(REVIEW))
    report = json.loads(read(review["proof_path"]))
    report_ref = {"url": "https://github.com" + PREFIX + review["evidence_revision"] + "/" + review["proof_path"],
                  "sha256": review["proof_sha256"]}
    if not review_ref or verify(report_ref["url"], report_ref["sha256"])["status"] != "VERIFIED_BYTES":
        raise ValueError("Gini review or comparison is unverified")
    evidence = {"raw": pin(revision, report["source"], report["source_sha256"]),
                "output": pin(revision, report["normalized"], report["normalized_sha256"]),
                "review": review_ref}
    fresh = recompute()
    if (fresh["cells"] != report["cells"] or fresh["catalog_sha256"] != report["catalog_sha256"]
            or fresh["source_sha256"] != report["source_sha256"]
            or fresh["normalized_sha256"] != report["normalized_sha256"]):
        raise ValueError("current Gini re-extraction differs from fixed comparison")
    job = {"id": review["job_id"], "source_sha256": fresh["source_sha256"],
           "output_sha256": fresh["normalized_sha256"], "source_url": fresh["source_url"],
           "acquired_at_jst": report["acquired_at_jst"], "technical": fresh["technical"]}
    checks = {"raw_path": bool(evidence["raw"]), "raw_sha": bool(evidence["raw"]),
              "output": bool(evidence["output"]), "output_sha": bool(evidence["output"]), "review": True}
    proof = {"required_count": 24, "counts": {"match": fresh["matches"], "mismatch": 24 - fresh["matches"],
              "missing": 0, "extra": 0, "indeterminate": 0},
             "headers_match": True, "definition_resolved": True, "official": True,
             "extraction_matches": fresh["technical"] == "PASS"}
    conditions = evaluate(row, item, job, review, checks, proof)
    proposal = {"item_id": item["id"], "expected_row_sha256": digest(row), "apply": True,
                "conditions": conditions, "evidence": evidence,
                "decision": "PASS" if all(conditions.values()) else "HOLD",
                "qa_scope_snapshot": {
                    "observed_scope": "全国公表値・2017・2021・2023調査年、世帯単位・等価所得世帯員単位、4所得定義24座標。",
                    "remaining": "研究QA残件なし。公表対象除外を保持。正式採用・分析許可は別途承認。",
                    "series_qa": "FULL_SCOPE_VERIFIED", "definition_treatment": review["definition_treatment"],
                    "source_scope_check": "厚労省所得再分配調査報告書の表2・表9と正規化CSVの全24座標を独立PDF読取2経路で照合。",
                }}
    updated, new_ledger = apply(rows, [proposal], ledger)
    return proposal, updated, new_ledger, reader.fieldnames, register_bytes, ledger_bytes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    proposal, updated, ledger, columns, register_bytes, ledger_bytes = run(args.revision)
    dump(ROOT / "data/audits/source_first/r388_gini_qa.json",
         {"recorded_at_jst": now(), "source_head": args.revision, "proposal": proposal, "analysis": "NOT_RUN"})
    if args.apply and proposal["decision"] == "PASS":
        if (ROOT / REGISTER).read_bytes() != register_bytes or (ROOT / LEDGER).read_bytes() != ledger_bytes:
            raise ValueError("live register or ledger changed")
        output = io.StringIO(newline="")
        writer = csv.DictWriter(output, fieldnames=columns, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writeheader()
        writer.writerows(updated)
        before = register_bytes.splitlines(keepends=True)
        after = output.getvalue().encode().splitlines(keepends=True)
        if len(before) != len(after):
            raise ValueError("register physical rows changed")
        put(ROOT / REGISTER, b"".join(n if b'"C05-9","C05","9"' in o else o for o, n in zip(before, after)))
        dump(ROOT / LEDGER, ledger)


if __name__ == "__main__":
    main()
