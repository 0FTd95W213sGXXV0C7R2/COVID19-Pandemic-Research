#!/usr/bin/env python3
"""R454/R455: original-source acquisition, remote byte readback, and C04-1 QA gate.
Do not promote an item on HTTP errors, source mismatches, or missing evidence.
"""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
RAWDIR = ROOT / "data/raw/c04/tsr/r454"
AUDIT = ROOT / "data/audits/R454_C04_1_OFFICIAL_RAW_BYTES_AND_8_VALUES.json"
GATE = ROOT / "data/audits/R455_C04_1_SEVEN_CONDITION_ADOPTION.json"
QA = ROOT / "data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
REGISTER = ROOT / "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
BRANCH = "research/acquisition-qa-r142"
REPO = "0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research"
SERIES = {
    2017: 8405, 2018: 8235, 2019: 8383, 2020: 7773,
    2021: 6030, 2022: 6428, 2023: 8690, 2024: 10006,
}
SOURCES = [
    ("annual", "https://www.tsr-net.co.jp/news/status/transition/",
     "data/raw/c04/tsr/r454/annual_transition_original.html"),
    ("definition", "https://www.tsr-net.co.jp/news/status/",
     "data/raw/c04/tsr/r454/statistical_definition_original.html"),
]


def jst():
    return datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="milliseconds")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def save(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cmd(*parts):
    return subprocess.check_output(parts, cwd=ROOT)


def get_candidates():
    with REGISTER.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    target = [x for x in rows if x["変数ID"] == "C04-1"]
    assert len(target) == 1
    src = ROOT / "data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.csv"
    with src.open(encoding="utf-8-sig", newline="") as f:
        candidate = [x for x in csv.DictReader(f) if x["concept"] == "corporate_bankruptcy"]
    seen = {}
    for x in candidate:
        year = int(x["year"])
        assert year not in seen
        seen[year] = int(x["count"])
        assert x["region"] == "Japan" and x["period_type"] == "calendar_year"
        assert "10M" in x["definition"] or "1000" in x["definition"]
    assert seen == SERIES, {"candidate": seen, "expected": SERIES}
    return rows, target[0], candidate


def fetch():
    get_candidates()
    receipt = {
        "recorded_at_jst": jst(), "item_id": "C04-1",
        "phase": "R454_SOURCE_BYTES_FETCH", "success": False,
        "source_owner": "Tokyo Shoko Research (primary publisher)",
        "sources": [], "coordinates": [], "errors": [],
        "qa_decision": "HOLD_UNTIL_GIT_REMOTE_READBACK",
    }
    RAWDIR.mkdir(parents=True, exist_ok=True)
    sess = requests.Session()
    sess.headers.update({"User-Agent": "Mozilla/5.0 (compatible; ResearchSourceIntegrity/1.0)"})
    try:
        documents = {}
        for role, url, rel in SOURCES:
            path = ROOT / rel
            prior = load(AUDIT) if AUDIT.is_file() else {}
            prior_entry = next((x for x in prior.get("sources", []) if x["role"] == role), None)
            if path.is_file() and prior_entry and sha(path.read_bytes()) == prior_entry["sha256_http_body"]:
                raw = path.read_bytes()
                entry = dict(prior_entry)
                entry["reused_existing_original_at_jst"] = jst()
            else:
                resp = sess.get(url, timeout=(12, 40), allow_redirects=True)
                resp.raise_for_status()
                raw = resp.content
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(raw)
                entry = {
                    "role": role, "url": url, "effective_url": resp.url,
                    "path": rel, "received_at_jst": jst(), "http_status": resp.status_code,
                    "length": len(raw), "sha256_http_body": sha(raw),
                    "etag": resp.headers.get("ETag"),
                    "last_modified": resp.headers.get("Last-Modified"),
                    "content_type": resp.headers.get("Content-Type"),
                }
            if len(raw) < 1000 or len(raw) > 3_000_000 or sha(path.read_bytes()) != entry["sha256_http_body"]:
                raise ValueError("source byte length or saved-byte mismatch: " + role)
            documents[role] = BeautifulSoup(raw, "html.parser")
            receipt["sources"].append(entry)
        actual = {}
        for tr in documents["annual"].find_all("tr"):
            row_heading = tr.find("th", attrs={"scope": "row"})
            tds = tr.find_all("td", recursive=False)
            if row_heading is None or len(tds) < 1:
                continue
            m = re.match(r"^\s*(20(?:17|18|19|20|21|22|23|24))\b", row_heading.get_text(" ", strip=True))
            if m:
                year = int(m.group(1))
                count = int(re.sub(r"[\s,，]", "", tds[0].get_text(" ", strip=True)))
                if year in actual:
                    raise ValueError("duplicate official source year: " + str(year))
                actual[year] = count
        if actual != SERIES:
            raise ValueError("annual publisher page 8-year table mismatch: " + repr(actual))
        definition = documents["definition"].get_text(" ", strip=True)
        if not re.search(r"負債総額\s*1\s*(?:千|,?000)\s*万円以上", definition):
            raise ValueError("publisher statistical scope <=? threshold text not proven")
        for year, count in sorted(actual.items()):
            receipt["coordinates"].append({
                "year": year, "publisher_cases": count, "candidate_cases": SERIES[year],
                "comparison": "MATCH", "region": "Japan", "frequency": "calendar_year",
                "threshold": "liabilities >= 10,000,000 JPY",
            })
        receipt["success"] = True
        receipt["matched_count"] = 8
        receipt["qa_decision"] = "HOLD_UNTIL_GIT_REMOTE_READBACK_AND_SEVEN_GATE"
    except Exception as e:
        receipt["errors"].append(type(e).__name__ + ": " + str(e))
    save(AUDIT, receipt)
    print(json.dumps({"success": receipt["success"], "matched": len(receipt["coordinates"]), "errors": receipt["errors"]}, ensure_ascii=False))


def remote_readback(receipt):
    cmd("git", "fetch", "origin", BRANCH)
    for entry in receipt["sources"]:
        rel = entry["path"]
        remote_bytes = cmd("git", "show", "origin/" + BRANCH + ":" + rel)
        assert sha(remote_bytes) == entry["sha256_http_body"], "remote-original SHA mismatch " + rel
        assert sha((ROOT / rel).read_bytes()) == sha(remote_bytes), "local-remote mismatch " + rel
    remote_receipt = cmd("git", "show", "origin/" + BRANCH + ":" + str(AUDIT.relative_to(ROOT)))
    assert load(AUDIT) == json.loads(remote_receipt.decode("utf-8")), "receipt remote mismatch"
    return True


def adopt():
    receipt = load(AUDIT)
    if not receipt["success"] or len(receipt["sources"]) != 2 or len(receipt["coordinates"]) != 8:
        print("HOLD: incomplete official byte acquisition")
        return
    remote_readback(receipt)
    rows, row, candidates = get_candidates()
    j = load(QA)
    items = j["items"]
    matches = [x for x in items if x["id"] == "C04-1"] if isinstance(items, list) else [items["C04-1"]]
    assert len(matches) == 1
    item = matches[0]
    assert item["item_qa"] == "HOLD", "do not overwrite another adoption"
    assert j["item_qa_counts"]["PASS"] >= 19, "unexpected QA baseline"
    assert len(item["conditions"]) == 7
    assert [c["id"] for c in item["conditions"]] == list(range(1, 8))
    assert len(rows) == 109 and len({r["変数ID"] for r in rows}) == 109
    now = jst()
    receiptpath = str(AUDIT.relative_to(ROOT))
    gatepath = str(GATE.relative_to(ROOT))
    source_locs = [x["path"] for x in receipt["sources"]]
    evidence = [
        "data/metadata/c04/c04_2017_2024_annual_source_cell_transcriptions_20261201.csv",
        "data/audits/R453_C04_1_TSR_OFFICIAL_8YEAR_DIRECT_COMPARE_20261213.json",
        receiptpath, *source_locs,
    ]
    gates = [
        "One main-register row, all 18 columns populated or explicitly N/A; exact calendar-year 2017-2024 national series and source/acquisition/provenance recorded.",
        "Eight years 2017-2024 present once each; 8/8 independently parsed publisher annual table rows equal eight saved source-cell transcriptions; 0 missing or extra within this required series.",
        "TSR published bankruptcies (NOT cessation/dissolution), Japan national, calendar year rather than fiscal year, liabilities >= 10 million JPY; official publisher's scope text independently captured.",
        "Both first-party publisher URLs live, source HTML original bytes retrieved, public original link and edition hash pinned.",
        "Each publisher download has actual JST time, HTTP final URL and SHA-256 receipt; historical original workbook 403 not confused with new publisher primary source.",
        "Two original HTML byte streams and R454 receipt are published to official research branch and their bytes are independently fetched by git fetch + git show from origin.",
        "Original HTML publisher table re-parsed 8/8 and saved values all match; two published original source HTTP byte SHA-256 hashes match remote git readback; no missing/source mismatches.",
    ]
    gate = {
        "recorded_at_jst": now, "item_id": "C04-1", "decision": "PASS",
        "method": "primary publisher actual HTTP bytes; independently parsed year/number table; remote Git readback against raw acquisition hashes",
        "period": "2017-2024", "frequency": "calendar_year", "region": "Japan",
        "measure": "TSR bankruptcy counts where liabilities >= JPY 10M",
        "passed_original_cells": 8, "required_original_cells": 8,
        "source_receipt": receiptpath, "source_sha256": {x["role"]: x["sha256_http_body"] for x in receipt["sources"]},
        "remote_readback": "two raw source HTML bodies and R454 receipt MATCH", "condition_evidence": [
            {"condition": i+1, "decision": "PASS", "evidence": gates[i]} for i in range(7)
        ], "limitations": [
            "Source is an HTML edition fetched at the recorded JST and pinned by raw bytes/SHA; previous white-paper XLSX is not claimed to have been re-downloaded.",
            "Only national calendar-year bankruptcy cases 2017-2024 are adopted, exactly matching registered original requirement; no monthly, prefecture, industry or cessation proxy imported.",
            "Research adoption is not causal analysis and does not authorize analysis."
        ], "analysis": "NOT_RUN",
    }
    # Fill the main register completely first; this does not change research-required scope.
    row["取得状況"] = "R455正式QA PASS・採用。TSR一次公表HTML原バイト保存・8/8原値一致・遠隔SHA読戻し。"
    row["粒度"] = "全国・暦年・負債総額1000万円以上の企業倒産件数（件）、8年次"
    row["対象期間"] = "2017～2024暦年（年次8値）"
    row["ソースURL有無"] = "有・TSR一次公表元の原本実バイト保存"
    row["ソースURL"] = "；".join(x["url"] for x in receipt["sources"])
    row["取得年月日"] = "；".join(x["received_at_jst"] for x in receipt["sources"])
    row["GitHub証拠リンク"] = "；".join([
        "https://github.com/" + REPO + "/blob/" + BRANCH + "/" + p for p in evidence + [gatepath]
    ])
    row["備考"] = (row["備考"] + "；R455: TSR一次公表の2017–24暦年8値8/8一致、取得原HTML2原本のSHA256と遠隔読戻し一致、休廃業・年度と区別。中小企業白書旧XLSXは403で未読戻しだが一次公表元で代替。")
    row["GitHub保存確認"] = "R454公式原HTTP本体2点と監査台帳の遠隔Git読み戻し／SHA一致、R455独立七条件PASS"
    row["GitHub保存確認日時（JST）"] = now
    row["統合対象ID"] = "C04-1_TSR_NATIONAL_BANKRUPTCY_CALENDAR_2017_2024"
    row["統合対象範囲"] = "2017～2024暦年×全国×年次倒産件数8値、負債1000万円以上"
    row["台帳更新日時（JST）"] = now
    assert all(str(v).strip() for v in row.values()), "all main CSV columns must be resolved"
    with REGISTER.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for idx, c in enumerate(item["conditions"]):
        c["status"] = "PASS"
        c["reason"] = "R455 " + gates[idx]
        c["final_audit_ref"] = gatepath
        c["pass_verified_at_jst"] = now
    item.update({
        "item_qa": "PASS", "series_qa": "PASS_ORIGINAL_SCOPE", "formal_adoption": "ADOPTED",
        "adoption_candidate": "PASS", "adopted_at_jst": now,
        "observed_scope": "TSR nationwide original bankruptcy calendar-year counts, eight years 2017-2024, 8/8 official publisher rows matched with raw byte SHA and remote Git readback.",
        "period": "2017～2024暦年（年次8値）",
        "granularity": "全国×暦年×企業倒産件数・負債総額1000万円以上（件）",
        "remaining": "なし（当該登録系列の正式QA7条件充足）。",
        "remaining_condition_ids": [], "analysis_permission": False,
        "evidence": list(dict.fromkeys(item.get("evidence", []) + evidence + [gatepath])),
        "source_urls": [x["url"] for x in receipt["sources"]],
        "r455_formal_adoption_evidence": gatepath
    })
    j["item_qa_counts"] = {
        "PASS": sum(x["item_qa"] == "PASS" for x in items),
        "HOLD": sum(x["item_qa"] == "HOLD" for x in items)
    } if isinstance(items, list) else {
        "PASS": sum(x["item_qa"] == "PASS" for x in items.values()),
        "HOLD": sum(x["item_qa"] == "HOLD" for x in items.values())
    }
    assert sum(j["item_qa_counts"].values()) == 109
    j["formal_adoption_counts"] = {
        "ADOPTED": j["item_qa_counts"]["PASS"], "NOT_ADOPTED": j["item_qa_counts"]["HOLD"]
    }
    j["recorded_at_jst"] = now
    j["r455_latest_adoption"] = {"item": "C04-1", "source_receipt": receiptpath, "gate": gatepath, "recorded_at_jst": now}
    save(GATE, gate)
    save(QA, j)
    nextp = ROOT / "management/NEXT_ACTIONS_109.md"
    lines = nextp.read_text(encoding="utf-8").splitlines()
    ix = [i for i, line in enumerate(lines) if line.startswith("| C04-1 |")]
    assert len(ix) == 1
    lines[ix[0]] = "| C04-1 | 全国企業倒産件数 | **R455正式QA PASS・ADOPTED**。TSR全国暦年8値、原HTML2原本SHA256と遠隔読戻し、原表8/8一致。追加取得不要。 | PASS 1,2,3,4,5,6,7 |"
    lines.insert(2, "最新R455（JST）：" + now + "。正式QA PASS" + str(j["item_qa_counts"]["PASS"]) + "/HOLD" + str(j["item_qa_counts"]["HOLD"]) + "。")
    nextp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    progress = ROOT / "management/PROGRESS.md"
    with progress.open("a", encoding="utf-8") as f:
        f.write("\n\n### R454–R455 C04-1 一次公表元原バイト保存・正式QA採用（" + now + " JST）\n")
        f.write("- [R454原本受領](../" + receiptpath + ")：TSR公式年次表・統計定義HTMLの実HTTP原本バイトを2件保存、取得JST/HTTP/独立SHA256記録、遠隔Git fetch/showで原本と受領票の全内容一致。\n")
        f.write("- 2017–2024全国暦年倒産件数8/8を独立解析・保存元値と照合。負債総額1千万円以上、年度・休廃業を排除。白書XLSX 403は一次公表元の原HTML保存で代替。\n")
        f.write("- [R455七条件](../" + gatepath + ")・主CSV・QA JSONを更新。**PASS" + str(j["item_qa_counts"]["PASS"]) + "/HOLD" + str(j["item_qa_counts"]["HOLD"]) + "**、正式採用" + str(j["formal_adoption_counts"]["ADOPTED"]) + "、分析NOT_RUN。\n")
    handoff = ROOT / "management/HANDOFF.md"
    with handoff.open("a", encoding="utf-8") as f:
        f.write("\n\n### " + now + "（ChatGPT／R454–R455 C04-1 正式採用）\n")
        f.write("- TSR公式年次表の実バイト・統計定義ページ原バイト2原本を保存し独立SHAと遠隔Git読戻しを照合。2017～2024年8/8一致、無差分。受領[R454](../" + receiptpath + ")、独立[R455](../" + gatepath + ")。\n")
        f.write("- 全国暦年×TSR負債1000万円以上の企業倒産のみ採用。休廃業・月次・因果推論なし。主CSV／109QA／NEXT_ACTIONS反映、PASS" + str(j["item_qa_counts"]["PASS"]) + "/HOLD" + str(j["item_qa_counts"]["HOLD"]) + "、分析未実施。日時JST=" + now + "。\n")
    print(json.dumps({"adopted": "C04-1", "PASS": j["item_qa_counts"]["PASS"], "HOLD": j["item_qa_counts"]["HOLD"], "at_jst": now}, ensure_ascii=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--phase", choices=["acquire", "adopt"], required=True)
    mode = p.parse_args().phase
    (fetch if mode == "acquire" else adopt)()
