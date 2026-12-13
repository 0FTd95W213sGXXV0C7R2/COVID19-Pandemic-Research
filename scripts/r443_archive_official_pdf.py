#!/usr/bin/env python3
"""R443: archive official PDF original bytes; never infer QA PASS from PDF availability."""
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = "https://www.stat.go.jp/data/roudou/sokuhou/4hanki/dt/pdf/2022_3sankou.pdf"
SOURCE = ROOT / "data/raw/research/r443/stat_go_jp_2022_3sankou.pdf"
RECEIPT = ROOT / "data/audits/R443_OFFICIAL_PDF_SOURCE_RECEIPT.json"
COMPARE = ROOT / "data/audits/R443_C02_4_OFFICIAL_2022_REFERENCE_30CELL_COMPARE.json"


def main():
    if SOURCE.exists() or RECEIPT.exists():
        raise FileExistsError("An existing verified R443 source must not be overwritten")
    evidence = json.loads(COMPARE.read_text(encoding="utf-8"))
    assert evidence["results"]["official_pdf_to_saved_legacy_2021_cells_exact"] if "official_pdf_to_saved_legacy_2021_cells_exact" in evidence["results"] else evidence["results"]["original_pdf_to_saved_legacy_2021_cells_exact"] == 30
    req = Request(SOURCE_URL, headers={"User-Agent": "Research original archival/1.0", "Accept": "application/pdf"})
    with urlopen(req, timeout=35) as response:
        if response.status != 200:
            raise RuntimeError(f"Unexpected official HTTP status: {response.status}")
        raw = response.read(12_000_001)
        content_type = response.headers.get("Content-Type", "")
        final_url = response.url
    if not (raw.startswith(b"%PDF-") and b"%%EOF" in raw[-4096:] and 10_000 < len(raw) < 12_000_000):
        raise ValueError("Official original does not look like a complete PDF")
    if not final_url.startswith("https://www.stat.go.jp/"):
        raise ValueError("Official URL redirect outside publisher host")
    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        pages = len(pdf)
        if pages < 1:
            raise ValueError("No PDF pages")
        page_1_text = pdf[0].get_text()
        # This only checks the presence of the independent original source, not every original cell.
        if not all(x in page_1_text for x in ("197", "222", "184")):
            raise ValueError("Expected 2021 quarter labels are absent from original")
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    SOURCE.write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != sha:
        raise ValueError("Saved bytes hash differs")
    received_at = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
    receipt = {
        "retrieved_at_jst": received_at,
        "publication_date": "2022-11-08",
        "item_id": "C02-4",
        "source_url": SOURCE_URL,
        "effective_url": final_url,
        "http_status": 200,
        "response_content_type": content_type,
        "original_bytes": len(raw),
        "original_sha256": sha,
        "pages": pages,
        "first_page_contains_2021_quarter_totals": True,
        "github_original_path": SOURCE.relative_to(ROOT).as_posix(),
        "related_visual_and_cellwise_audit": COMPARE.relative_to(ROOT).as_posix(),
        "compare_30_pdf_cells_performed_in_archive_runner": False,
        "compare_30_pdf_cells_performed_separately": True,
        "formal_item_qa": "HOLD",
        "independent_http_original_byte_sha_verified": True,
        "github_remote_sha_readback": "Performed by GitHub Actions after commit, not assumed here",
        "analysis": "NOT_RUN"
    }
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert json.loads(RECEIPT.read_text(encoding="utf-8")) == receipt
    print(json.dumps({"retrieved_at_jst": received_at, "bytes": len(raw), "sha256": sha, "pages": pages, "item_qa": "HOLD"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
