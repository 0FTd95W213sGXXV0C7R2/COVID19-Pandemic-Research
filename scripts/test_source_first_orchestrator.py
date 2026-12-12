"""Regression checks for the source-first acquisition and checkpoint boundary."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import source_first_pipeline as pipeline


class SourceFirstBoundaryTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        apply_root = patch.object(pipeline, "ROOT", self.root)
        apply_root.start()
        self.addCleanup(apply_root.stop)

    def test_failed_format_cannot_certify_a_candidate(self):
        contracts = {
            "csv": {"encoding": "utf-8", "expected_rows": 2, "expected_cells": 2},
            "xlsx": {"metadata": {}},
            "pdf": {"expected_pages": 1, "expected_terms": {}},
            "ocr": {"expected_pages": 1, "expected_terms": []},
            "html": {"encoding": "utf-8", "expected_terms": ["required"]},
            "api_wrapper": {"receipts": [{"receipt": "expected"}]},
        }
        data = b"not the requested document"
        for name, contract in contracts.items():
            with self.subTest(format=name):
                raw = f"data/raw/{name}"
                pipeline.put(self.root / raw, data)
                result = pipeline.run({
                    "id": name, "raw": raw, "format": name, "url": None,
                    "sha256": pipeline.sha(data), "acquired_at_jst": None, **contract,
                })
                self.assertEqual(result["technical"], "HOLD")
                self.assertEqual(result["research_qa"], "HOLD")
                self.assertFalse(result["formal_adoption"])
                self.assertNotIn("output", result)

    def test_download_checkpoint_resumes_and_rejects_tampering(self):
        job = {
            "url": "https://www.e-stat.go.jp/fixture",
            "allowed_hosts": ["www.e-stat.go.jp"],
            "route": "official_direct",
            "jpsre_unavailable_reason": "synthetic fixture",
        }
        path = self.root / "data/raw/fixture"
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b"a,b\n"
        with patch.object(pipeline.urllib.request, "build_opener") as opener:
            opener.return_value.open.return_value = response
            first = pipeline.acquire(job, path)
            second = pipeline.acquire(job, path)
            self.assertEqual(first[1], "DOWNLOADED")
            self.assertEqual(second, (first[0], "RESUMED", first[2]))
            opener.assert_called_once()
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "integrity"):
                pipeline.acquire(job, path)

    def test_catalog_failure_does_not_block_unrelated_job(self):
        job = {"id": "later", "technical": "PASS"}
        with patch.object(pipeline, "run", return_value=job) as run:
            results = pipeline.run_batch({"jobs": [
                {"id": "blocked", "catalog_job": "missing"},
                {"id": "later"},
            ]})
        self.assertEqual([row["technical"] for row in results], ["HOLD", "PASS"])
        self.assertEqual(run.call_count, 1)
        checkpoint = self.root / "data/audits/source_first/batch.json"
        self.assertEqual(json.loads(checkpoint.read_bytes())["results"], results)


if __name__ == "__main__":
    unittest.main()
