"""Apply pinned evidence proposals and promote only complete research QA."""
import copy
import csv
import io
import json
import os
from collections import Counter

from source_first_evidence_r360 import PREFIX, verify
from source_first_pipeline import ROOT, dump, now, put, sha
from source_first_research_gate import AUDITS, LEDGER, REGISTER, git


def digest(row):
    return sha(json.dumps(row, ensure_ascii=False, sort_keys=True).encode())


def update_qa_scope(item, snapshot, evidence):
    """Update the current state together, including on replay of a prior PASS."""
    fields = {"observed_scope", "remaining", "series_qa", "definition_treatment", "source_scope_check"}
    if set(snapshot) != fields or any(not isinstance(snapshot[key], str) for key in fields):
        raise ValueError("incomplete QA scope snapshot")
    section = {
        **item.get("scope_granularity_review", {}),
        "observed_scope": snapshot["observed_scope"],
        "remaining_gap": snapshot["remaining"],
        "source_scope_check": snapshot["source_scope_check"],
        "definition_treatment": snapshot["definition_treatment"],
        "evidence": evidence,
        "status": "FULL_SCOPE_VERIFIED",
    }
    section.pop("reviewed_at_jst", None)
    section.pop("prior_triage", None)
    if {k: v for k, v in item.get("scope_granularity_review", {}).items() if k != "reviewed_at_jst"} != section:
        item["scope_granularity_review"] = {**section, "reviewed_at_jst": now()}
    for key in ("observed_scope", "remaining", "series_qa", "definition_treatment"):
        item[key] = snapshot[key]
    item["source_first_verified_evidence"] = evidence



def apply(rows, proposals, ledger):
    updated = copy.deepcopy(rows)
    new_ledger = copy.deepcopy(ledger)
    originals = {r["変数ID"]: r for r in rows}
    by_id = {r["変数ID"]: r for r in updated}
    items = {item["id"]: item for item in new_ledger["items"]}
    for proposal in proposals:
        if proposal.get("apply") is not True:
            continue
        item_id = proposal["item_id"]
        if digest(originals[item_id]) != proposal["expected_row_sha256"]:
            raise ValueError("concurrent row modification: " + item_id)
        evidence = proposal["evidence"]
        for key in ("raw", "output", "review"):
            ref = evidence.get(key)
            if ref is None and key == "review" and proposal["decision"] == "HOLD":
                continue
            if not ref or verify(ref["url"], ref["sha256"])["status"] != "VERIFIED_BYTES":
                raise ValueError("evidence must be pinned and hash verified")
        row = by_id[item_id]
        output = evidence["output"]["url"]
        links = row["GitHub証拠リンク"].split("；")
        branch_link = "https://github.com" + PREFIX + "research/acquisition-qa-r142/" + evidence["output"]["path"]
        if branch_link in links or output not in links:
            row["GitHub証拠リンク"] = "；".join(dict.fromkeys(
                [output if link == branch_link else link for link in links if link] + [output]
            ))
            row["台帳更新日時（JST）"] = now()
        if proposal["decision"] == "PASS":
            conditions = proposal["conditions"]
            if set(map(str, conditions)) != set("1234567") or not all(v is True for v in conditions.values()):
                raise ValueError("all seven research conditions are required")
            item = items[item_id]
            if item["item_qa"] != "PASS":
                item["item_qa"] = "PASS"
                for condition in item["conditions"]:
                    condition.update(status="PASS", reason="全範囲の審査証拠、原本、正規化データの固定版と照合済み。")
                item["source_first_verified_evidence"] = evidence
            if proposal.get("qa_scope_snapshot"):
                update_qa_scope(item, proposal["qa_scope_snapshot"], evidence)
    if new_ledger != ledger:
        new_ledger["recorded_at_jst"] = now()
        new_ledger["item_qa_counts"] = dict(Counter(item["item_qa"] for item in items.values()))
        for status in ("PASS", "HOLD"):
            new_ledger["item_qa_counts"].setdefault(status, 0)
    return updated, new_ledger


def main():
    raw = (ROOT / REGISTER).read_bytes()
    ledger_raw = (ROOT / LEDGER).read_bytes()
    gate = json.loads((ROOT / AUDITS / "research_gate.json").read_bytes())
    if sha(raw) != gate["register_sha256"] or sha(ledger_raw) != gate["ledger_sha256"]:
        raise ValueError("register or ledger changed after QA")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    rows, ledger = list(reader), json.loads(ledger_raw)
    proposals = gate["proposals"]
    updated, new_ledger = apply(rows, proposals, ledger)
    by_id = {row["変数ID"]: row for row in updated}
    repeated = [{**p, "expected_row_sha256": digest(by_id[p["item_id"]])} for p in proposals]
    if apply(updated, repeated, new_ledger) != (updated, new_ledger):
        raise ValueError("register replay is not idempotent")
    preview = io.StringIO(newline="")
    writer = csv.DictWriter(preview, fieldnames=reader.fieldnames, quoting=csv.QUOTE_ALL)
    writer.writeheader()
    writer.writerows(updated)
    content = preview.getvalue().encode()
    put(ROOT / AUDITS / "register_update_preview.csv", content)
    commit_mode = os.environ.get("SOURCE_FIRST_APPLY") == "1"
    if commit_mode:
        revision = gate["extraction_revision"]
        for path, expected in ((REGISTER, raw), (LEDGER, ledger_raw)):
            if git("show", f"{revision}:{path}") != expected:
                raise ValueError("register changed since extraction readback")
        if updated != rows:
            put(ROOT / REGISTER, content)
        if new_ledger != ledger:
            dump(ROOT / LEDGER, new_ledger)
    dump(ROOT / AUDITS / "register_update_test.json", {
        "recorded_at_jst": now(), "repeat_idempotent": True,
        "changed_ids": [a["変数ID"] for a, b in zip(rows, updated) if a != b],
        "proposals": len(proposals), "main_register_mutated": commit_mode and updated != rows,
        "qa_ledger_mutated": commit_mode and new_ledger != ledger, "analysis": "NOT_RUN",
    })


if __name__ == "__main__":
    main()
