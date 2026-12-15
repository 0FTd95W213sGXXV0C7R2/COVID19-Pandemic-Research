#!/usr/bin/env python3
"""Inspect independent official 2020 e-Stat table 8 CSV, no source download.
Save row/column evidence for subsequent audited coordinate extraction.
"""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

root=Path(__file__).resolve().parents[2]
source=root/"data/raw/research/h01_2_2020_infectious_mortality/estat_jch080000_2020_final.csv"
out=root/"data/audits/CHATGPT_H01_2_2020_OFFICIAL_CSV_LAYOUT_DIAGNOSTIC_20261215.json"
expected="3088e828ee8162e5ae399a2f09b3e911e2cb54c55a51f7396e7615bb59f813b1"
sha=hashlib.sha256(source.read_bytes()).hexdigest()
rows=list(csv.reader(source.open("r",encoding="cp932",newline="")))
def select(i,r):
    return {"row_1based":i,"cells":[{"column_1based":j+1,"literal":v} for j,v in enumerate(r) if v.strip()][:15]}
first=[select(i,r) for i,r in enumerate(rows[:35],1)]
last=[select(i,r) for i,r in enumerate(rows[-10:],len(rows)-9)]
hitwords=["新型コロナ","In603","COVID","北海道","東京都","2020","不詳","令和２","令和2"]
hits={term:[select(i,r) for i,r in enumerate(rows,1) if any(term in v for v in r)][:16] for term in hitwords}
widths={};forbidden=0
for r in rows:widths[len(r)]=widths.get(len(r),0)+1
diagnostic={"id":"CHATGPT_H01_2_2020_OFFICIAL_CSV_LAYOUT_DIAGNOSTIC_20261215","recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="milliseconds"),"source_path":str(source.relative_to(root)),"original_sha256_expected":expected,"original_sha256_calculated":sha,"sha256_pass":sha==expected,"encoding":"cp932","row_count":len(rows),"row_width_distribution":widths,"first_rows":first,"last_rows":last,"search_samples":hits,"quality_state":"LAYOUT_DIAGNOSTIC_ONLY_NOT_STATISTICAL_PASS","limitations":["Source PDF/CSV credentials and page are independent of JPSRE API, but search hits do not certify cell keys.","Full 611 API coordinate comparison not yet performed."]}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(diagnostic,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"sha256_pass":sha==expected,"rows":len(rows),"widths":widths,"hits":{k:len(v) for k,v in hits.items()}},ensure_ascii=False))
if sha!=expected:raise SystemExit(2)
