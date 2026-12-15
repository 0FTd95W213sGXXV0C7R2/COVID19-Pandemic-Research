"""Build a pinned evidence inventory and verify recent corpus additions offline."""
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from acquisition_qa import JST, ROOT, URL_PATTERN, atomic_write, write_json


def load(path):
    return json.loads((ROOT / path).read_text())


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def keyed(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"duplicate {key}")
    return result


def check_append(manifest, saved_sources):
    details = []
    totals = Counter()
    for entry in manifest["append"]:
        path = ROOT / entry["path"]
        raw = path.read_bytes()
        git_sha = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if git_sha != entry["sha"]:
            raise ValueError(f"blob mismatch: {entry['path']}")
        rows = [json.loads(line) for line in raw.splitlines()]
        coordinates = set()
        markers = 0
        for row in rows:
            source_path = row.get("source_text_git_path") or row["archive_git_text_path"]
            expected_blob = row.get("source_text_git_blob_sha") or row["archive_git_blob_sha"]
            if source_path not in saved_sources:
                source = (ROOT / source_path).read_bytes()
                saved_sources[source_path] = {
                    "git_blob": hashlib.sha1(f"blob {len(source)}\0".encode() + source).hexdigest(),
                    "sha256": hashlib.sha256(source).hexdigest(),
                }
            if saved_sources[source_path]["git_blob"] != expected_blob:
                raise ValueError(f"saved source blob mismatch: {source_path}")
            coordinate = (row.get("year"), row.get("month_0_is_annual", 0),
                          row.get("area_code") or row.get("area"),
                          row.get("administrative_unit"), row.get("hospital_type"))
            if coordinate in coordinates or not coordinate[2] or not coordinate[4]:
                raise ValueError(f"duplicate or missing coordinate: {entry['path']}")
            coordinates.add(coordinate)
            if row["item"] != entry["item"] or row["unit_original"] != "人":
                raise ValueError(f"item or unit mismatch: {entry['path']}")
            numeric = row.get("numeric_decimal_string")
            if numeric is None:
                if row.get("original_marker") != row["raw_value"]:
                    raise ValueError(f"marker mismatch: {entry['path']}")
                markers += 1
            elif numeric != row["raw_value"] or not re.fullmatch(r"[0-9]+", numeric):
                raise ValueError(f"numeric mismatch: {entry['path']}")
        counts = {"rows": len(rows), "numeric": len(rows) - markers, "markers": markers}
        if any(entry[k] != v for k, v in counts.items()):
            raise ValueError(f"count mismatch: {entry['path']}")
        details.append({"path": entry["path"], "git_blob": git_sha,
                        "sha256": hashlib.sha256(raw).hexdigest(), **counts})
        totals.update(counts)
    if any(manifest["base"][k] + totals[k] != manifest["combined"][k] for k in totals):
        raise ValueError("manifest count mismatch")
    return details


def main():
    head = git("rev-parse", "HEAD")
    with (ROOT / "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv").open(
        encoding="utf-8-sig", newline=""
    ) as handle:
        register = keyed(list(csv.DictReader(handle)), "変数ID")
    r192 = load("data/audits/CROSS_ACQUISITION_REGISTER_R192_20261208.json")
    baseline = keyed(r192["items"], "id")
    qa = load("data/audits/REGISTER_QA_R192_20261208.json")
    gates = keyed(qa["records"], "id")
    if len(register) != 109 or register.keys() != baseline.keys() or register.keys() != gates.keys():
        raise ValueError("109-item join failed")

    criteria = load("data/audits/P01_SEVEN_CONDITION_QA_20261208.json")["criteria"]
    pending = keyed(load("data/audits/R192_REMAINING_SOURCE_QUEUE.json")["items"], "id")
    candidates, unassigned, groups = defaultdict(list), [], defaultdict(list)
    for path in sorted((ROOT / "data/audits").iterdir()):
        round_match = re.match(r"R(\d+)[_-]", path.name)
        if not (path.name.startswith("DOT-") or round_match and int(round_match[1]) >= 193):
            continue
        relative = path.relative_to(ROOT).as_posix()
        ids = set(re.findall(r"(?<![A-Z0-9])([A-Z]\d\d[-_]\d{1,2})(?!\d)", path.stem))
        matched = {item.replace("_", "-") for item in ids} & register.keys()
        if path.suffix == ".json" and path.stat().st_size <= 1_000_000:
            try:
                document = load(relative)
            except (ValueError, UnicodeError):
                document = None
            if isinstance(document, dict):
                for field in ("item", "item_id", "variable_id", "research_item", "register_id"):
                    value = document.get(field)
                    if isinstance(value, str) and value in register:
                        matched.add(value)
        if not matched:
            unassigned.append(relative)
        for item in sorted(matched):
            candidates[item].append(relative)

    map_rows = {}
    for line in (ROOT / "README.md").read_text().splitlines():
        m = re.match(r"\| ([A-Z]\d\d) [^|]+\| ([^|]+)\| ([^|]+)\|", line)
        if m:
            map_rows[m[1]] = {"literature_candidates": m[2].strip(), "limitations": m[3].strip()}

    items = []
    for item, row in register.items():
        old, decisions = baseline[item], gates[item]
        links = old["original_bindings"]
        for link in links:
            if link.get("sha256"):
                groups["sha256:" + link["sha256"]].append(item)
        urls = URL_PATTERN.findall(row["ソースURL"])
        for url in set(urls):
            groups["url:" + url].append(item)
        items.append({
            "id": item, "domain": row["領域ID"], "title": row["README変数"],
            "acquired_scope_reported": row["取得状況"], "registered_period": row["対象期間"],
            "registered_granularity": row["粒度"], "required_scope_reference": "README.md",
            "archive_register_statement": row["GitHub保存確認"], "baseline_original_bindings": links,
            "baseline_table_candidates": old["api_table_candidates"],
            "normalization_reference": row["統合対象範囲"], "source_urls": urls,
            "evidence_links_reported": row["GitHub証拠リンク"],
            "r192_item_qa": old["item_qa"], "r192_formal_adoption": old["formal_adoption"],
            "r192_unmet_conditions": [{**c, "condition": criteria[c["id"] - 1]}
                                     for c in decisions["conditions"] if c["decision"] != "PASS"],
            "later_evidence_candidates": candidates[item],
            "next_work": ("照合済み原本・候補監査を先に確認し、条件別に証拠を再判定。"
                          if item in pending else "既往判定に影響する後続資料だけ確認。"),
            "acquisition_queue_state": "REVIEW_CURRENT_COVERAGE_BEFORE_FETCH" if item in pending else "NO_R192_QUEUE_ENTRY",
            "literature_map": map_rows.get(row["領域ID"]),
            "latest_item_qa": "REQUIRES_ITEM_EVIDENCE_RECONCILIATION",
        })
    recent, saved_sources = [], {}
    for version in (296, 297, 298):
        manifest = load(f"data/audits/R{version}_COMBINED_CORPUS_MANIFEST.json")
        base = manifest["base"]
        if git("rev-parse", f"{head}:{base['manifest']}") != base["sha"]:
            raise ValueError("base manifest blob mismatch")
        recent.extend(check_append(manifest, saved_sources))
    now = datetime.now(JST).isoformat(timespec="seconds")
    lines = ["# 27領域の論文用証拠索引", "", f"記録日時（JST） {now} / 基準 `{head}`", "",
             "項目別の資料URL、取得範囲、既往QA、保留条件、後続監査候補は[109項目JSON](../data/audits/CODEX_109_CROSS_EVIDENCE_INDEX_20261211.json)を参照。文献欄は最上位計画の候補で、個別の全文照合や正式採用を示さない。", "",
             "| 領域 | 項目数 | 資料・文献候補 | 解釈の制約 |", "|---|---:|---|---|"]
    for domain, refs in map_rows.items():
        count = sum(row["domain"] == domain for row in items)
        lines.append(f"| {domain} | {count} | {refs['literature_candidates']} | {refs['limitations']} |")
    atomic_write(ROOT / "docs/CODEX_27_DOMAIN_EVIDENCE_INDEX_20261211.md", ("\n".join(lines) + "\n").encode())
    write_json(ROOT / "data/audits/CODEX_109_CROSS_EVIDENCE_INDEX_20261211.json", {
        "recorded_at_jst": now, "source_head": head,
        "items": items, "domains": map_rows, "unassigned_later_audits": unassigned,
        "shared_source_groups": {k: sorted(set(v)) for k, v in sorted(groups.items()) if len(set(v)) > 1},
        "recent_corpus_checks": recent, "saved_source_checks": saved_sources, "known_combined_rows": manifest["combined"]["rows"],
        "scope": "Later filename associations are candidates. Historical QA is not a current QA decision. SHA-256 of normalized files does not certify publisher bytes.",
    })


if __name__ == "__main__":
    main()
