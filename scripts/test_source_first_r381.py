"""R381 regression checks and isolated OS/network interruption trials."""
import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import source_first_orchestrator as orchestrator
import source_first_pipeline as pipeline
from source_first_full_qa import evaluate, scope_digest
from source_first_register_update import apply, digest, update_qa_scope


class AcceptanceTest(unittest.TestCase):
    def test_only_all_seven_conditions_promote_and_require_pinned_evidence(self):
        row = {"変数ID": "TEST", "GitHub証拠リンク": "https://example.org/old"}
        item = {"id": "TEST", "item_qa": "HOLD", "conditions": [{"id": i} for i in range(1, 8)]}
        ledger = {"items": [item]}
        job = {"id": "sample", "technical": "PASS", "source_url": "https://www.e-stat.go.jp/example",
               "source_sha256": "a" * 64, "output_sha256": "b" * 64,
               "acquired_at_jst": "2026-12-12T18:30:00+09:00"}
        fields = ("period", "region", "population", "classification", "unit", "definition", "version")
        review = {
            "item_id": "TEST", "job_id": "sample", "scope_sha256": scope_digest(item),
            "source_sha256": job["source_sha256"], "output_sha256": job["output_sha256"],
            "official_url": job["source_url"], "acquired_at_jst": job["acquired_at_jst"],
            "required_coordinates": ["2024:national"], "verified_coordinates": ["2024:national"],
            "required_axes": {key: key for key in fields}, "verified_axes": {key: key for key in fields},
            "independent_comparison": True,
        }
        checks = dict.fromkeys(("raw_path", "output", "raw_sha", "output_sha", "review"), True)
        proof = {"required_count": 1, "counts": {"match": 1, "mismatch": 0, "missing": 0, "extra": 0,
                                                 "indeterminate": 0},
                 "headers_match": True, "definition_resolved": True, "official": True, "extraction_matches": True}
        passed = evaluate(row, item, job, review, checks, proof)
        self.assertTrue(all(passed.values()))
        self.assertFalse(all(evaluate(row, item, job, {**review, "verified_coordinates": []}, checks).values()))
        ref = {"url": "https://example.org/pinned", "sha256": "a"*64, "path": "data/output.jsonl"}
        proposal = {"item_id": "TEST", "expected_row_sha256": digest(row), "apply": True,
                    "conditions": passed, "decision": "PASS", "evidence": dict.fromkeys(("review", "raw", "output"), ref)}
        with patch("source_first_register_update.verify", return_value={"status": "VERIFIED_BYTES"}):
            self.assertEqual(apply([row], [{**proposal, "apply": False}], ledger), ([row], ledger))
            _, result = apply([row], [proposal], ledger)
            self.assertEqual(result["items"][0]["item_qa"], "PASS")
            for i in range(1, 8):
                with self.assertRaisesRegex(ValueError, "seven"):
                    apply([row], [{**proposal, "conditions": {**passed, i: False}}], ledger)
        with patch("source_first_register_update.verify", return_value={"status": "HOLD_HASH_MISMATCH"}):
            with self.assertRaisesRegex(ValueError, "hash verified"):
                apply([row], [proposal], ledger)

    def test_current_qa_metadata_replaces_stale_scope_atomically(self):
        item = {"observed_scope": "HOLD", "remaining": "stale", "series_qa": "BOUNDED_CHECK",
                "scope_granularity_review": {"prior_triage": "HOLD"}}
        snapshot = {"observed_scope": "72", "remaining": "none", "series_qa": "FULL_SCOPE_VERIFIED",
                    "definition_treatment": "segmented", "source_scope_check": "verified"}
        with self.assertRaises(ValueError):
            update_qa_scope(item, {}, {})
        self.assertEqual(item["remaining"], "stale")
        update_qa_scope(item, snapshot, {})
        stamp = item["scope_granularity_review"]["reviewed_at_jst"]
        update_qa_scope(item, snapshot, {})
        self.assertEqual(item["scope_granularity_review"]["reviewed_at_jst"], stamp)
        self.assertEqual(item["remaining"], "none")
        self.assertNotIn("prior_triage", item["scope_granularity_review"])

    def test_stale_dependencies_and_semantic_holds(self):
        self.assertEqual(orchestrator.failed_dependencies("source_first_historical_r364",
                        {"source_first_manifest_r361": 1}), ["source_first_manifest_r361"])
        self.assertEqual(orchestrator.failed_dependencies("source_first_historical_r364",
                        {"source_first_manifest_r361": 0}), [])
        self.assertIn("test_source_first_r381", orchestrator.failed_dependencies(
            "source_first_pipeline", dict.fromkeys(orchestrator.TESTS, 1)))
        self.assertEqual(orchestrator.semantic_holds({}), {"jpsre": "HOLD_PROBE_NOT_COMPLETED"})
        with tempfile.TemporaryDirectory() as d, patch.object(orchestrator, "ROOT", Path(d)):
            path = Path(d) / orchestrator.AUDITS / "r377_jpsre_actions.json"
            for status, expected in [("HOLD_HTTP", {"jpsre": "HOLD_HTTP"}),
                                     ("AUTHENTICATED_CATALOG_READ", {})]:
                pipeline.dump(path, {"status": status})
                self.assertEqual(orchestrator.semantic_holds({"source_first_jpsre_live": 0}), expected)

    def test_final_readback_checks_published_revision_and_rejects_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "work"
            root.mkdir()
            remote = Path(d) / "remote.git"
            subprocess.run(["git", "init", "--bare", "-q", str(remote)], check=True)
            with patch.object(orchestrator, "ROOT", root):
                git = orchestrator.git
                git("init", "-q")
                git("config", "user.name", "R381 fixture")
                git("config", "user.email", "r381@example.invalid")
                git("remote", "add", "origin", str(remote))
                for path in (f"{orchestrator.AUDITS}/fixture.json", f"{orchestrator.OUTPUT}/fixture.jsonl",
                             orchestrator.REGISTER, orchestrator.LEDGER):
                    pipeline.put(root / path, b"fixture")
                revision, count = orchestrator.publish("test", include_raw=False)
                self.assertEqual(count, 4)
                self.assertEqual(revision, git("rev-parse", "FETCH_HEAD").decode().strip())

                def mismatched(*args):
                    if args[0] == "show":
                        return b"altered"
                    return git(*args)

                with patch.object(orchestrator, "git", side_effect=mismatched):
                    with self.assertRaisesRegex(ValueError, "remote readback mismatch"):
                        orchestrator.publish("test", include_raw=False)

    def test_sigkill_before_original_rename_resumes_from_verified_stage(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "original.csv"
            script = """
import sys, time
from pathlib import Path
from unittest.mock import MagicMock, patch
import source_first_pipeline as p
target=Path(sys.argv[1])
original=Path.replace
def replace(src, destination):
    if destination == target:
        print("receipt and staged bytes durable", flush=True)
        time.sleep(120)
    return original(src, destination)
response=MagicMock()
response.__enter__.return_value.read.return_value=b"a,b\\n"
with patch.object(Path, "replace", replace), patch.object(p.urllib.request, "build_opener") as opener:
    opener.return_value.open.return_value=response
    p.acquire({"url":"https://www.e-stat.go.jp/test","route":"official_direct",
               "allowed_hosts":["www.e-stat.go.jp"],"jpsre_unavailable_reason":"fixture"}, target)
"""
            env = {**os.environ, "PYTHONPATH": str(Path(__file__).parent)}
            with subprocess.Popen([sys.executable, "-c", script, str(target)], env=env,
                                  stdout=subprocess.PIPE, text=True) as child:
                try:
                    import select
                    self.assertTrue(select.select([child.stdout], [], [], 10)[0])
                    self.assertIn("durable", child.stdout.readline())
                finally:
                    child.kill()
                    child.wait(timeout=5)
                self.assertEqual(child.returncode, -9)
            receipt = target.with_suffix(".csv.acquisition.json")
            self.assertFalse(target.exists())
            self.assertTrue(receipt.is_file())
            with patch.object(pipeline.urllib.request, "build_opener", side_effect=AssertionError("network used")):
                raw, mode, at = pipeline.acquire({"url": "https://www.e-stat.go.jp/test"}, target)
            self.assertEqual((raw, mode, at), (b"a,b\n", "RESUMED", json.loads(receipt.read_bytes())["acquired_at_jst"]))

    def test_tcp_truncation_retries_without_saving_partial_bytes(self):
        import socketserver
        import threading
        attempts = []
        class Handler(socketserver.BaseRequestHandler):
            def handle(self):
                self.request.recv(4096)
                attempts.append(True)
                body = b"a,b\n" if len(attempts) == 2 else b"a,"
                self.request.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 4\r\n\r\n" + body)
                self.request.shutdown(socket.SHUT_RDWR)
        class Opener:
            def open(self, request, timeout):
                return original(f"http://127.0.0.1:{server.server_address[1]}", timeout=timeout)
        # Use the real HTTP handler directly, avoiding the patched opener construction.
        original_opener = pipeline.urllib.request.build_opener()
        original = original_opener.open
        with socketserver.TCPServer(("127.0.0.1", 0), Handler) as server, tempfile.TemporaryDirectory() as d:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with patch.object(pipeline.urllib.request, "build_opener", return_value=Opener()), \
                     patch.object(pipeline.time, "sleep"):
                    target = Path(d) / "original.csv"
                    data, mode, _ = pipeline.acquire(
                        {"url": "https://www.e-stat.go.jp/test", "route": "official_direct",
                         "allowed_hosts": ["www.e-stat.go.jp"], "jpsre_unavailable_reason": "fixture"}, target)
                self.assertEqual((data, mode, len(attempts)), (b"a,b\n", "DOWNLOADED", 2))
            finally:
                server.shutdown()
                thread.join(timeout=5)

    def test_filesystem_rename_failure_preserves_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "original.csv"
            pending = target.with_suffix(".csv.pending")
            receipt = target.with_suffix(".csv.acquisition.json")
            pipeline.put(pending, b"original")
            pipeline.dump(receipt, {"url": "https://www.e-stat.go.jp/test", "sha256": pipeline.sha(b"original"),
                                    "bytes": 8, "acquired_at_jst": pipeline.now()})
            target.mkdir()
            job = {"url": "https://www.e-stat.go.jp/test"}
            with self.assertRaises(IsADirectoryError):
                pipeline.acquire(job, target)
            target.rmdir()
            self.assertEqual(pipeline.acquire(job, target)[:2], (b"original", "RESUMED"))


if __name__ == "__main__":
    import io
    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(AcceptanceTest)
    )
    print(log.getvalue(), end="")
    pipeline.dump(pipeline.ROOT / "data/audits/source_first/r381_regression.json", {
        "recorded_at_jst": pipeline.now(), "tests": result.testsRun,
        "passed": result.wasSuccessful(), "log": log.getvalue(), "analysis": "NOT_RUN",
    })
    sys.exit(0 if result.wasSuccessful() else 1)
