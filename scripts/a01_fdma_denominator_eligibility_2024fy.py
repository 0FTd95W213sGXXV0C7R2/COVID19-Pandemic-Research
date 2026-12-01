#!/usr/bin/env python3
"""A01 2024fy numerator/denominator eligibility checks, not rate computation.

Audits 51 weeks x 52 FDMA sampled departments, two current-week counts.
Checks data integrity and necessary conditions only: NOT evidence that
dispatch is a formally authorized denominator for a published rate.
"""
from __future__ import annotations
import csv, json, hashlib
from pathlib import Path
from datetime import date, datetime, timedelta
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
PROV=ROOT/"data/provisional/fdma"
META=ROOT/"data/metadata/a01"
DOCS=ROOT/"docs"
STEM="fdma_2024fy_numerator_denominator_eligibility_20261201"
EXPECTED_COLUMNS=["week_start","week_end","prefecture","fire_department",
" difficulty_current","difficulty_previous_week","difficulty_previous_year",
"dispatch_current","dispatch_previous_week","dispatch_previous_year","source_pdf_url","record_status"]
EXPECTED_COLUMNS[4]=EXPECTED_COLUMNS[4].strip()
ISSUE_COLS=["week_start","row_number","prefecture","department_unapproved","type","value","source_file"]
def now_jst(): return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def collect():
    by_week=defaultdict(list)
    sources=defaultdict(set)
    for file in sorted(PROV.glob("a01_*.csv")):
        with file.open("r",encoding="utf-8-sig",newline="") as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=EXPECTED_COLUMNS: continue
            for line in reader:
                week=line["week_start"]
                if "2024-04-08"<=week<="2025-03-24":
                    by_week[week].append((line,file.relative_to(ROOT).as_posix()))
                    sources[week].add(line["source_pdf_url"])
    expected=[(date(2024,4,8)+timedelta(weeks=i)).isoformat() for i in range(51)]
    if sorted(by_week)!=expected: raise ValueError(f"Expected 51 weeks, missing={set(expected)-set(by_week)}")
    if any(len(by_week[w])!=52 for w in expected): raise ValueError("Expected precisely 52 rows per week")
    if any(len(sources[w])!=1 for w in expected): raise ValueError("Expected one consistent source PDF per week")
    return expected, by_week, sources
def main():
    weeks, by_week, sources=collect()
    count=Counter()
    issues=[]
    all_units=set()
    for week in weeks:
        group=by_week[week]
        start=date.fromisoformat(week)
        for row_number,(row,source_file) in enumerate(group,1):
            count["department_week_rows"]+=1
            pref=row["prefecture"]
            dept=row["fire_department"]
            key=(row_number,pref)
            all_units.add(key)
            try:
                end=(start+timedelta(days=6)).isoformat()
                if row["week_end"]!=end: raise ValueError("week_end_not_7_day_interval")
                n=int(row["difficulty_current"]);d=int(row["dispatch_current"])
                if not row["difficulty_current"].strip().isdigit() or not row["dispatch_current"].strip().isdigit():
                    raise ValueError("non_integer_or_negative")
                count["numerator_numeric"]+=1
                count["denominator_numeric"]+=1
                if n==0: count["numerator_zero"]+=1
                if d==0: count["denominator_zero"]+=1
                if n>d:
                    count["numerator_greater_than_dispatch"]+=1
                    issues.append(dict(week_start=week,row_number=row_number,prefecture=pref,department_unapproved=dept,type="NUMERATOR_GT_DISPATCH",value=f"{n}>{d}",source_file=source_file))
                if d==0 and n>0:
                    count["positive_numerator_zero_dispatch"]+=1
                if row["source_pdf_url"] not in sources[week]:
                    raise ValueError("inconsistent_source")
            except Exception as exc:
                count["invalid_rows"]+=1
                issues.append(dict(week_start=week,row_number=row_number,prefecture=pref,department_unapproved=dept,type="INVALID_ROW",value=str(exc),source_file=source_file))
        count["weeks_checked"]+=1
    # Source rows must remain positionally stable within the same sampled department.
    for i in range(52):
        unique_prefs={by_week[w][i][0]["prefecture"] for w in weeks}
        if len(unique_prefs)!=1:
            count["changed_prefecture_row_positions"]+=1
            issues.append(dict(week_start="ALL",row_number=i+1,prefecture="|".join(sorted(unique_prefs)),department_unapproved="",type="PREFECTURE_ROW_POSITION_CHANGED",value="",source_file=""))
    # Confirm previously archived checks were machine-passing; neither is an external original-data certification.
    poppler=json.loads((META/"fdma_2024fy_poppler_independent_numeric_audit_20261201.json").read_text(encoding="utf-8"))
    cross=json.loads((META/"fdma_2024fy_department_previous_week_crosscheck_20261201.json").read_text(encoding="utf-8"))
    if poppler.get("counts",{}).get("equal")!=15912 or cross.get("counts",{}).get("MATCH")!=5200:
        raise ValueError("Prerequisite text-engine and prior-week checks not verified")
    (META/(STEM+"_issues.csv")).parent.mkdir(parents=True,exist_ok=True)
    with (META/(STEM+"_issues.csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=ISSUE_COLS);w.writeheader();w.writerows(issues)
    summary={
      "schema":"a01_fdma_2024fy_numerator_denominator_eligibility_v1",
      "recorded_at_jst":now_jst(),
      "scope":{"weekly_pdf_count":51,"sampled_departments":52,"expected_department_week_rows":2652,
        "source_measures":["difficulty_current","dispatch_current"]},
      "counts":dict(count),"issue_count":len(issues),
      "prerequisites":{"poppler_number_cells_match":15912,"previous_week_cells_match":5200},
      "interpretation":{
        "difficulty_case_definition":"Receiving-hospital inquiries >=4 AND scene dwell >=30 minutes; not a failure-to-transport count.",
        "dispatch_count":"2024-04-08 onward FDMA notification asks the 52 selected departments to report emergency dispatch counts alongside difficulty cases.",
        "scope":"Selected 52 departments, not all Japanese fire departments.",
        "provisional":"The weekly numbers are preliminary.",
        "excluded":"Hospital inquiries conducted by public health centers and other non-ambulance agencies are excluded.",
        "not_proven":["Formal denominator eligibility for a probability/rate","Complete set inclusion of all case definitions","Case-level uniqueness and event linkage","Consistency across 2024 methodology change","Comparability to pre-2024 COVID-subgroup series","Population or geographic national representation"]
      },
      "rate_computed":False,"formal_adoption":0,
      "decision":"CONDITIONAL_DESCRIPTIVE_INDICATOR_CANDIDATE_ONLY__NO_RATE_CALCULATION",
      "limitations":"Passing numerical and time-unit checks is necessary but insufficient to validate a difficult-case / dispatch ratio. Human review, definitions and official numerator/denominator set mapping remain open."
    }
    (META/(STEM+".json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines=[
      "# A01 分子・分母・速報値定義監査（2024年度51週）",
      "",
      "記録日時（日本時間）："+summary["recorded_at_jst"],
      "",
      "## 一次資料と方法",
      "- 令和6年4月4日付消防救第105号（2024年4月8日から新様式）：https://www.fdma.go.jp/disaster/coronavirus-situ/items/240408_kyuuki_01.pdf",
      "- 2024年4月8日週の表・注記：https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60408.pdf",
      "- 当該週の件数は速報値。医療機関への受入れ照会4回以上**かつ**現場滞在30分以上の条件。",
      "- 対象52本部の消防本部別同週の搬送困難事案件数と救急出動件数を抽出済みCSVから整合性検査。分母の適用可能性は別途検証。",
      "",
      "## 検証結果",
      f"- 週数：{count['weeks_checked']}、消防本部×週：{count['department_week_rows']}",
      f"- 両数値列の数値化：分子{count['numerator_numeric']}、分母{count['denominator_numeric']}",
      f"- 数値上で分子が救急出動を超過：{count['numerator_greater_than_dispatch']}件",
      f"- 救急出動0：{count['denominator_zero']}件",
      f"- 入力異常：{count['invalid_rows']}件、都道府県の行順変動：{count['changed_prefecture_row_positions']}件",
      "- 結果JSONと個別異常CSVは同一stemのファイルを参照。",
      "",
      "## 解釈と採用ゲート",
      "**救急搬送困難事案件数/救急出動件数は、率と呼ぶ前に分母集合の定義・包含・対象時刻・単位の公式根拠が必要。**",
      "数値上の大小関係が成立しても、対応する事案の包含関係や統計学的な母集団の妥当性を証明しない。",
      "消防庁の救急出動件数は2024年の報告様式で追加され、COVID疑いの内数は廃止。2024年前後を無条件に接続しない。",
      "医療機関に搬送できなかった事案とは異なり、全国全消防本部の状況でもない。",
      "集計値の差や比からCOVID政策の因果効果を推定しない。正式採用0件、human_visual_verified=false、review_decision=PENDING、統計解析停止を維持。",
      "元CSV/PDF/PNGおよび監査キューを変更しない。",
      "",
      "## 残工程",
      "1. 公式報告様式で救急出動件数の定義・分子との包含関係を確認する。",
      "2. 2024年4月の様式変更による観測対象の断絶・前年同期の定義差を監査する。",
      "3. 例外・数値セルの画像独立判読と、必要な人間の承認を別途実施する。",
    ]
    (DOCS/"A01_FDMA_2024FY_NUMERATOR_DENOMINATOR_DEFINITION_AUDIT_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"at":summary["recorded_at_jst"],"counts":summary["counts"],"issues":len(issues)},ensure_ascii=False))
    if issues: raise SystemExit("A01 denominator eligibility issues exist; review details")
if __name__=="__main__": main()
