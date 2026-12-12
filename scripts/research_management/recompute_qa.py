"""Compute acquisition QA from reviewed conditions and pinned evidence bytes."""
import argparse
import csv
import json
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path

from acquisition_qa import JST, REGISTER, ROOT, digest, write_json


def evidence_bytes(path):
    candidate = (ROOT / path).resolve()
    candidate.relative_to(ROOT)
    if candidate.is_file():
        return candidate.read_bytes()
    return subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT, stderr=subprocess.DEVNULL)


def evaluate(register, decisions):
    """Leave positive determinations pending until a reviewer supplies verifiable evidence."""
    missing = Counter()
    condition_counts = {str(n): Counter() for n in range(1, 8)}
    records = []
    checksums = {}
    stamp = datetime.now(JST).isoformat()
    for row in register:
        item = row["変数ID"]
        review = decisions.get(item, {})
        blank = [k for k, v in row.items() if v.strip() in {"", "不明"}]
        missing.update(blank)
        judgments = review.get("conditions", {})
        conditions = []
        for n in range(1, 8):
            key = str(n)
            input_gate = judgments.get(key, {})
            files = input_gate.get("evidence", {})
            valid = bool(files)
            for path, sha in files.items():
                if path not in checksums:
                    try:
                        checksums[path] = digest(evidence_bytes(path))
                    except (OSError, ValueError, subprocess.SubprocessError):
                        checksums[path] = None
                valid &= checksums[path] == sha
            if n == 1 and blank:
                verdict, reason = "HOLD", "未確定列: " + "、".join(blank)
            elif input_gate.get("status") == "PASS" and valid and input_gate.get("reason"):
                verdict, reason = "PASS", input_gate["reason"]
            elif input_gate.get("status") == "PASS":
                verdict, reason = "HOLD", "証拠が未確認またはSHA-256が不一致"
            else:
                verdict = "HOLD"
                reason = input_gate.get("reason") or {
                    1: "全列の記載と統合判断の根拠を要確認",
                    2: "保存範囲を研究要求範囲と照合する必要あり",
                    3: "地域・期間・分母・単位・定義の一致を要確認",
                    4: "公式原典と研究変数の対応を要確認",
                    5: "対象系列の入手記録を要確認",
                    6: "項目別証拠リンクと指標との対応を要確認",
                    7: "保存した指標データと原典との対応の読戻しを要確認",
                }[n]
            condition_counts[key][verdict] += 1
            conditions.append({"id": n, "decision": verdict, "reason": reason, "evidence_sha256": files,
                               "checked_at_jst": stamp})
        records.append({
            "id": item, "title": row["README変数"], "conditions": conditions,
            "registered_prior_qa": review.get("registered_prior_qa", "HOLD"),
            "review_scope": review.get("review_scope", "項目全体。台帳と現存する確認証拠を評価。"),
            "acquisition_qa": "PASS" if all(c["decision"] == "PASS" for c in conditions) else "HOLD",
            "verified_series": review.get("verified_series", []),
            "formal_adoption": "HOLD",
        })
    return {"recorded_at_jst": stamp, "missing_columns": dict(missing),
            "conditions": {key: dict(value) for key, value in condition_counts.items()},
            "pass_count": sum(r["acquisition_qa"] == "PASS" for r in records), "records": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    with REGISTER.open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    decisions = json.loads(args.decisions.read_text())
    write_json(args.report, evaluate(records, decisions))


if __name__ == "__main__":
    main()
