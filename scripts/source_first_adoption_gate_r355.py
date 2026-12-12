"""R355: evidence-linked, fail-closed adoption assessment (no status mutation)."""
import json, hashlib, csv, io
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
GATE = ROOT / "data/audits/source_first/research_gate.json"
REGISTER = ROOT / "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
AUTH = ROOT / "data/requests/source_first_adoption_authorizations.json"
OUTPUT = ROOT / "data/audits/source_first/adoption_gate_r355.json"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def assess(item, evidence_links, authorization, ledger_hash):
    conditions = item["conditions"]
    statuses = {c["id"]: c["status"] for c in conditions}
    if set(statuses) != set(range(1,8)) or any(statuses[i] != "PASS" for i in range(1,8)):
        return "HOLD_QA"
    if item["item_qa"] != "PASS":
        return "HOLD_QA"
    if not evidence_links:
        return "HOLD_EVIDENCE"
    if not authorization:
        return "HOLD_AUTHORIZATION"
    if (authorization.get("item_id") != item["id"]
        or authorization.get("ledger_sha256") != ledger_hash
        or authorization.get("approved") is not True
        or not authorization.get("approved_at_jst")
        or not authorization.get("approver")
        or authorization.get("evidence_sha256") != digest(json.dumps(sorted(evidence_links), ensure_ascii=False).encode("utf-8"))):
        return "HOLD_AUTHORIZATION"
    return "ELIGIBLE_FOR_ADOPTION"

def main():
    ledger_raw = LEDGER.read_bytes()
    ledger_hash = digest(ledger_raw)
    ledger = json.loads(ledger_raw)
    gate = json.loads(GATE.read_bytes())
    register_raw = REGISTER.read_bytes()
    assert gate["ledger_sha256"] == ledger_hash, "ledger differs from research QA gate"
    assert gate["register_sha256"] == digest(register_raw), "register differs from research QA gate"
    rows = list(csv.DictReader(io.StringIO(register_raw.decode("utf-8-sig"), newline="")))
    by_id = {r["変数ID"]: r for r in rows}
    items = ledger["items"]
    assert len(items) == len(rows) == len(by_id) == 109
    assert set(by_id) == {i["id"] for i in items}
    authorizations = {}
    if AUTH.exists():
        payload = json.loads(AUTH.read_bytes())
        assert payload.get("schema_version") == 1
        assert isinstance(payload.get("authorizations"), list)
        for a in payload["authorizations"]:
            assert a["item_id"] in by_id and a["item_id"] not in authorizations
            authorizations[a["item_id"]] = a
    results = []
    for item in items:
        row = by_id[item["id"]]
        links = [s.strip() for s in row["GitHub証拠リンク"].split("；") if s.strip()]
        decision = assess(item, links, authorizations.get(item["id"]), ledger_hash)
        results.append({"id":item["id"],"existing_qa":item["item_qa"],
                        "condition_statuses":{str(c["id"]):c["status"] for c in item["conditions"]},
                        "evidence_link_count":len(links),"authorization_present":item["id"] in authorizations,
                        "decision":decision,"formal_adoption":item["formal_adoption"],"analysis_permission":False})
    assert len(results) == 109
    assert all(x["formal_adoption"] == "NOT_ADOPTED" for x in results), "unexpected existing adopted state"
    assert all(not x["analysis_permission"] for x in results)
    # Validate real HOLD and inherited PASS are not promoted.
    assert any(i["item_qa"] == "PASS" for i in items)
    assert all(r["decision"] == "HOLD_QA" for r in results if r["existing_qa"] == "PASS")
    # Synthetic full-PASS fixture demonstrates evidence, authorization, provenance checks.
    sample = {"id":"SYNTHETIC","item_qa":"PASS","conditions":[{"id":n,"status":"PASS"} for n in range(1,8)]}
    links = ["https://example.invalid/evidence"]
    h = digest(json.dumps(sorted(links),ensure_ascii=False).encode("utf-8"))
    good = {"item_id":"SYNTHETIC","ledger_sha256":ledger_hash,"approved":True,"approved_at_jst":"2026-12-12T18:00:00+09:00","approver":"synthetic-test","evidence_sha256":h}
    assert assess(sample,links,good,ledger_hash) == "ELIGIBLE_FOR_ADOPTION"
    assert assess(sample,[],good,ledger_hash) == "HOLD_EVIDENCE"
    assert assess(sample,links,None,ledger_hash) == "HOLD_AUTHORIZATION"
    assert assess(sample,links,{**good,"evidence_sha256":"invalid"},ledger_hash) == "HOLD_AUTHORIZATION"
    assert assess({**sample,"conditions":[{"id":n,"status":"PASS_INHERITED"} for n in range(1,8)]},links,good,ledger_hash) == "HOLD_QA"
    out = {"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
           "input_ledger_sha256":ledger_hash,"input_register_sha256":digest(register_raw),
           "authorization_input":"PRESENT" if AUTH.exists() else "ABSENT",
           "counts":{state:sum(r["decision"] == state for r in results) for state in ("HOLD_QA","HOLD_EVIDENCE","HOLD_AUTHORIZATION","ELIGIBLE_FOR_ADOPTION")},
           "items":results,"synthetic_checks":5,"formal_adoption_mutated":False,"analysis":"NOT_RUN"}
    OUTPUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
