#!/usr/bin/env python3
"""A01: cross-check 50 adjacent-week report boundaries by original row positions.
A numerical discrepancy is a revision/anomaly candidate, not proof of correction.
"""
import csv, json
from datetime import date, datetime, timedelta
from pathlib import Path
from collections import Counter
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/provisional/fdma"
OUT=ROOT/"data/metadata/a01"
DOC=ROOT/"docs"
STEM="fdma_2024fy_department_previous_week_crosscheck_20261201"
FIELDS=["previous_week","reporting_week","row_number","prefecture_previous","prefecture_reporting",
        "department_previous_extracted","department_reporting_extracted","measure",
        "previous_original_current","reporting_previous_week_value","difference",
        "status","previous_pdf_url","reporting_pdf_url"]
MEASURES=[("difficulty_current","difficulty_previous_week","difficulty"),("dispatch_current","dispatch_previous_week","dispatch")]
def stamp(): return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def collect():
    allrows={}
    for p in sorted(BASE.glob("a01_*.csv")):
        with p.open(encoding="utf-8-sig",newline="") as f:
            rd=csv.DictReader(f)
            required={"week_start","week_end","prefecture","fire_department","difficulty_current",
                      "difficulty_previous_week","dispatch_current","dispatch_previous_week","source_pdf_url"}
            if not required.issubset(set(rd.fieldnames or [])):continue
            for row in rd:
                wk=row["week_start"]
                if not ("2024-04-08"<=wk<="2025-03-24"):continue
                allrows.setdefault(wk,[]).append(row)
    expected=[(date(2024,4,8)+timedelta(days=i*7)).isoformat() for i in range(51)]
    if sorted(allrows)!=expected:raise ValueError("Not 51 consecutive weeks")
    for wk,rows in allrows.items():
        if len(rows)!=52 or len({r["source_pdf_url"] for r in rows})!=1:
            raise ValueError(f"{wk}: expected 52 ordered rows, one source PDF")
        for r in rows:
            for field in ["difficulty_current","difficulty_previous_week","dispatch_current","dispatch_previous_week"]:
                if not r[field].isdigit():raise ValueError(f"Unexpected numeric cell {wk} {field}: {r[field]}")
    return expected,allrows
def main():
    dates,groups=collect()
    results=[]
    for prev,wk in zip(dates,dates[1:]):
        before,after=groups[prev],groups[wk]
        for i,(a,b) in enumerate(zip(before,after),1):
            aligned=a["prefecture"]==b["prefecture"]
            for current,prevfield,measure in MEASURES:
                left,right=int(a[current]),int(b[prevfield])
                status="PREFECTURE_ALIGNMENT_MISMATCH" if not aligned else ("MATCH" if left==right else "DIFFERENCE_CANDIDATE")
                results.append(dict(previous_week=prev,reporting_week=wk,row_number=i,
                                    prefecture_previous=a["prefecture"],prefecture_reporting=b["prefecture"],
                                    department_previous_extracted=a["fire_department"],
                                    department_reporting_extracted=b["fire_department"],
                                    measure=measure,previous_original_current=left,
                                    reporting_previous_week_value=right,difference=right-left,status=status,
                                    previous_pdf_url=a["source_pdf_url"],reporting_pdf_url=b["source_pdf_url"]))
    with (OUT/(STEM+".csv")).open("w",encoding="utf-8",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=FIELDS);wr.writeheader();wr.writerows(results)
    counts=dict(Counter(r["status"] for r in results))
    diffs=[r for r in results if r["status"]=="DIFFERENCE_CANDIDATE"]
    summary=dict(schema="a01_fdma_department_previous_week_crosscheck_v1",
                 recorded_at_jst=stamp(),weeks=51,week_boundaries=50,departments_per_week=52,
                 expected_comparisons=50*52*2,comparisons=len(results),counts=counts,
                 difference_candidate_count=len(diffs),
                 highest_absolute_differences=sorted(diffs,key=lambda r:abs(r["difference"]),reverse=True)[:12],
                 limitations="Uses row position and prefecture label as a comparability test because provisional OCR department names vary. Differences could reflect retrospective corrections, processing/transcription errors or scope changes; a match cannot rule out prior revisions. No formal adoption or statistics.",
                 formal_adoption=0)
    (OUT/(STEM+".json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    details="\n".join(f"| {r['reporting_week']} | {r['row_number']} | {r['measure']} | {r['previous_original_current']} | {r['reporting_previous_week_value']} | {r['difference']:+d} |" for r in diffs[:80])
    report=(
       "# A01：51週×52消防本部の隣接週数値照合\n\n"
       f"記録日時（日本時間）：{summary['recorded_at_jst']}\n\n"
       "前の週のPDF「今回」欄と翌週のPDF「前週」欄を、同じ行番号・同じ都道府県について比較。"
       "数字は搬送困難件数および救急出動件数の2指標。\n\n"
       f"対象：50境界×52本部×2指標＝{len(results)}比較。\n"
       f"結果内訳：{json.dumps(counts,ensure_ascii=False)}。\n\n"
       "## 不一致候補（最大80行抜粋）\n"
       "| 翌週開始 | 行 | 指標 | 前週PDFの今回 | 翌週PDFの前週 | 差 |\n"
       "|---|---:|---|---:|---:|---:|\n"
       + (details if details else "| — | — | — | — | — | — |") + "\n\n"
       "詳細な全行はCSVに保存。"
       "一致は過去の差し替え不在を意味しない。不一致は訂正の直接証拠ではなく、週報の版差・暫定転記・本部の報告修正等の候補。"
       "差異があれば対象週の両方のPDF画像を独立確認すること。"
       "本部名称の文字化けを避けるため同一行位置・都道府県で照合し、定義・値の正式採用は保留する。"
       "正式採用0件、原CSV・原PDF・人間による確認状態は不変。\n"
       "\n参照：data/metadata/a01/"+STEM+".csv\n")
    (DOC/"A01_FDMA_2024FY_DEPARTMENT_PREVIOUS_WEEK_CROSSCHECK_20261201.md").write_text(report,encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False)[:5000])
    if counts.get("PREFECTURE_ALIGNMENT_MISMATCH",0)>0:raise SystemExit("Prefecture ordering changed; positional comparison requires manual review")
if __name__=="__main__": main()
