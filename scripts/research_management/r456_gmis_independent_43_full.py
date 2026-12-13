#!/usr/bin/env python3
"""R456: independently recheck every R330 G-MIS source coordinate without redownloading.

Official-source values, publication scope and missingness are preserved; a
technical equality check never upgrades A04-1/A04-3 to research PASS.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_r327_gmis_direct import reader, header, col, METRICS, digest

REPO = "0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research"
BRANCH = "research/acquisition-qa-r142"
MANIFEST = ROOT / "data/metadata/mhlw/gmis_all_snapshots_manifest.json"
CANDIDATE = ROOT / "data/metadata/mhlw/gmis_bed_candidate_cells_r330.csv"
R330 = ROOT / "data/audits/R330_SOURCE_FIRST_GMIS.json"
DOT = ROOT / "data/audits/DOT_GMIS_MISSING_FACILITY_CODE_ACCEPTANCE_20261212.json"
OUT = ROOT / "data/audits/R456_GMIS_43_SNAPSHOT_348642_INDEPENDENT_DIRECT_COMPARE.json"
QA = ROOT / "data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json"
REGISTER = ROOT / "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
PROGRESS = ROOT / "management/PROGRESS.md"
HANDOFF = ROOT / "management/HANDOFF.md"
NEXT = ROOT / "management/NEXT_ACTIONS_109.md"


def now_jst():
    return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds")


def safe_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def key_of(path, idx, metric):
    return (path, idx, metric)


def original_map(manifest):
    records = {}
    sources = []
    statuses = Counter()
    no_code = []
    prefectures = {}
    for entry in sorted(manifest["results"], key=lambda x: x["snapshot_date"]):
        if entry.get("status") != "downloaded":
            continue
        path = ROOT / entry["local_path"]
        assert path.is_file(), f"source missing: {path}"
        hsh = digest(path)
        assert hsh == entry["sha256"], f"original SHA mismatch: {path}"
        rows, enc = reader(path)
        hi, heads = header(rows)
        pi, ci, si, di = [col(heads, k) for k in ("都道府県", "医療機関コード", "報告状況", "実績日")]
        ni = next(i for i, v in enumerate(heads) if ("医療機関名" in v or "施設名" in v))
        measures = [(m, col(heads, alt)) for m, alt in METRICS]
        row_count = 0
        pref = set()
        for idx, line in enumerate(rows[hi+1:], hi+2):
            if not line or not line[0].strip().isdigit():
                continue
            row_count += 1
            assert len(line) > max([pi, ci, si, di, ni] + [i for _, i in measures])
            pref.add(line[pi].strip())
            status = line[si].strip()
            statuses[status] += 1
            if not line[ci].strip():
                no_code.append({"source_path": entry["local_path"], "source_row": idx,
                                "snapshot": entry["snapshot_date"],
                                "facility_name": line[ni].strip(), "report_status": status})
            for metric, ix in measures:
                key = key_of(entry["local_path"], idx, metric)
                assert key not in records, f"duplicate original coordinate {key}"
                raw = line[ix]
                records[key] = (
                    entry["snapshot_date"], line[pi].strip(),
                    line[ci].strip(), status, line[di].strip(),
                    raw, line[ni].strip(), heads[ix],
                )
        assert row_count == entry["data_record_count"], (entry["snapshot_date"], row_count, entry["data_record_count"])
        prefectures[entry["snapshot_date"]] = sorted(pref)
        sources.append({"path": entry["local_path"], "snapshot": entry["snapshot_date"],
                        "sha256_original": hsh, "facility_rows": row_count,
                        "header_encoding": enc})
    return records, sources, statuses, no_code, prefectures


def audit():
    stamp = now_jst()
    record = {
        "recorded_at_jst": stamp,
        "audit_id": "R456", "items": ["A04-1", "A04-3"],
        "status": "HOLD_TECHNICAL_UNVERIFIED",
        "scope": "43 MHLW G-MIS dated official CSV snapshots; every source logical record and all 3 metrics",
        "method": "independent raw official CSV traversal with strict source row+metric coordinates, versus committed R330 96 MB candidate; all original SHA-256 rehashed; no new network retrieval",
        "candidate_path": str(CANDIDATE.relative_to(ROOT)),
        "candidate_original_reference": "data/audits/R330_SOURCE_FIRST_GMIS.json",
        "fixture": str(DOT.relative_to(ROOT)),
        "errors": [], "limited_to_technical_check": True,
        "item_qa": "HOLD", "formal_adoption": "NOT_ADOPTED",
    }
    try:
        manifest = safe_json(MANIFEST)
        r330 = safe_json(R330)
        fixture = safe_json(DOT)
        assert manifest["downloaded_count"] == 43
        originals, source_meta, original_status, no_code, pref = original_map(manifest)
        assert len(source_meta) == 43 and len(originals) == 348642
        assert len(no_code) == 50
        assert len({(r["source_path"], r["source_row"]) for r in no_code}) == 50
        assert r330["status"] == "PASS_TECHNICAL_ONLY"
        assert len(originals) == r330["cells"] and sum(x["facility_rows"] for x in source_meta) == r330["rows"]
        assert digest(CANDIDATE) == r330["candidate_sha256"]
        expected_source_hashes = {s["path"]: s["sha256"] for s in r330["sources"]}
        assert len(expected_source_hashes) == 43
        assert all(expected_source_hashes[s["path"]] == s["sha256_original"] for s in source_meta)
        actual_count, mismatches, extra, duplicate, missing_metric_count = 0, [], [], [], Counter()
        seen = set()
        blank_code_keys = set()
        candidate_status = Counter()
        with CANDIDATE.open(encoding="utf-8-sig", newline="") as handle:
            dr = csv.DictReader(handle, strict=True)
            required = ["snapshot","prefecture","facility_code","report_status","observation_date",
                        "indicator","raw_value","source_path","source_row","status",
                        "facility_name","source_sha256","source_column","value","unit"]
            assert dr.fieldnames == required, "unexpected R330 source-first header"
            for row in dr:
                actual_count += 1
                key = key_of(row["source_path"], int(row["source_row"]), row["indicator"])
                if key in seen:
                    duplicate.append(key)
                    continue
                seen.add(key)
                orig = originals.pop(key, None)
                if orig is None:
                    if len(extra) < 15:
                        extra.append(key)
                    missing_metric_count["extra"] += 1
                    continue
                source_datetime, prefecture, code, report, obs, raw, name, source_column = orig
                candidate_status[row["report_status"]] += 1
                if not code:
                    blank_code_keys.add(key)
                compare = (
                    row["snapshot"], row["prefecture"].strip(), row["facility_code"].strip(),
                    row["report_status"].strip(), row["observation_date"].strip(),
                    row["raw_value"], row["facility_name"].strip(), row["source_column"].strip()
                )
                valid_numeric = raw.strip().isdigit() and report == "報告済み"
                expected_value = str(int(raw.strip())) if valid_numeric else ""
                should_unit = "人" if row["indicator"] == "inpatient" else "床"
                if (compare != orig or row["source_sha256"] != expected_source_hashes[row["source_path"]]
                        or row["status"] != "candidate_not_adopted"
                        or row["value"] != expected_value or row["unit"] != should_unit):
                    if len(mismatches) < 20:
                        mismatches.append({"coordinate": key, "observed": compare, "expected": orig,
                                           "value": row["value"], "expected_value": expected_value})
                    missing_metric_count["mismatch"] += 1
        assert not originals, f"candidate missing original cells: {len(originals)}"
        assert not extra and not duplicate and not mismatches, (
            f"source mismatch extras={len(extra)} duplicated={len(duplicate)} mismatches={len(mismatches)}"
        )
        assert actual_count == 348642 and len(seen) == 348642
        assert len(blank_code_keys) == 150
        assert len(fixture["rows"]) == 50
        assert original_status["報告済み"] == 113049 and original_status["未報告"] == 3165
        assert {s for s in pref if "茨城県" not in pref[s]} == {
            "2023-11-01", "2023-12-06", "2024-01-03", "2024-02-07", "2024-03-06"
        }, "missing prefecture scope changed; investigate rather than passing"
        record.update({
            "status": "PASS_TECHNICAL_ONLY", "source_manifest": str(MANIFEST.relative_to(ROOT)),
            "source_sha256_verified": 43, "candidate_sha256": digest(CANDIDATE),
            "candidate_rows": actual_count, "source_rows": sum(x["facility_rows"] for x in source_meta),
            "compared_coordinates": actual_count, "missing_coordinates": 0, "extra_coordinates": 0,
            "duplicate_coordinates": 0, "value_mismatches": 0,
            "facility_code_blank_rows_retained": len(no_code),
            "blank_code_indicator_cells_retained": len(blank_code_keys),
            "report_status_rows": dict(original_status), "candidate_report_status_cells": dict(candidate_status),
            "sources": source_meta,
            "missing_prefecture": {
                "prefecture": "茨城県",
                "snapshot_dates": sorted(s for s in pref if "茨城県" not in pref[s]),
                "interpretation": "Missing publication rows, NOT zero inpatients or zero ready beds",
            },
            "unreported_interpretation": "Values on a row marked 未報告 may be older than the labeled snapshot and must not be counted as contemporaneous",
            "differentiated_indicators": {
                "inpatient": "新型コロナ陽性の入院中患者数（人）",
                "immediate": "即応病床数（床）",
                "secured": "確保病床数（床）; NOT a substitute for immediate",
            },
            "known_scope_limits": [
                "43 dated published snapshots are not daily or weekly complete observations",
                "Official G-MIS covered hospitals with secured beds under prefecture plans; other institutions and temporary facilities excluded",
                "Ibaraki prefecture not printed in final five snapshots; no zero fill or extrapolation",
                "Unreported 3165 facility-snapshots do not give contemporaneous patient/bed observations",
                "Cannot promote national all-facility/day research item without external scope provenance and seven independent QA conditions",
            ],
        })
    except Exception as exc:
        record["errors"].append(f"{type(exc).__name__}: {str(exc)}")
    save_json(OUT, record)
    print(json.dumps({k: record.get(k) for k in (
        "status","compared_coordinates","facility_code_blank_rows_retained",
        "blank_code_indicator_cells_retained","errors"
    )}, ensure_ascii=False))
    if record["status"] != "PASS_TECHNICAL_ONLY":
        raise SystemExit(1)


def integrate():
    report = safe_json(OUT)
    assert report["status"] == "PASS_TECHNICAL_ONLY"
    assert report["source_sha256_verified"] == 43 and report["compared_coordinates"] == 348642
    subprocess.run(["git","fetch","origin",BRANCH],check=True,cwd=ROOT)
    remote = subprocess.check_output(["git","show",f"origin/{BRANCH}:{OUT.relative_to(ROOT)}"],cwd=ROOT)
    assert json.loads(remote) == report, "Git remote readback of R456 audit failed"
    stamp = now_jst()
    j = safe_json(QA)
    assert j["item_qa_counts"] == {"PASS":20,"HOLD":89}, "simultaneous QA change; reconcile before editing"
    items = j["items"]
    for ident in ("A04-1", "A04-3"):
        item = next(x for x in items if x["id"] == ident) if isinstance(items,list) else items[ident]
        assert item["item_qa"] == "HOLD" and item["formal_adoption"] == "NOT_ADOPTED"
        item["evidence"] = list(dict.fromkeys(item["evidence"] + [str(OUT.relative_to(ROOT))]))
        item["r456_independent_evidence"] = {
            "recorded_at_jst": stamp,
            "audit": str(OUT.relative_to(ROOT)),
            "source_originals_sha_verified": 43,
            "cells_compared": 348642,
            "blank_code_rows_recovered": 50,
            "blank_code_cells_recovered": 150,
            "item_qa": "HOLD",
            "remaining": "Official publication covers only 43 snapshots, final five exclude Ibaraki, unreported cases 3165 have prior-stale-value risk; seven-condition required scope not met",
        }
        item["bounded_new_check"] = "R456 fresh independent original-to-R330 comparison 348642/348642, 43 source SHA verified, 50 blank-code facility rows restored, 150 indicators checked; semantic/date/coverage scope HOLD."
        for c in item["conditions"]:
            if c["id"] in (3, 4, 5, 6, 7) and c["status"] != "PASS":
                c["status"] = "VERIFIED_FOR_OBSERVED_SUBSET"
                c["reason"] = (
                    "R456 source-first 43 saved original G-MIS CSVs, 348642/348642 exact source-row-value-key pairs,"
                    " GitHub audit readback confirmed. Limited to published 43 snapshots; source/observation time,"
                    " missing Ibaraki 5 dates, and unreported rows not research-scope complete."
                )
        item["remaining"] = (
            "R456 technical source-vs-candidate 348642/348642 exact, blank facility IDs 50 rows retained."
            " Research item scope remains HOLD: 43 irregular snapshots only, Ibaraki not reported in final five dates,"
            " unreported 3165 stale-value risk; requirements of full period/regions/meaning must be met."
        )
        item["remaining_condition_ids"] = [1, 2, 3, 4, 5, 6, 7]
    assert j["item_qa_counts"] == {"PASS":20,"HOLD":89}
    save_json(QA, j)
    with REGISTER.open(encoding="utf-8-sig", newline="") as h:
        rd = csv.DictReader(h)
        keys = list(rd.fieldnames)
        rows = list(rd)
    assert len(rows) == 109 and len(set(r["変数ID"] for r in rows)) == 109
    for row in rows:
        if row["変数ID"] not in ("A04-1","A04-3"):
            continue
        row["取得状況"] += "；R456原本43件対R330候補348642座標技術全件一致（正式QA HOLD）"
        row["備考"] += "；R456 施設コード空欄50行・150指標を保持、茨城県末尾5時点原表未掲載、未報告3165施設時点は旧数値を現時点値に変換しない。"
        link = "https://github.com/" + REPO + "/blob/" + BRANCH + "/" + str(OUT.relative_to(ROOT))
        if link not in row["GitHub証拠リンク"]:
            row["GitHub証拠リンク"] += "；" + link
        row["台帳更新日時（JST）"] = stamp
    with REGISTER.open("w",encoding="utf-8",newline="") as h:
        w=csv.DictWriter(h,fieldnames=keys,lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    next_lines = NEXT.read_text(encoding="utf-8").splitlines()
    for ident in ("A04-1","A04-3"):
        idx=[i for i,l in enumerate(next_lines) if l.startswith("| "+ident+" |")]
        assert len(idx)==1,ident
        next_lines[idx[0]]=(
            f"| {ident} | "+("COVID-19実入院患者数" if ident=="A04-1" else "即応病床数")+
            " | R456で原本43件SHA確認、R330修正版348642/348642座標一致、施設コード空欄50行/150セル復旧・GitHub読み戻し。"
            " **追加取得の必要性は原本範囲不足（末尾5公表時点の茨城、未報告値・期間・対象施設）に限定**。"
            " 異なる集計系列の単純補完不可、7条件はHOLD維持。 | 1,2,3,4,5,6,7 |"
        )
    NEXT.write_text("\n".join(next_lines)+"\n", encoding="utf-8")
    with PROGRESS.open("a",encoding="utf-8") as h:
        h.write(
            "\n\n### R456 G-MIS A04-1/3の欠落50施設行を含む全43原表照合（"+stamp+" JST）\n"
            "- [R456独立監査](../"+str(OUT.relative_to(ROOT))+") を保存後GitHubから読戻し。"
            " MHLW公式CSV43ファイルの保存原バイトSHA-256を全件再計算、"
            " 既存R330正規化348642座標を原本行番号・指標・値・報告区分で**348642/348642一致**。"
            "施設コード空欄50行・150指標を落とさず保持。重複・欠落・余剰・原値差0。\n"
            "- 原本内の未報告3165施設時点は旧入力数値の場合があり、報告済みとして扱わない。"
            "最終5時点は茨城県掲載なし。43不規則公表時点は連続日次・全国全施設系列と同義でない。"
            "**A04-1/A04-3は7条件HOLD継続、正式PASS20/HOLD89、分析NOT_RUN。**"
            "対象44件目を捏造せず、原本不足・意味差だけを次工程に残す。\n"
        )
    with HANDOFF.open("a",encoding="utf-8") as h:
        h.write(
            "\n\n### "+stamp+"（ChatGPT／R456 G-MIS原本全件 vs 正規化候補）\n"
            "- [R456監査](../"+str(OUT.relative_to(ROOT))+") 原本43 SHA再照合、"
            "原表行×指標348642/348642、空欄施設コード50行・150座標含む、重複・欠落・値差0。"
            "遠隔Git readback合格。保存済みR330の再抽出は省略。\n"
            "- 未報告3165施設時点と末尾5時点茨城未掲載の範囲は残り、"
            "A04-1/3はHOLD維持。次回は公式別系列との版・地域・対象施設境界を明示して"
            "全要求範囲を照合し、7条件全PASS時だけ採用する。"
            "累計PASS20/HOLD89、分析未実施。記録JST="+stamp+"。\n"
        )
    print(json.dumps({"jst":stamp,"source_coordinates":348642,"QA_PASS":20,"QA_HOLD":89,"integrated":True},ensure_ascii=False))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--phase",choices=("audit","integrate"),required=True)
    action=p.parse_args().phase
    audit() if action=="audit" else integrate()
