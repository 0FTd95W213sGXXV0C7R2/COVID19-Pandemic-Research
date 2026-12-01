#!/usr/bin/env python3
"""P01 OxCGRT archived-Japan source consistency audit only; no policy-effect analysis."""
from __future__ import annotations
import csv, hashlib, json
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"data/policy/verified"
OUT=ROOT/"data/metadata/p01"
DOC=ROOT/"docs"
IND=DIR/"oxcgrt_jpn_daily_indices_v1.csv"
COM=DIR/"oxcgrt_jpn_compact_national_v1.csv"
FIELDS={"StringencyIndex":"StringencyIndex_Average",
        "GovernmentResponseIndex":"GovernmentResponseIndex_Average",
        "ContainmentHealthIndex":"ContainmentHealthIndex_Average",
        "EconomicSupportIndex":"EconomicSupportIndex"}
def jst():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def load(path):
    with path.open("r",newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        fields=reader.fieldnames
        rows=list(reader)
    if any(None in row for row in rows):raise ValueError("Columns overflow in "+str(path))
    return fields,rows
def parse_decimal(v):
    try:return Decimal(v)
    except (InvalidOperation,TypeError):raise ValueError("Unparseable OxCGRT indicator "+str(v))
def main():
    cols,indices=load(IND)
    ccols,raw=load(COM)
    if len(raw)!=1096 or len(ccols)!=56 or len(indices)!=1155:
        raise ValueError(f"Unexpected sizes raw={len(raw)}, columns={len(ccols)}, indices={len(indices)}")
    if set(FIELDS)-set(cols) or set(FIELDS.values())-set(ccols):
        raise ValueError("Missing expected index columns")
    if any(r["country_code"]!="JPN" or r["jurisdiction"]!="NAT_TOTAL" for r in indices):
        raise ValueError("Index scope includes non-national Japan rows")
    if any(r["CountryCode"]!="JPN" or r["Jurisdiction"]!="NAT_TOTAL" for r in raw):
        raise ValueError("Compact source scope includes non-national Japan rows")
    raw_dates={}
    for row in raw:
        d=datetime.strptime(row["Date"],"%Y%m%d").date()
        if d in raw_dates:raise ValueError("Duplicate raw compact date")
        raw_dates[d]=row
    idx_dates={}
    for row in indices:
        d=date.fromisoformat(row["date"])
        if d in idx_dates:raise ValueError("Duplicate indices date")
        idx_dates[d]=row
    expected=[date(2020,1,1)+timedelta(days=i) for i in range(1155)]
    if sorted(idx_dates)!=expected:raise ValueError("Indices do not have continuous 1155-day calendar")
    if sorted(raw_dates)!=expected[:1096]:raise ValueError("Compact source not 1096 complete days")
    mismatch=[]
    for d,row in sorted(raw_dates.items()):
        ix=idx_dates[d]
        for name,source_name in FIELDS.items():
            a=ix[name];b=row[source_name]
            if not a or not b or parse_decimal(a)!=parse_decimal(b):
                mismatch.append({"date":str(d),"field":name,"index_value":a,"compact_value":b})
    missing={name:sum(1 for row in indices if not row[name]) for name in FIELDS}
    if any(missing[name]!=59 for name in FIELDS):raise ValueError("Expected 59 genuine missing dates in each index")
    if any(any(row[name] for name in FIELDS) for d,row in idx_dates.items() if d not in raw_dates):
        raise ValueError("Nonempty index values outside 1096-day source coverage")
    metadata=(DIR/"oxcgrt_jpn_daily_indices_v1.metadata.md").read_text(encoding="utf-8")
    source_metadata=(DIR/"oxcgrt_jpn_compact_national_v1.metadata.md").read_text(encoding="utf-8")
    rights= "CC BY 4.0" in metadata and "CC BY 4.0" in source_metadata
    if not rights:raise ValueError("Source attribution and license not recorded")
    output={
      "schema":"p01_oxcgrt_existing_archive_integrity_v1",
      "recorded_at_jst":jst(),"dataset_scope":"JPN NAT_TOTAL only",
      "inputs":[{"path":str(p.relative_to(ROOT)),"sha256":sha(p)} for p in (IND,COM)],
      "expected_compact_rows":1096,"actual_compact_rows":len(raw),
      "compact_column_count":len(ccols),"index_daily_rows":len(indices),
      "indicator_names":list(FIELDS),"overlap_numeric_cells_checked":1096*4,
      "overlap_mismatches":len(mismatch),"first_mismatches":mismatch[:15],
      "missing_by_indicator":missing,
      "source_attribution_license_recorded":rights,
      "limitations":"Compares two previously archived, related OxCGRT derived source extracts, not independent reconstruction from original Oxford commits. Policy code meanings, national vs subnational implementation, compliance, and causal effects are not verified here.",
      "statistical_analysis_executed":False,"new_data_downloaded":False,
      "adoption_status":"existing conditional descriptive status unchanged",
    }
    OUT.mkdir(parents=True,exist_ok=True)
    name="p01_oxcgrt_existing_archive_recheck_20261201"
    (OUT/(name+".json")).write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report=(
      "# P01：OxCGRT既存原系列のGitHub内再照合\n\n"
      f"記録日時（日本時間）：{output['recorded_at_jst']}\n\n"
      "対象：日本全国 NAT_TOTAL、4指数。既存の二つのCSVを直接読んで日付、観測行数、空欄、値および出典メタデータを検証した。\n\n"
      f"- compact national：{len(raw)}日、{len(ccols)}列、2020-01-01～2022-12-31。\n"
      f"- four-index daily：{len(indices)}日、2020-01-01～2023-02-28。各指数空欄59日。\n"
      f"- 重複日・範囲外の非空欄：検出なし。\n"
      f"- 重複する日付の4指数比較：{1096*4}セル、不一致{len(mismatch)}。\n"
      "- OxCGRTの出典とCC BY 4.0は既存メタデータで確認。\n"
      "- 新規ダウンロードなし、既存の原CSV・採用区分変更なし、統計分析なし。\n\n"
      "**注意**：二つのCSVは共通のOxCGRT原資料に由来するため、独立した第三者資料との意味論的な照合ではない。"
      "NAT_TOTAL指数を都道府県の政策実施や効果と同一視しない。\n\n"
      "詳細：data/metadata/p01/"+name+".json\n"
      "出典：https://github.com/OxCGRT/covid-policy-dataset\n"
      "コードブック：https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md\n"
      "元データ：https://github.com/OxCGRT/covid-policy-dataset/blob/main/data/OxCGRT_compact_national_v1.csv\n"
    )
    (DOC/"P01_OXCGRT_EXISTING_ARCHIVE_RECHECK_20261201.md").write_text(report,encoding="utf-8")
    print(json.dumps({"recorded_at_jst":output["recorded_at_jst"],"cells":output["overlap_numeric_cells_checked"],"mismatches":len(mismatch)},ensure_ascii=False))
    if mismatch:raise SystemExit("Archived P01 derived files disagree; see report")
if __name__=="__main__":main()
