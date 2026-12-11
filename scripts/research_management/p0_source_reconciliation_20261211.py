"""Reconcile three bounded P0 source groups using locally preserved source bytes."""
import csv
import hashlib
import json
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from acquisition_qa import AUDITS, JST, write_json
from sample_audit import make_plan

STAMP = datetime.now(JST).isoformat(timespec="seconds")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def audit(name, value):
    write_json(AUDITS / f"CODEX_P0_{name}_20261211.json",
               {"recorded_at_jst": STAMP, **value, "item_qa": "HOLD"})


def h05():
    source = Path("data/raw/h05/mhlw_fy2017_kekka1.pdf")
    tables = Path("data/raw/h05/mhlw_fy2017_H29toukei.pdf")
    get_text = lambda p: unicodedata.normalize("NFKC", subprocess.check_output(
        ["pdftotext", "-layout", str(p), "-"], text=True))
    page, body = next((i, p) for i, p in enumerate(get_text(source).split("\f"), 1)
                      if "乳児の健康診査の実施状況" in p and "幼児の健康診査の年次推移" in p)
    inf, child = body.split("表4 幼児の健康診査の年次推移")
    assert "29(2017)年度" in inf and "( '17)" in child
    infant_rates = next(re.findall(r"\d{2}\.\d", x) for x in inf.splitlines() if "受 診 率" in x)
    rates = infant_rates + [re.findall(r"\d{2}\.\d", x)[-1] for x in child.splitlines() if "受 診 率" in x]
    broad = get_text(tables)
    toc = broad.split("\f", 1)[0]
    assert all(x in toc for x in ("妊娠届出", "常勤保健師数", "がん検診"))
    assert "乳幼児" not in toc and "健康診査対象人員" not in broad
    reference = json.loads((AUDITS / "CODEX_P0_H05_5_2017_RATE_RESULT_20261211.json").read_text())
    assert len(rates) == len(reference["rows"]) == 7
    rows = [{**r, "fy2017_publication": v, "match_first_vs_reprint": v == r["original"]}
            for r, v in zip(reference["rows"], rates)]
    assert all(r["match_first_vs_reprint"] for r in rows)
    audit("H05_5_FIRST_PUBLICATION", {
        "item": "H05-5", "source": str(source), "source_sha256": sha(source), "page": page,
        "publication_url": "https://www.mhlw.go.jp/toukei/saikin/hw/c-hoken/17/index.html",
        "rows": rows, "matched": 7, "supplement": str(tables), "supplement_sha256": sha(tables),
        "denominator": "公表率は一般健康診査受診実人員÷健康診査対象人員。計数不詳の市区町村を除外。",
        "remaining": "同概況の地域別附表には乳幼児健診の地域分母なし。別表の対象人員、除外自治体、2018–2024年度の定義接続が必要。",
    })


def tsr():
    manifest_path = AUDITS / "R241_C04_4_MONTHLY_COVERAGE.json"
    manifest = json.loads(manifest_path.read_text())
    monthly = defaultdict(dict)
    inputs = []
    for f in manifest["files"]:
        path = f["path"]
        assert subprocess.check_output(["git", "hash-object", path], text=True).strip() == f["sha"]
        inputs.append({"path": path, "sha256": sha(path)})
        for line in Path(path).read_text().splitlines():
            r = json.loads(line)
            if r["item"] != "C04-4" or not re.fullmatch(r"20(?:1[7-9]|2[01])-\d\d", r.get("period", "")):
                continue
            assert r["unit"] == "件" and r["geography"] in {"Japan", "全国"} and type(r["value"]) is int
            old = monthly[r["period"]].setdefault(r["industry"], r["value"])
            assert old == r["value"]
    assert set(monthly) == {f"{y}-{m:02}" for y in range(2017, 2022) for m in range(1, 13)}
    sets = {frozenset(c) for c in monthly.values()}
    assert len(sets) == 1 and len(sets.pop()) == 10
    totals = {y: sum(sum(c.values()) for p, c in monthly.items() if p.startswith(str(y))) for y in range(2017, 2022)}
    prior = json.loads((AUDITS / "DOT-AUD-20261209-31.json").read_text())
    source_21, = AUDITS.glob("DOT-AUD-20261211-21_C04_4_*RESULT.json")
    y21 = json.loads(source_21.read_text())["annualValidation"]
    assert all(sum(monthly[p].values()) == v for p, v in y21["monthly"].items())
    references = {2019: prior["original_totals"]["y2019"], 2020: prior["original_totals"]["y2020"], 2021: y21["officialTotal"]}
    assert all(totals[y] == value for y, value in references.items())
    annual_new = json.loads((AUDITS / "CODEX_P0_C04_1_C04_4_TSR_RECONCILIATION_20261211.json").read_text())
    out = Path("data/curated/research_candidates/CODEX_C04_TSR_CALENDAR_BRIDGE_HOLD_20261211.csv")
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["period","industry","count_candidate","unit","coverage","quality"])
        for period, cells in sorted(monthly.items()):
            for industry, value in sorted(cells.items()):
                w.writerow([period, industry, value, "件", "TSR全国・負債1000万円以上", "HOLD"])
    audit("C04_TSR_OLD_BRIDGE", {"items": ["C04-1", "C04-4"], "inputs": inputs, "older_candidate_coordinates": 600,
          "monthly_total_checks_2021": 12, "annual_totals_calculated": totals, "existing_original_audit_annual_totals_matched": references,
          "later_year_reference": annual_new["annual_totals"], "connected_scope": "TSR全国・暦月・10産業、2017–2024、年度・休廃業・別社系列を混合しない",
          "output": str(out), "output_sha256": sha(out), "remaining": "2017/2018年次の原典値の別照合と2019年4月の本文対画像差の説明。白書XLSXはHTTP 403。"})


def deaths():
    source = Path("data/raw/e00/mhlw_deaths_cumulative_daily_20230830.csv")
    assert sha(source) == "4dc69ea34da6bc6ba7874568b7f95560d06d63a4e012d8261f84bdaff00dc7f0"
    derived = Path("MASTER_01_Epidemiology/data/04_Deaths/national_deaths_daily_20200509_20230508_with_7dMA.csv")
    with source.open(encoding="utf-8-sig") as f:
        raw_rows = list(csv.DictReader(f))
        raw = {datetime.strptime(r["Date"], "%Y/%m/%d").date(): r for r in raw_rows}
    with derived.open() as f:
        target = {date.fromisoformat(r["Date"]): r for r in csv.DictReader(f)}
    assert len(raw)==len(raw_rows) and set(target) <= raw.keys()
    keys = [d.isoformat() for d in target]
    plan = make_plan(keys, 218492171, actor="Codex", population="E00-8 管理CSV全国の日付キー",
                     source_version=sha(source)+":"+sha(derived), reason="累積原値と報告差分の独立照合")
    plan_path = AUDITS / "CODEX_P0_E00_8_DEATHS_SAMPLE_PLAN_20261211.json"
    if plan_path.exists():
        assert json.loads(plan_path.read_text())["selected_ids"] == plan["selected_ids"]
    else:
        write_json(plan_path, plan)
    first, last = min(target), max(target)
    selected = sorted({date.fromisoformat(k) for k in plan["selected_ids"]} | {first,last})
    results = []
    for d in selected:
        original = int(raw[d]["ALL"])
        increment = "" if d == first else str(original-int(raw[d-timedelta(days=1)]["ALL"]))
        t = target[d]
        results.append({"date": d.isoformat(), "original_national_cumulative": original, "expected_increment": increment,
                        "match": str(original)==t["Deaths_cumulative"] and increment==t["Deaths_reported_increment"]})
    audit("E00_8_DEATHS_SAMPLE", {"item":"E00-8", "source":str(source),"source_sha256":sha(source),
          "source_url":"https://covid19.mhlw.go.jp/public/opendata/deaths_cumulative_daily.csv",
          "target_sha256":sha(derived), "plan":str(plan_path.relative_to(Path.cwd())), "N":len(keys),"k":plan["k"],
          "checks":results,"matches":sum(r["match"] for r in results),
          "remaining":"全国の報告日系列の標本監査。地域欠損、発生日、先頭以前の補助系列との接続、7日移動平均は今回対象外。"})
    assert all(r["match"] for r in results)


if __name__ == "__main__":
    h05()
    tsr()
    deaths()
