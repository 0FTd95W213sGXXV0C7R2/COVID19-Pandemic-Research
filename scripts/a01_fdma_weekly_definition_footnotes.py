#!/usr/bin/env python3
"""Check FDMA 2024fy weekly PDF footnote/definition persistence.

Screens archived textual PDF footnotes. Does not authorize denominator as rate,
or replace visual review, initial-publication provenance or human signoff.
"""
from __future__ import annotations
import csv,hashlib,json,unicodedata,re
from pathlib import Path
from datetime import datetime,date,timedelta
from collections import Counter
from zoneinfo import ZoneInfo
import fitz

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw/fdma/weekly_pdf_2024fy"
META=ROOT/"data/metadata/a01"
DOCS=ROOT/"docs"
STEM="fdma_2024fy_weekly_definition_footnote_audit_20261201"
FIELDS=["week_start","source_sha256_match","two_pages","difficulty_case_definition","four_inquiries","thirty_minutes","sample_52_departments","preliminary_notice","no_transport_failure_statement","public_health_center_exclusion","dispatch_label","provisional_comparison_fields","error"]
def now():return datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
def compact(t):
    return re.sub(r"\s+","",unicodedata.normalize("NFKC",t))
def main():
    manifests={}
    for file in sorted(META.glob("fdma_2024fy_pdf_binary_manifest_*.json")):
        for row in json.loads(file.read_text(encoding="utf-8"))["records"]:
            if row["week_start"] in manifests: raise ValueError("Duplicate manifest week")
            manifests[row["week_start"]]=row
    expected=[(date(2024,4,8)+timedelta(weeks=i)).isoformat() for i in range(51)]
    if sorted(manifests)!=expected: raise ValueError("expected 51 source PDF manifests")
    rows=[]
    for week in expected:
        record={name:"" for name in FIELDS}
        record["week_start"]=week
        try:
            binary=(RAW/f"fdma_{week}.pdf").read_bytes()
            record["source_sha256_match"]=str(hashlib.sha256(binary).hexdigest()==manifests[week]["sha256"]).lower()
            if record["source_sha256_match"]!="true": raise ValueError("PDF SHA256 mismatch")
            with fitz.open(stream=binary,filetype="pdf") as d:
                record["two_pages"]=str(len(d)==2).lower()
                if len(d)!=2: raise ValueError("Page count not two")
                txt=compact("\n".join(p.get_text("text") for p in d))
            tests={
                "difficulty_case_definition":r"救急搬送困難事案",
                "four_inquiries":r"受入れ?照会回数4回以上",
                "thirty_minutes":r"現場滞在時間30分以上",
                "sample_52_departments":r"(52本部|計52本部)",
                "preliminary_notice":r"速報値",
                "no_transport_failure_statement":r"搬送ができなかった事案はない",
                "public_health_center_exclusion":r"保健所等により医療機関への受入れ?照会が行われたものは含まれない",
                "dispatch_label":r"救急出動件数",
                "provisional_comparison_fields":r"前年同期"
            }
            for key,pattern in tests.items():
                record[key]=str(bool(re.search(pattern,txt))).lower()
        except Exception as e:
            record["error"]=f"{type(e).__name__}: {e}"
        rows.append(record)
    with (META/(STEM+".csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    counts={key:sum(r[key]=="true" for r in rows) for key in FIELDS[1:-1]}
    missing={key:[r["week_start"] for r in rows if r[key]!="true"] for key in counts}
    exceptions=[{key:r[key] for key in FIELDS} for r in rows if r["error"]]
    summary={"schema":"a01_2024fy_weekly_pdf_definition_footnote_v1","recorded_at_jst":now(),"weeks":51,
             "passes_by_rule":counts,"missing_weeks_by_rule":missing,
             "errors":exceptions,"data_source":"51 archived FDMA weekly PDF first+second pages",
             "interpretation":"Phrase screening of PDF text layers. Even all 51 matches do not prove semantic invariance, complete scope of ambulance dispatch denominator, historical errata absence, or statistical rate eligibility.",
             "human_visual_verified_count":0,"formal_adoption_count":0,"rates_computed":False}
    (META/(STEM+".json")).write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report=[
        "# A01：2024年度51週 救急搬送困難事案PDFの定義・注記持続性監査",
        "",f"記録日時（日本時間）：{summary['recorded_at_jst']}",
        "",
        "対象51週の原PDF（各2ページ）における文字層の定義・注記キーワード出現を検査。PDF SHA256は保存時マニフェストと照合。",
        "",
        "| 検査項目 | 該当週/51 |","|---|---:|",
    ]
    labels={
      "difficulty_case_definition":"搬送困難事案の語","four_inquiries":"受入れ照会4回以上",
      "thirty_minutes":"現場滞在30分以上","sample_52_departments":"調査対象52本部",
      "preliminary_notice":"速報値注記","no_transport_failure_statement":"搬送できなかった事案はないとの注記",
      "public_health_center_exclusion":"保健所等の照会は除外","dispatch_label":"救急出動件数の表記",
      "provisional_comparison_fields":"前年同期列"
    }
    for k,v in labels.items():report.append(f"| {v} | {counts[k]}/51 |")
    report.extend(["","## 例外週"])
    for k,label in labels.items():
        if missing[k]:report.append(f"- {label}: "+", ".join(missing[k]))
    if not any(missing[k] for k in labels):report.append("検索語による欠落検出なし")
    report.extend(["","## 品質管理",
      "各フラグは**PDF文字層に該当語があるか**の記録であり、図像上の正確性や公式の包含関係の確定ではない。",
      "分子と分母の対応は52本部×週で機械的に確認できるが、救急出動を分母とした「搬送困難率」の採用は未承認。",
      "過去の全訂正履歴や初回公開版の内容は未確認。COVID疑い内数の廃止に伴う系列断絶を維持。",
      "人間の独立確認0件、正式採用0件、統計分析は停止。元資料・暫定CSV・レビューキューは変更しない。",
      "","## 参照一次資料",
      "- 消防庁2024年4月4日通知 https://www.fdma.go.jp/disaster/coronavirus-situ/items/240408_kyuuki_01.pdf",
      "- 消防庁各週PDF URLは data/metadata/a01/fdma_2024fy_pdf_version_coverage_20261201.csv を参照",
      ""])
    (DOCS/"A01_FDMA_2024FY_WEEKLY_DEFINITION_FOOTNOTE_AUDIT_20261201.md").write_text("\n".join(report),encoding="utf-8")
    print(json.dumps({"recorded_at_jst":summary["recorded_at_jst"],"counts":counts,"errors":len(exceptions)},ensure_ascii=False))
    if exceptions or counts["source_sha256_match"]!=51 or counts["two_pages"]!=51:raise SystemExit("source integrity error")
if __name__=="__main__": main()
