import csv
import hashlib
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

audit = Path("data/audits")
batch = "CODEX_BATCH_20261213"
specfile = "management/CODEX_BATCH_REQUEST_20261213.md"
pin = "1f17e1faf2494c01fc7b991a0f0eef9b002d4fa1"
base = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
spec = subprocess.check_output(["git", "show", f"{pin}:{specfile}"], text=True)
def load(name): return json.loads((audit / f"{name}.json").read_text())
registry = "data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv"
with open(registry, encoding="utf-8-sig", newline="") as stream:
    rows = {r["変数ID"]: r for r in csv.DictReader(stream)}
qa_ledger = load("CODEX_ISSUE20_QA_ADOPTION_109")
qa = {i["id"]: i for i in qa_ledger["items"]}
bulk = {i["id"]: i for i in load("QA_EVIDENCE_BULK_RECONCILIATION_20261213")["items"]}
review = load("QA_SOURCE_SCOPE_RECONCILIATION_20261213")
receipts = load(batch + "_HTTP_RECEIPTS")
reparsed = load(batch + "_PRIORITY_ORIGINAL_QA")
source_report = str(audit / (batch + "_PRIORITY_ORIGINAL_QA.json"))
receipt_report = str(audit / (batch + "_HTTP_RECEIPTS.json"))
gmis = reparsed["A04-1_A04-3"]
pop = reparsed["A05-2"]
h05 = reparsed["H05-5"]
h01 = reparsed["H01-2"]["r432_coordinate_readback"]
matrix_path = audit / "R265_PRIORITY_109_DENOMINATOR_COMPATIBILITY_MATRIX.jsonl"
matrix = next(d for line in matrix_path.open() if (d := json.loads(line))["item"] == "A02-1")
city = load("R299_A02_1_CITY_INTEGRATION_20261211")
city_path = city["output"]["path"]
city_rows = [json.loads(line) for line in Path(city_path).open()]
assert len(city_rows) == 640 and all(x["measure"] == "外来患者延数" and x["geography_reprint_non_additive"] and x["area_code"] is None for x in city_rows)
a02 = dict(R265=str(matrix_path), R265_granularity=matrix["registered_granularity"],
           current_register_granularity=rows["A02-1"]["粒度"], city_source=city_path,
           city_rows=len(city_rows), city_codes_unresolved=len(city_rows), nonadditive_reprints=len(city_rows),
           counted_measure="外来患者延数", adoption="HOLD")
assert a02["R265_granularity"] != a02["current_register_granularity"]
tracked = set(subprocess.check_output(["git", "ls-tree", "-r", "--name-only", base], text=True).splitlines())
now = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
print("JST", now)
new = {
    "A05-2": dict(scope=pop["scope"], count=3456, direct_compared=576, direct_differences=0,
                  derived_sum_compared=2880, derived_sum_differences=1143, coordinates=pop["coordinates"],
                  evidence=source_report, receipt_prefix="pop-",
                  missing="R247–249の12件は保存ラッパー確認済み、取得時HTTP原バイトの独立照合未完。"),
    "H05-5": dict(scope=h05["scope"], count=h05["compared"], differences=h05["differences"], coordinates=source_report,
                  evidence=source_report, receipt_prefix="h05-",
                  missing="2017–2019年度の全市区町村の原分子・分母・除外フラグ、公式除外リスト、地域別公表率。確認したe-Stat第3章第03表は都道府県・指定都市等の粒度。"),
    "H01-2": dict(scope=h01["scope"], count=None, structural_coordinates=h01["cells"],
                  key_exceptions=sum(len(x[k]) for x in h01["files"] for k in ("missing","extra","duplicates")),
                  evidence=source_report, receipt_prefix="h01-",
                  missing="死因別×年齢×性×地域×月の未公開・未取得座標と公表版別コードの完全対応、R432等の取得時HTTP原本の独立SHA。"),
    "A02-1": dict(scope="R265台帳とR299の保存済み市再掲640座標の粒度を現行台帳と照合。", count=None,
                  structural_coordinates=640, evidence=city_path, current_scope_check=a02,
                  missing="実患者数、都市コード、診療科・地域・全対象年度。市再掲は非加算。"),
}
for k, metric in (("A04-1", "inpatient"), ("A04-3", "immediate")):
    new[k] = dict(scope="43時点の既存証拠を継承し、医療機関コード欠落の原表行だけ照合。",
                  count=gmis["rows"], differences=gmis["rows"], raw_nonempty=sum(bool(x["values"][metric]) for x in gmis["coordinates"]),
                  inherited_covered_cells=gmis["inherited"]["facility_rows"], coordinates=source_report,
                  evidence=source_report, missing="医療機関コード欠落50行の施設キーと候補採録条件、刊行43時点の外側の施設・期間。未報告の5行は欠測保持。")
out = []
for id_, title, task in re.findall(r"^\| ([A-Z][A-Z0-9-]*\d) \| (.*?) \| (.*?) \|$", spec.split("## ChatGPT担当")[0], re.M):
    prior, reg, previous = qa[id_], rows[id_], bulk[id_]
    assert prior["item_qa"] == "HOLD"
    check = new.get(id_)
    paths = sorted(set(prior.get("evidence", []) + previous["verified_present_paths"]) & tracked)
    evidence = sorted(set(paths + ([check["evidence"]] if check else [])))
    related = [r for r in receipts if check and check.get("receipt_prefix") and Path(r["path"]).name.startswith(check["receipt_prefix"])]
    raw = {r["path"]: r["actual"] for r in review["source_receipt_checks"] if r["evidence"] in paths and r["path"].startswith("data/raw/") and r["result"] == "MATCH"}
    raw.update({r["path"]: r["sha256"] for r in related if "sha256" in r})
    report = dict(id=id_, title=title,
        execution_status="PARTIAL_NEW_QA" if check else "ITEM_RESOLUTION_NOT_RUN",
        required_scope=dict(task=task, research_plan="README.md", register=registry, register_period=reg["対象期間"], register_granularity=reg["粒度"]),
        observed_scope=dict(inherited=prior["observed_scope"], new=check["scope"] if check else None),
        missing_coordinates=dict(unresolved=check["missing"] if check else task, complete_key_set=False),
        source_urls=sorted(set(prior.get("source_urls", [])+[r["url"] for r in related])),
        raw_paths=sorted(raw), raw_sha256=raw,
        independent_verification=dict(new_http_receipts=related, inherited_evidence_paths=paths,
            prior_receipt_reconciliation=str(audit / "QA_SOURCE_SCOPE_RECONCILIATION_20261213.json")),
        original_value_comparison=check or dict(count=None, differences=None, coordinates=None, status="NOT_RUN_IN_THIS_BATCH"),
        definition_unit_version=dict(register_granularity=reg["粒度"], observed_scope=prior["observed_scope"], item_specific=task),
        seven_conditions=[dict(condition=c["id"], criterion=c["criterion"],
            decision="HOLD", baseline_status=c["status"], reason=c["reason"], evidence=evidence)
            for c in prior["conditions"]],
        proposed_qa="HOLD", remaining=list(dict.fromkeys(filter(None, [check["missing"] if check else task, prior.get("remaining")]))),
        next_command="python scripts/issue21_priority_original_qa.py" if id_ in new and id_ != "A02-1" else
            f'rg -n -F "| {id_} |" management/NEXT_ACTIONS_109.md management/CODEX_BATCH_REQUEST_20261213.md',
        recorded_at_jst=now)
    assert sorted(c["condition"] for c in report["seven_conditions"]) == list(range(1, 8))
    out.append(report)
assert len(out) == len({r["id"] for r in out}) == 49
assert sum(r["item_qa"]=="PASS" for r in qa.values()) == 18
dst = audit / f"{batch}_RESULTS.json"
dst.write_text(json.dumps(dict(base_commit=base, specification_commit=pin, pinned_qa_blob="933bf00705dcd3c4e74048aa8645bf1cf2ba3578",
    recorded_at_jst=now, counts=dict(assigned=49, seven_condition_pass=0, hold=49, partial_new_qa=6, item_resolution_not_run=43,
    official_download_success=4, official_download_failure_on_selected_endpoints=0), evidence_receipts=receipt_report,
    a02_r265_scope_check=a02, items=out), ensure_ascii=False, indent=2)+"\n")
