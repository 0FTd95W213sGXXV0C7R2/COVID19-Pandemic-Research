"""Run source-first stages and publish verifiable checkpoints on the research branch."""
import argparse
import json
import os
import signal
import socket
import subprocess
import sys

from source_first_pipeline import ROOT, dump, now, put, sha
from source_first_research_gate import LEDGER

BRANCH = "research/acquisition-qa-r142"
AUDITS = "data/audits/source_first"
OUTPUT = "data/provisional/source_first"
REGISTER = "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
STATUS = "management/SOURCE_FIRST_STATUS.md"
TESTS = ("test_source_first_r358", "test_source_first_orchestrator", "test_source_first_scope", "test_source_first_r381", "test_source_first_r383", "test_source_first_approval")
DEPENDENCIES = {
    **{stage: TESTS for stage in (
        "source_first_pipeline", "source_first_jpsre_live", "source_first_xls_r372",
        "source_first_pdf_r373", "source_first_tables_r374", "source_first_archive_r370",
        "source_first_archive_r369", "source_first_evidence_r360",
    )},
    "source_first_historical_r364": ("source_first_manifest_r361",),
    "source_first_poppler_r375": ("source_first_tables_r374",),
    "source_first_research_gate": ("source_first_pipeline",),
    "source_first_gini_qa": ("source_first_pipeline",),
    "source_first_register_update": ("source_first_research_gate", "source_first_matrix_r366"),
    "source_first_adoption_gate": ("source_first_register_update",),
    "source_first_condition_r362": ("source_first_manifest_r361",),
    "source_first_manifest_r361": ("source_first_evidence_r360",),
    "source_first_schema_r363": ("source_first_manifest_r361",),
    "source_first_hash_r365": ("source_first_historical_r364",),
    "source_first_matrix_r366": ("source_first_manifest_r361", "source_first_hash_r365", "source_first_condition_r362", "source_first_schema_r363"),
    "source_first_bounded_evidence": ("source_first_matrix_r366", "source_first_pipeline"),
    "source_first_jobs_r367": ("source_first_matrix_r366",),
    "source_first_candidates_r368": ("source_first_matrix_r366",),
}
STAGES = {
    "extract": (
        *((test, ()) for test in TESTS),
        ("source_first_jpsre_live", ()),
        ("source_first_pipeline", ("data/requests/r340_pipeline.json",)),
        ("source_first_xls_r372", ()),
        ("source_first_pdf_r373", ()),
        ("source_first_tables_r374", ()),
        ("source_first_poppler_r375", ()),
        ("source_first_archive_r370", ()),
        ("source_first_archive_r369", ()),
    ),
    "assess": (("source_first_gini_qa", ("HEAD",)),) + tuple(
        (stage, ()) for stage in (
            "source_first_research_gate", "source_first_evidence_r360",
            "source_first_manifest_r361", "source_first_condition_r362",
            "source_first_schema_r363", "source_first_historical_r364",
            "source_first_hash_r365", "source_first_matrix_r366",
            "source_first_jobs_r367", "source_first_candidates_r368", "source_first_bounded_evidence",
            "source_first_register_update", "source_first_adoption_gate",
        )
    ),
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def tracked_paths():
    return set(git("ls-files", "-z", "--", AUDITS, OUTPUT, REGISTER, LEDGER, STATUS).decode().split("\0")) - {""}


def raw_paths():
    batch = json.loads((ROOT / AUDITS / "batch.json").read_bytes())
    paths = set()
    for job in batch["results"]:
        if "raw_path" not in job:
            continue
        path = ROOT / job["raw_path"]
        if not path.resolve().is_relative_to(ROOT / "data/raw"):
            raise ValueError("raw path is outside archive")
        if sha(path.read_bytes()) != job["source_sha256"]:
            raise ValueError("local archive hash differs from extraction")
        paths.add(job["raw_path"])
        receipt = job["raw_path"] + ".acquisition.json"
        if (ROOT / receipt).is_file():
            paths.add(receipt)
    return paths


def publish(phase, include_raw=True):
    git("add", "--", AUDITS, OUTPUT, REGISTER, LEDGER)
    if (ROOT / STATUS).exists():
        git("add", "--", STATUS)
    paths = tracked_paths() | (raw_paths() if include_raw else set())
    if paths:
        git("add", "-f", "--", *sorted(paths))
    changed = git("diff", "--cached", "--name-only", "-z").decode().split("\0")
    if not (set(changed) - {""}) <= paths:
        raise ValueError("staged files outside pipeline")
    if any(changed):
        git("commit", "-m", f"Save source-first {phase} checkpoint")
    git("push", "origin", f"HEAD:refs/heads/{BRANCH}")
    revision = git("rev-parse", "HEAD").decode().strip()
    git("fetch", "origin", BRANCH)
    if git("rev-parse", "FETCH_HEAD").decode().strip() != revision:
        raise ValueError("branch changed during remote readback")
    for path in sorted(paths):
        if git("show", f"FETCH_HEAD:{path}") != (ROOT / path).read_bytes():
            raise ValueError(f"remote readback mismatch for {path}")
    return revision, len(paths)


def run_stage(name, args):
    try:
        return subprocess.run(
            [sys.executable, f"scripts/{name}.py", *args],
            cwd=ROOT,
            timeout=360,
            check=False,
        ).returncode
    except subprocess.TimeoutExpired:
        return 124


def write_management_status(report):
    ledger = json.loads((ROOT / "data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json").read_bytes())
    counts = ledger["item_qa_counts"]
    readback = report["extraction_readback"]
    rows = [
        "# 分析前統合処理の実行状況",
        "",
        f'記録日時 {now()}（JST）',
        f'基点コミット `{report["source_head"]}`',
        f'取得・抽出の読戻し `{readback["revision"]}`、{readback["files"]}ファイル一致',
        "最終読戻しの対象コミットと件数は実行記録に保存。",
        f'外部依存の保留 {report.get("semantic_holds") or "なし"}',
        f'研究QA PASS {counts["PASS"]}件、HOLD {counts["HOLD"]}件',
        f'設定済み取得ジョブの技術HOLD {report.get("technical_holds", "集計不能")}',
        "",
        "[実行記録](../data/audits/source_first/orchestration.json)と"
        "[条件台帳](../data/audits/source_first/r366_condition_matrix.json)に処理状況を記録。",
        "",
        "| 工程 | 終了コード |",
        "|---|---:|",
    ]
    rows.extend(f"| `{stage}` | {code} |" for stage, code in report["stages"].items())
    put(ROOT / STATUS, ("\n".join(rows) + "\n").encode())


def failed_dependencies(stage, completed):
    return [name for name in DEPENDENCIES.get(stage, ()) if completed.get(name) != 0]


def semantic_holds(stages):
    if stages.get("source_first_jpsre_live") != 0:
        return {"jpsre": "HOLD_PROBE_NOT_COMPLETED"}
    probe = json.loads((ROOT / AUDITS / "r377_jpsre_actions.json").read_bytes())
    return {"jpsre": probe["status"]} if probe["status"].startswith("HOLD") else {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inject-failure", action="store_true",
                        help="Exercise checkpoint persistence after extraction.")
    parser.add_argument("--runner-loss-drill", action="store_true")
    parser.add_argument("--resume-extract", action="store_true")
    args = parser.parse_args()
    if git("status", "--porcelain"):
        parser.error("start with a clean checkout")
    git("fetch", "origin", BRANCH)
    if git("rev-parse", "HEAD") != git("rev-parse", "FETCH_HEAD"):
        parser.error("check out the latest research branch")
    head = git("rev-parse", "HEAD").decode().strip()
    runner = {"host": socket.gethostname(), "name": os.getenv("RUNNER_NAME"),
              "run_id": os.getenv("GITHUB_RUN_ID"),
              "attempt": os.getenv("GITHUB_RUN_ATTEMPT"), "job": os.getenv("GITHUB_JOB")}
    report = {"source_head": head, "recorded_at_jst": now(), "stages": {},
              "producer": runner, "analysis": "NOT_RUN"}
    report_path = ROOT / AUDITS / "orchestration.json"
    if args.resume_extract:
        report = json.loads(report_path.read_bytes())
        producer = report["producer"]
        if not (report.get("runner_loss_drill") and report["checkpoint_phase"] == "extract"
                and runner["run_id"] and producer["run_id"] == runner["run_id"]
                and producer["attempt"] == runner["attempt"] and producer["job"] != runner["job"]
                and runner["name"] and producer.get("name") != runner["name"]):
            parser.error("no eligible extraction checkpoint from a separate runner")
        paths = tracked_paths() | raw_paths()
        for path in paths:
            if git("show", f"{head}:{path}") != (ROOT / path).read_bytes():
                raise ValueError(f"recovery checkout differs at {path}")
        report["extraction_readback"] = {"revision": head, "files": len(paths)}
        report["runner_recovery"] = {"consumer": runner, "resumed_from": head, "verified_files": len(paths)}
        os.environ["SOURCE_FIRST_EXTRACT_REV"] = head
    for phase, stages in STAGES.items():
        if args.resume_extract and phase == "extract":
            continue
        for stage, stage_args in stages:
            failed = failed_dependencies(stage, report["stages"])
            if failed:
                report["stages"][stage] = 125
                report.setdefault("blocked_stages", {})[stage] = failed
            else:
                report["stages"][stage] = run_stage(stage, stage_args)
            dump(report_path, report)
        if phase == "extract" and report["stages"]["source_first_pipeline"] == 0:
            batch = json.loads((ROOT / AUDITS / "batch.json").read_bytes())
            report["technical_holds"] = sum(job["technical"] != "PASS" for job in batch["results"])
        report["checkpoint_phase"] = phase
        if phase == "extract" and args.runner_loss_drill:
            report["runner_loss_drill"] = True
        if phase == "extract" and args.inject_failure:
            report["stages"]["intentional_failure"] = 97
        dump(report_path, report)
        if phase == "assess":
            report["semantic_holds"] = semantic_holds(report["stages"])
            dump(report_path, report)
            write_management_status(report)
        revision, count = publish(phase, include_raw=(report["stages"]["source_first_pipeline"] == 0))
        print(f"{phase}: remote verified {count} files at {revision}", flush=True)
        if phase == "extract":
            report["extraction_readback"] = {"revision": revision, "files": count}
            os.environ["SOURCE_FIRST_EXTRACT_REV"] = revision
            if args.runner_loss_drill:
                os.kill(os.getpid(), signal.SIGKILL)
            if args.inject_failure:
                return 97
        else:
            report["final_readback"] = {"revision": revision, "files": count}
            technical = not any(report["stages"].values()) and report.get("technical_holds", 0) == 0
            ledger = json.loads((ROOT / LEDGER).read_bytes())
            queue = json.loads((ROOT / AUDITS / "r368_acquisition_candidates.json").read_bytes()) if report["stages"].get("source_first_candidates_r368") == 0 else None
            blockers = {
                "official_candidate_scope": queue["counts"].get("HOLD_SOURCE_SCOPE_CONFIRMATION", 0) if queue else "UNVERIFIED",
                "external": report["semantic_holds"],
                "unverified_capabilities": ["cross-format completeness", "adoption authorization authenticity"],
            }
            report["acceptance"] = {
                "technical": "PASS" if technical else "FAIL",
                "full_automation": "PASS" if technical and not any(blockers.values()) else "HOLD",
                "blockers": blockers, "research_qa_counts": ledger["item_qa_counts"],
            }
            dump(report_path, report)
            publish("readback receipt", include_raw=False)
    return int(any(report["stages"].values()) or report.get("technical_holds", 0) > 0)


if __name__ == "__main__":
    sys.exit(main())
