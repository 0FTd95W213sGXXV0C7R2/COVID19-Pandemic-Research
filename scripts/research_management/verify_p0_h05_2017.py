"""Check the full seven displayed FY2017 rate cells in the saved FY2019 report."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import csv
import hashlib
import json
import re
import subprocess
import unicodedata

audit = Path("data/audits")
plan_path = audit / "CODEX_P0_H05_5_2017_RATE_PLAN_20261211.json"
source = Path("data/raw/h05/mhlw_fy2019_R01gaikyo_2017_overlap.pdf")
reference = Path("data/curated/public_source_transcriptions/h05_mhlw_mch_health_checkups_fy2017_2024_260_published_cells_20261203.csv")
raw = subprocess.check_output(["pdftotext", "-layout", str(source), "-"], text=True)
text = unicodedata.normalize("NFKC", raw)
[(page, body)] = [(i + 1, p) for i, p in enumerate(text.split("\f"))
                  if "乳児の健康診査の実施状況" in p and "幼児の健康診査の年次推移" in p]
infants, children = body.split("表4 幼児の健康診査の年次推移")
assert "( '17)" in infants and "( '17)" in children

def rates(lines):
    values = []
    for line in lines:
        numbers = re.findall(r"(?<!\d)\d{2}\.\d(?!\d)", line)
        if len(numbers) == 5:
            values.append(numbers[2])
    return values

values = rates(infants.splitlines()) + rates(line for line in children.splitlines() if "受 診 率" in line)
keys = ["1_2_months", "3_5_months", "6_8_months", "9_12_months", "18_months", "3_years", "4_6_years"]
with reference.open() as handle:
    expected = {r["target_group"]: r["original_value"] for r in csv.DictReader(handle)
                if r["fiscal_year"] == "2017" and r["original_measure"] == "agency_published_attendance_rate"}
assert len(values) == len(keys) == len(expected) == 7
rows = [{"age_group": k, "table": 3 if i < 4 else 4, "column": "平成29年度", "original": v,
         "curated": expected[k], "match": v == expected[k]} for i, (k, v) in enumerate(zip(keys, values))]
result = {
    "recorded_at_jst": datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
    "plan": json.loads(plan_path.read_text()), "item": "H05-5", "source_path": str(source),
    "sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "bytes": source.stat().st_size,
    "physical_pdf_page": page, "method": "pdftotext -layout; third fiscal-year column; all seven rates in tables 3–4",
    "reference": str(reference), "rows": rows, "matched": sum(row["match"] for row in rows),
    "qa": "HOLD", "limitations": ["FY2019 reprint of FY2017, original first release not verified",
    "Municipalities with unknown counts excluded", "Ages 4–6 non-statutory", "Regional denominators and full scope not verified"],
}
(audit / "CODEX_P0_H05_5_2017_RATE_RESULT_20261211.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + "\n")
print(result["matched"], result["bytes"], result["sha256"], page)
assert all(row["match"] for row in rows)
