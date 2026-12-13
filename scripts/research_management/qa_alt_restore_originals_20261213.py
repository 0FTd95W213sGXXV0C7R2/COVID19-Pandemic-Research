#!/usr/bin/env python3
"""Archive ONLY new e-Stat checkpoint pages from R440's immutable Actions artifact."""
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT = ROOT / "work/qa-alternative-20261213"
ARCHIVE = ROOT / "data/raw/research/r440"
AUDIT = ROOT / "data/audits/R440_NEW_ORIGINAL_PAGE_ARCHIVE.json"
RUN_ID = 49048628215
TARGET = {
    "A03-4-estat-screening_count": "A03-4",
    "C02-4-estat-absence": "C02-4",
}
NEW_DATE = "2026-12-13"

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def main():
    if ARCHIVE.exists() or AUDIT.exists():
        raise FileExistsError("R440 originals or audit already exist; never overwrite")
    rows = []
    for name, item_id in TARGET.items():
        folder = ARTIFACT / "tasks" / name
        checkpoint = json.loads((folder / "checkpoint.json").read_text(encoding="utf-8"))
        if checkpoint["status"] != "PARTIAL":
            raise ValueError("Expected unresolved complete-publication retrieval: " + name)
        total = int(checkpoint["total_number"])
        if total <= 0:
            raise ValueError("No total-number evidence: " + name)
        new_pages = [p for p in checkpoint["pages"] if str(p.get("retrieved_at_jst","")).startswith(NEW_DATE)]
        if len(new_pages) != 3:
            raise ValueError("Unexpected newly retrieved page count; inspect source: " + name)
        expected_start = 4301 if item_id == "A03-4" else 4151
        if new_pages[0]["start"] != expected_start or any(
            a["end"] + 1 != b["start"] for a, b in zip(new_pages, new_pages[1:])
        ):
            raise ValueError("Gaps or changed first cursor: " + name)
        for page in new_pages:
            original = folder / "pages" / page["file"]
            raw = original.read_bytes()
            if digest(raw) != page["sha256"]:
                raise ValueError("Stored source page bytes differ from acquisition SHA256")
            obj = json.loads(raw)
            provenance = obj["provenance"]
            if provenance.get("retrievedAtJST") != page["retrieved_at_jst"]:
                raise ValueError("Embedded JPSRE retrieval clock mismatch")
            table = obj["data"]["GET_STATS_DATA"]["STATISTICAL_DATA"]
            info = table["RESULT_INF"]
            if (int(info["FROM_NUMBER"]), int(info["TO_NUMBER"]), int(info["TOTAL_NUMBER"])) != (
                int(page["start"]), int(page["end"]), total
            ):
                raise ValueError("Official page coordinate bounds inconsistent")
            dest = ARCHIVE / item_id / name / page["file"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, dest)
            if digest(dest.read_bytes()) != page["sha256"]:
                raise ValueError("Archive copy SHA256 mismatch")
            rows.append({
                "item_id": item_id, "task_id": name,
                "source_table_id": checkpoint["filters"]["statsDataId"],
                "page_start": page["start"], "page_end": page["end"],
                "source_total_number": total,
                "source_revision": checkpoint["table_updated"],
                "original_retrieved_at_jst": page["retrieved_at_jst"],
                "saved_path": dest.relative_to(ROOT).as_posix(),
                "saved_byte_count": len(raw),
                "saved_sha256": page["sha256"],
                "api_response_sha256_reported": page["response_sha256"],
                "independent_transport_raw_sha_verified": False,
            })
    if len(rows) != 6 or sum(r["page_end"] - r["page_start"] + 1 for r in rows) != 6000:
        raise ValueError("Expected exactly 6 new 1,000-value pages")
    recorded = {
        "recorded_at_jst": datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
        "source_workflow_run": RUN_ID,
        "source_artifact_name": "qa-alternative-49-checkpoint",
        "source_artifact_restored_without_refetch": True,
        "original_new_pages": 6,
        "new_api_values": 6000,
        "formal_QA_PASS_increment": 0,
        "new_originals": rows,
        "validation": "Saved JSON page bytes independently rehashed against original checkpoint bytes and official page bounds, then GitHub remote readback required by workflow.",
        "limitations": "These are complete acquired API pages, NOT the full research-requested item scope. Official HTTP raw transport byte hashes are not independently attested; recorded digests are local JSON snapshot bytes. Both ID-level QA decisions stay HOLD.",
        "analysis": "NOT_RUN",
    }
    AUDIT.parent.mkdir(parents=True, exist_ok=True)
    AUDIT.write_text(json.dumps(recorded, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert json.loads(AUDIT.read_text(encoding="utf-8")) == recorded
    print(json.dumps({"recorded_at_jst":recorded["recorded_at_jst"],"pages":6,"source_values":6000,"new_pass":0}, ensure_ascii=False))

if __name__ == "__main__":
    main()
