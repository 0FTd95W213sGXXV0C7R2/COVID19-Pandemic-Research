"""Validate detached Ed25519 approval signatures without applying adoption."""
import base64
import binascii
import json
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

from source_first_pipeline import sha


def verify_approval(envelope, trust, item, evidence_sha256, at):
    try:
        payload = envelope["approval"]
        if payload["item"] != item or payload["evidence_sha256"] != evidence_sha256:
            return "HOLD_WRONG_SUBJECT"
        if payload["decision"] != "APPROVE_FORMAL_ADOPTION":
            return "HOLD_WRONG_DECISION"
        issued = datetime.fromisoformat(payload["issued_at_jst"])
        expires = datetime.fromisoformat(payload["expires_at_jst"])
        if any(t.strftime("%z") != "+0900" for t in (issued, expires)) or not issued <= at < expires:
            return "HOLD_TIME"
        signer = trust.get(payload["signer"])
        if not signer or item not in signer["items"]:
            return "HOLD_UNTRUSTED_SIGNER"
        if "formal_adoption_approver" not in signer.get("roles", []):
            return "HOLD_UNAUTHORIZED_ROLE"
        if signer.get("status") != "ACTIVE":
            return "HOLD_INACTIVE_SIGNER"
        registered = datetime.fromisoformat(signer["registered_at_jst"])
        if registered.strftime("%z") != "+0900" or registered > issued:
            return "HOLD_SIGNER_REGISTRATION"
        if signer.get("revoked_at_jst"):
            revocation = datetime.fromisoformat(signer["revoked_at_jst"])
            if revocation.strftime("%z") != "+0900" or revocation <= at:
                return "HOLD_REVOKED_SIGNER"
        public_key = signer["public_key_pem"].encode()
        if sha(public_key) != signer["public_key_sha256"] or payload.get("public_key_sha256") != sha(public_key):
            return "HOLD_TRUST_HASH"
        signature = base64.b64decode(envelope["signature"], validate=True)
        if len(signature) != 64:
            return "HOLD_SIGNATURE"
        content = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        with tempfile.TemporaryDirectory() as directory:
            key = Path(directory) / "key.pem"
            message = Path(directory) / "message"
            detached = Path(directory) / "signature"
            for path, data in ((key, public_key), (message, content), (detached, signature)):
                path.write_bytes(data)
            proc = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(key), "-rawin",
                 "-in", str(message), "-sigfile", str(detached)],
                capture_output=True, timeout=10, check=False,
            )
        return "AUTHENTIC_SIGNATURE" if proc.returncode == 0 else "HOLD_SIGNATURE"
    except (KeyError, TypeError, ValueError, binascii.Error, OSError, subprocess.TimeoutExpired):
        return "HOLD_INVALID_RECORD"


def item_approval(root, item, at):
    key = item["id"]
    path = root / "data/requests/formal_approval_trust.json"
    docket = root / "data/requests/formal_approval_envelopes.json"
    if not path.is_file() or not docket.is_file():
        return "HOLD_NO_APPROVAL_REGISTRY"
    record = json.loads(docket.read_bytes()).get(key)
    evidence = item.get("source_first_verified_evidence")
    if not record or not evidence:
        return "HOLD_NO_BOUND_APPROVAL"
    evidence_digest = sha(json.dumps(evidence, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())
    return verify_approval(record, json.loads(path.read_bytes()), key, evidence_digest, at)
