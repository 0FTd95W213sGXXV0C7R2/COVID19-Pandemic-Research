#!/usr/bin/env python3
"""Independent source-PDF population-cell audit, no network request.

Input: archived MHLW 2020 finalized vital-statistics denominator original PDF.
Compare all Japanese-population cells with separately transcribed 47 prefecture
candidate JSONL by printed geographic name and PDF visual layout. Fail closed.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/raw/research/x01_1_2020_denominator/mhlw_kakutei20_13_jin.pdf"
CANDIDATE = ROOT / "data/provisional/X01_1_H01_2_2020_47PREF_MHLW_JAPANESE_DENOMINATOR_CANDIDATE_20261215.jsonl"
OUTPUT = ROOT / "data/audits/CHATGPT_X01_1_H01_2_2020_MHLW_PDF_47_CELL_INDEPENDENT_QA_20261215.json"
EXPECTED_SHA = "3d74ef55343955f72a5b0062be63112da0b9dccf3039db715ff0ce87f90aae37"
EXPECTED_NATIONAL = 123398962

def clean(s: str) -> str:
    return "".join(c for c in (s or "") if not c.isspace())

def main() -> None:
    import fitz
    date = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")
    h = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    cand = [json.loads(s) for s in CANDIDATE.read_text(encoding="utf-8").splitlines() if s.strip()]
    audit = {
        "id": "CHATGPT_X01_1_H01_2_2020_MHLW_PDF_47_CELL_INDEPENDENT_QA_20261215",
        "recorded_at_jst": date,
        "original_path": str(SOURCE.relative_to(ROOT)),
        "original_sha256": h,
        "expected_original_sha256": EXPECTED_SHA,
        "original_sha256_match": h == EXPECTED_SHA,
        "original_bytes": SOURCE.stat().st_size,
        "input_candidate": str(CANDIDATE.relative_to(ROOT)),
        "expected_47": len(cand),
        "method": "PyMuPDF independent original page-1 word-coordinate extraction, vertically group prefecture names (left x<108 pt) and the printed total population column (105<=x<167 pt). Compare exact 47 cells to separately transcribed published values, with no network calls.",
        "qa": "HOLD",
        "pdf_page_count": None,
        "matches": 0,
        "missing": [],
        "mismatches": [],
        "ambiguous": [],
        "diagnostic_word_samples": [],
        "no_new_source_downloads": True,
        "formal_109_item_source_pass_total": 92,
        "integration": "HOLD_FOR_NAMED_USE",
        "analysis": "NOT_AUTHORIZED",
        "limits": [
            "Word-coordinate QA uses independently parsed saved PDF; layout is explicitly restricted to the published prefecture total column, and neither Japanese-population scope nor year is inferred from the numeric values alone.",
            "Numerator 0003412007 scope and year/region rate compatibility still require a named-use gate.",
            "This is cell QA, not a mortality-rate or a causal analysis."
        ],
    }
    if h == EXPECTED_SHA and len(cand) == 47:
        doc = fitz.open(SOURCE)
        audit["pdf_page_count"] = len(doc)
        page = doc[0]
        audit["pdf_page_size_pt"] = [round(page.rect.width, 1), round(page.rect.height, 1)]
        words = page.get_text("words")
        audit["diagnostic_word_samples"] = [
            {"x": round(w[0], 1), "y": round(w[1], 1), "t": w[4]}
            for w in words if w[0] < 175 and 75 < w[1] < 185
        ][:90]
        # First page contains two non-overlapping tables; inspect only the
        # geographical table at left. Coordinates are PDF points, not pixels.
        usable = [w for w in words if w[1] >= 85 and w[1] < 630 and w[0] < 170]
        usable.sort(key=lambda w: (w[1] + w[3], w[0]))
        groups = []
        for w in usable:
            y = (w[1] + w[3]) / 2
            close = next((g for g in groups if abs(g["y"] - y) <= 3.0), None)
            if close is None:
                groups.append({"y": y, "words": [w]})
            else:
                close["words"].append(w)
                close["y"] = (close["y"] * (len(close["words"]) - 1) + y) / len(close["words"])
        audit["layout_group_count"] = len(groups)
        used = []
        for item in cand:
            name = clean(item["prefecture_name"].replace("県", "").replace("府", "").replace("都", "")) if item["prefecture_code"] not in ("01000",) else "北海道"
            # For prefectures, the PDF drops suffix except 北海道; known
            # printing convention checked against left column and original
            # row position. 京都/大阪 etc are plain printed names.
            if item["prefecture_code"] == "14000":
                name = "神奈川"
            hits = []
            for g in groups:
                label_words = [w for w in g["words"] if 42 <= w[0] < 107]
                label = clean("".join(str(w[4]) for w in sorted(label_words, key=lambda w: w[0])))
                if label != name:
                    continue
                # Force numeric column to be separate from label and sex cells.
                numeric_words = [w for w in g["words"] if 105 <= w[0] < 168]
                token = clean("".join(str(w[4]) for w in sorted(numeric_words, key=lambda w: w[0])))
                digits = "".join(c for c in token if c.isdigit())
                hits.append({"pdf_y": round(g["y"], 2), "label": label, "raw_total_col": token, "numeric": int(digits) if digits else None})
            if len(hits) == 1:
                v = hits[0]
                if v["numeric"] == item["mhlw_japanese_population_2020"]:
                    audit["matches"] += 1
                else:
                    audit["mismatches"].append({"code": item["prefecture_code"], "prefecture": item["prefecture_name"], "expected": item["mhlw_japanese_population_2020"], "source": v})
                used.append(item["prefecture_code"])
            elif not hits:
                audit["missing"].append({"code": item["prefecture_code"], "prefecture": item["prefecture_name"], "expected": item["mhlw_japanese_population_2020"]})
            else:
                audit["ambiguous"].append({"code": item["prefecture_code"], "prefecture": item["prefecture_name"], "source_hypotheses": hits})
        audit["prefecture_source_total"] = sum(x["mhlw_japanese_population_2020"] for x in cand)
        audit["national_source_total_expected"] = EXPECTED_NATIONAL
        audit["national_prefecture_sum_exact"] = audit["prefecture_source_total"] == EXPECTED_NATIONAL
        audit["matched_unique_codes"] = len(set(used))
        if not (audit["mismatches"] or audit["missing"] or audit["ambiguous"]) and audit["matches"] == 47 and audit["national_prefecture_sum_exact"]:
            audit["qa"] = "PASS_BOUNDED_ORIGINAL_PDF_47_JAPANESE_PREF_POPULATION_CELLS"
        else:
            audit["qa"] = "HOLD_LAYOUT_OR_CELL_MISMATCH"
    else:
        audit["qa"] = "HOLD_ORIGINAL_DIGEST_OR_COUNTS"
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: audit[k] for k in ["qa", "matches", "missing", "mismatches", "ambiguous", "original_sha256_match"]}, ensure_ascii=False)[:9000])
    if h != EXPECTED_SHA:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
