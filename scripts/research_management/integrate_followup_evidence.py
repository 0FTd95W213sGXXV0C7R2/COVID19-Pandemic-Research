"""Integrate bounded follow-up evidence without turning linkage into item QA."""
import hashlib
import json
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from acquisition_qa import JST, ROOT, write_json

AUDITS = ROOT / "data/audits"
INDEX = AUDITS / "CODEX_109_CROSS_EVIDENCE_INDEX_20261211.json"
RESULT = AUDITS / "CODEX_FOLLOWUP_EVIDENCE_INTEGRATION_20261211.json"
ID = re.compile(r"(?<![A-Z0-9])([A-Z]\d{2})[\s_‐‑–—−-]+0*(\d{1,2})(?![A-Z0-9])")
TABLE = re.compile(r"\b\d{10,12}\b")
SHA = re.compile(r"\b[0-9a-f]{64}\b")
SCOPE_KEYS = re.compile(r"(scope|region|geograph|definition|period|unit|indicator|variable|time_range)", re.I)


def ids(text):
    return {f"{a}-{int(b)}" for a, b in ID.findall(unicodedata.normalize("NFKC", text).upper())}


def kind(path):
    name = path.stem.upper()
    for words, label in [
        (("MANIFEST",), "manifest"), (("PLAN", "QUEUE", "TRIAGE"), "plan"),
        (("INCIDENT", "FAILURE"), "incident"),
        (("PARSER", "SANDBOX", "REGRESSION", "CI_", "OWNER_INDEX"), "platform_test"),
        (("DOT",), "independent_audit"),
    ]:
        if any(re.search(rf"(?:^|[_-]){word}(?:[_-]|$)", name) for word in words):
            return label
    return "result_or_evidence"


def json_file(path):
    return json.loads(path.read_text())


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def semantic_scopes(value):
    """Collect bounded scope excerpts from the document's declared field names."""
    hits = []
    stack = [value]
    while stack and len(hits) < 16:
        node = stack.pop()
        if isinstance(node, dict):
            for key, child in node.items():
                if SCOPE_KEYS.search(key) and isinstance(child, str):
                    hits.append([key, child[:300]])
                    if len(hits) == 16:
                        break
                elif isinstance(child, (list, dict)):
                    stack.append(child)
        elif isinstance(node, list):
            stack.extend(node[:16])
    return hits


def main(revision="HEAD"):
    now = datetime.now(JST).isoformat(timespec="seconds")
    head = git("rev-parse", revision)
    baseline_index = "2f9612df168d77203de10f6ad465e17a0e1427c4"
    index = json.loads(git("show", f"{baseline_index}:{INDEX.relative_to(ROOT)}"))
    valid = {x["id"] for x in index["items"]}
    assert len(valid) == 109
    originals, tables = defaultdict(set), defaultdict(set)
    for item in index["items"]:
        for binding in item["baseline_original_bindings"]:
            if binding.get("sha256"):
                originals[binding["sha256"]].add(item["id"])
            for table in TABLE.findall(binding.get("url", "")):
                tables[table].add(item["id"])
        for table in TABLE.findall(json.dumps(item["baseline_table_candidates"])):
            tables[table].add(item["id"])
        for url in item["source_urls"]:
            for table in re.findall(r"(?:statInfId|statsDataId)=(\d{10,12})(?!\d)", url):
                tables[table].add(item["id"])

    batch = json_file(AUDITS / "RESEARCH_CODEX_INDEX_LINKAGE_BATCH01_20261211.json")
    retained = {r["path"]: r for r in batch["records"]}
    original_unassigned = set(index["unassigned_later_audits"])
    paths = original_unassigned | retained.keys()
    for item in index["items"]:
        paths.update(item["later_evidence_candidates"])
    paths.update(p for p in git("diff", "--name-only", index["source_head"], head, "--", "data/audits").splitlines()
                 if (ROOT / p).is_file() and "CODEX_109_" not in p and "LINKAGE_BATCH" not in p
                 and not Path(p).name.startswith(("CODEX_FOLLOWUP_", "CODEX_R283_", "CODEX_R284_")))
    reviewed = []
    for rel in sorted(paths):
        path = ROOT / rel
        body = path.read_bytes()
        z = body.decode("utf-8", errors="replace")
        record = retained.get(rel)
        if record and hashlib.sha1(f"blob {len(body)}\0".encode() + body).hexdigest() != record["blob"]:
            raise ValueError(f"Batch01 evidence changed: {rel}")
        try:
            doc = json.loads(z)
        except ValueError:
            doc = {}
        explicit = ids(path.stem) & valid
        strong_fields = set()
        if isinstance(doc, dict):
            for key in ("item", "item_id", "variable_id", "register_id", "research_item"):
                if isinstance(doc.get(key), str):
                    strong_fields |= ids(doc[key]) & valid
            strong_fields |= {item for key in doc for item in ids(key) if item in valid}
        mentions = (set(record["explicit_id_mentions"]) if record else ids(z)) & valid
        table_hits = set(TABLE.findall(z)) & tables.keys()
        sha_hits = set(SHA.findall(z)) & originals.keys()
        shared = set().union(*(tables[x] for x in table_hits), *(originals[x] for x in sha_hits))
        primary = explicit | strong_fields
        result = {"path": rel, "kind": kind(path), "sha256": hashlib.sha256(body).hexdigest(),
                  "direct_id_fields_or_name": sorted(primary), "item_mentions": sorted(mentions),
                  "table_matches": {k: sorted(tables[k]) for k in sorted(table_hits)},
                  "original_hash_matches": {k: sorted(originals[k]) for k in sorted(sha_hits)},
                  "scope_evidence": semantic_scopes(doc),
                  "disposition": "REFERENCE_ONLY" if primary or mentions or shared else "UNASSIGNED",
                  "unassigned_reason": None if primary or mentions or shared else "No item, known table ID or known original SHA-256 anchor"}
        reviewed.append(result)

    classified = {
        "C04-9": {
            "classification": "ANNUAL_VINTAGE_RECONCILIATION_PENDING",
            "scope": "全国、76飲食店の事業活動別売上、百万円。R288の2017–2024年月次暫定96件とR290の2013–2024年144対。",
            "gate": "月次の表示値対応は後続監査で確認。2017・2018年確報も保存原本の個別セルを確認。年次の改訂・月次との接続は未解決。",
            "next": "同一公表版の年次・月次と未丸め値／改訂注記を照合し、暫定系列の年次接続条件を確認。",
        },
        "C05-4": {
            "classification": "SURVEY_VINTAGE_AND_DEFINITION_PENDING",
            "scope": "2025年調査原表の2017–2024所得対象年72セル、9指標。R290で見出し全9件・原値72件の照合済み。",
            "gate": "見出しは解消。2019所得年は調査中止の記号9件。可処分所得の2018年算定変更と単位差が残る。",
            "next": "2018算定変更を跨ぐ比較の可否、集計世帯、調査年と所得年、万円と人数の区分を維持し、独立照合。",
        },
        "A02-1": {
            "classification": "BOUNDED_NORMALIZATION_VERIFIED_COVERAGE_PENDING",
            "scope": "R296–298の全国・都道府県・都市再掲1,478件を別粒度で暫定統合。",
            "gate": "保存済み範囲の件数等は確認。2019/2020都市別と研究要求範囲は未充足。",
            "next": "2019/2020のG4都市再掲の既保存原本を先に特定し、地域粒度と非加算性を保持して比較。",
        },
    }
    r288, = AUDITS.glob("R288_C04_C05_168*.json")
    r290, = AUDITS.glob("R290_C05_2025_ALL*.json")
    bounded_sources = []
    for entry in json_file(r288)["staged"].values():
        path = entry["path"]
        blob = git("rev-parse", f"{head}:{path}")
        if blob != entry["git_blob_sha"] or git("hash-object", path) != blob:
            raise ValueError(f"bounded candidate blob mismatch: {path}")
        bounded_sources.append({"path": path, "git_blob": blob})
    if json_file(r290)["C05_4"]["exact_archived_original_to_GitHub_matches"] != 72:
        raise ValueError("R290 bounded cell evidence changed")
    r283, = AUDITS.glob("R283_RESEARCH_FIRST*TRIAGE*.json")
    r284, = AUDITS.glob("R284_PARTIAL_68*TRIAGE*.json")
    overall = {r["id"]: r for r in json_file(r283)["queue"]}
    partial = {r["id"]: r for r in json_file(r284)["items"]}
    if overall.keys() != valid or len(partial) != 68 or not partial.keys() <= valid:
        raise ValueError("R283 or R284 item coverage differs")
    for item in index["items"]:
        item_id = item["id"]
        item["followup_reference_paths"] = [r["path"] for r in reviewed if item_id in r["direct_id_fields_or_name"] or
                                             item_id in r["item_mentions"] or
                                             any(item_id in v for v in (*r["table_matches"].values(), *r["original_hash_matches"].values()))]
        item["current_item_qa"] = item["r192_item_qa"]
        item["qa_basis"] = "RETAIN_PRIOR_DECISION_PENDING_CONDITION_LEVEL_RECONCILIATION"
        previous = overall[item_id]
        pending = partial.get(item_id)
        item["followup_next_action"] = classified.get(item_id, {}).get("next") or (
            pending["next_verification"] if pending else previous["next"]
        )
        item["followup_classification"] = classified.get(item_id, {}).get("classification") or (
            pending["classification"] if pending else previous["category"]
        )
        if item_id in classified:
            item["bounded_followup_decision"] = classified[item_id]

    for prefix, container, length in (("R283_RESEARCH_FIRST", "queue", 109), ("R284_PARTIAL_68", "items", 68)):
        path, = AUDITS.glob(prefix + "*TRIAGE*.json")
        updated = json_file(path)
        assert len(updated[container]) == length
        for row in updated[container]:
            if row["id"] in classified:
                row["current_followup"] = classified[row["id"]]
        prior_field = "category" if container == "queue" else "classification"
        updated["current_followup_counts"] = dict(Counter(
            row.get("current_followup", {}).get("classification", row[prior_field]) for row in updated[container]
        ))
        updated["followup_recorded_at_jst"] = now
        updated["followup_scope"] = "Bounded amendments only. Original classifications retained to preserve comparison."
        write_json(AUDITS / f"CODEX_{prefix}_UPDATED_20261211.json", updated)

    counts = Counter(r["disposition"] for r in reviewed)
    index["followup_recorded_at_jst"] = now
    index["followup_source_head"] = head
    index["followup_audit"] = RESULT.relative_to(ROOT).as_posix()
    index["unassigned_later_audits"] = [r["path"] for r in reviewed if r["disposition"] == "UNASSIGNED"]
    write_json(INDEX, index)
    write_json(RESULT, {"recorded_at_jst": now, "source_head": head, "file_count": len(reviewed),
                        "original_unassigned_processed": len(original_unassigned),
                        "counts": dict(counts), "kind_counts": dict(Counter(r["kind"] for r in reviewed)),
                        "qa_before_after": {"PASS": [15, 15], "HOLD": [94, 94]},
                        "bounded_decisions": classified, "verified_candidate_blobs": bounded_sources, "files": reviewed})


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="HEAD")
    main(parser.parse_args().revision)
