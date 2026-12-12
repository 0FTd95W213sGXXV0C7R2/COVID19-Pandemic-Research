"""Exercise valid, tampered, expired and wrong-subject detached approvals."""
import base64
import json
import subprocess
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from source_first_approval import verify_approval
from source_first_pipeline import sha


class ApprovalTest(unittest.TestCase):
    def test_signature_and_scope(self):
        at = datetime.fromisoformat("2026-12-12T20:00:00+09:00")
        payload = {"item": "FIXTURE", "evidence_sha256": "a" * 64, "decision": "APPROVE_FORMAL_ADOPTION",
                   "signer": "fixture", "issued_at_jst": "2026-12-12T19:00:00+09:00",
                   "expires_at_jst": "2026-12-12T21:00:00+09:00"}
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            private = base / "private.pem"
            message = base / "message"
            subprocess.run(["openssl", "genpkey", "-algorithm", "Ed25519", "-out", str(private)], check=True)
            pub = subprocess.check_output(["openssl", "pkey", "-in", str(private), "-pubout"])
            payload["public_key_sha256"] = sha(pub)
            message.write_bytes(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode())
            sig = subprocess.check_output(
                ["openssl", "pkeyutl", "-sign", "-inkey", str(private), "-rawin", "-in", str(message)])
        trust = {"fixture": {"items": ["FIXTURE"], "public_key_pem": pub.decode(), "public_key_sha256": sha(pub),
                              "roles": ["formal_adoption_approver"], "status": "ACTIVE",
                              "registered_at_jst": "2026-12-12T18:00:00+09:00"}}
        envelope = {"approval": payload, "signature": base64.b64encode(sig).decode()}
        for record, keys, digest, time, expected in [
            (envelope, trust, "a" * 64, at, "AUTHENTIC_SIGNATURE"),
            (envelope, {"fixture": {**trust["fixture"], "roles": []}}, "a" * 64, at, "HOLD_UNAUTHORIZED_ROLE"),
            (envelope, {"fixture": {**trust["fixture"], "registered_at_jst": "2026-12-12T19:30:00+09:00"}}, "a" * 64, at, "HOLD_SIGNER_REGISTRATION"),
            (envelope, {"fixture": {**trust["fixture"], "revoked_at_jst": "2026-12-12T20:00:00+09:00"}}, "a" * 64, at, "HOLD_REVOKED_SIGNER"),
            (envelope, {}, "a" * 64, at, "HOLD_UNTRUSTED_SIGNER"),
            (envelope, trust, "b" * 64, at, "HOLD_WRONG_SUBJECT"),
            (envelope, trust, "a" * 64, at.replace(hour=22), "HOLD_TIME"),
            ({**envelope, "signature": base64.b64encode(bytes(64)).decode()}, trust, "a" * 64, at, "HOLD_SIGNATURE"),
        ]:
            with self.subTest(expected=expected):
                self.assertEqual(verify_approval(record, keys, "FIXTURE", digest, time), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
