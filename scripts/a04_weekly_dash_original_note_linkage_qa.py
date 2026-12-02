#!/usr/bin/env python3
"""Conservative original-cell dash footnote linkage for 2023-10 through 2024-03.

Original XLSX is the authority. Notes are indexed from that same date/workbook,
never carried to later snapshots. Unmatched and non-unique explanations stay HOLD.
No zero substitutions, imputations, numerical analysis, or longitudinal joins.
"""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

ROOT=Path(__file__).resolve().parents[1]
MAN=ROOT/"data/metadata/mhlw/weekly_inpatient_survey_manifest.json"
PREV=ROOT/"data/metadata/a04/weekly_nine_schema_excel_header_note_qa_20261202.json"
OUT=ROOT/"data/metadata/a04/weekly_2023_2024_dash_footnote_linkage_20261202.json"
CSV=ROOT/"data/metadata/a04/weekly_2023_2024_dash_footnote_linkage_20261202.csv"
DOC=ROOT/"docs/A04_WEEKLY_2023_2024_DASH_FOOTNOTE_LINKAGE_20261202.md"
DASH={"－","ー","―","—","–","-","ｰ","−"}
PREFS=("北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県").split()
PREF_SET=set(PREFS)
BASE={"C":"all_beds_inpatients","D":"all_beds_outpatients","F":"all_beds_immediately_available",
      "G":"all_beds_secured","H":"all_beds_occupancy",
      "J":"moderate_II_inpatients_in_secured","K":"moderate_II_outside_secured",
      "L":"moderate_II_immediately_available","M":"moderate_II_secured","N":"moderate_II_occupancy",
      "P":"severe_inpatients_in_secured","Q":"severe_outside_secured",
      "R":"severe_immediately_available","S":"severe_secured","T":"severe_occupancy"}
BASE_COLS=set(BASE)
IN_SECURED={"C","J","P"}
OUTSIDE={"D","K","Q"}
IMMEDIATE={"F","L","R"}
SECURED={"G","M","S"}
RATE={"H","N","T"}
MODSEV={"J","K","L","M","N","P","Q","R","S","T"}
MODSEV_SECURED={"M","S"}
ALL_SECURED={"G","M","S"}
CORE=IN_SECURED|OUTSIDE|IMMEDIATE|RATE

def v(x):
    return "" if x is None else str(x).strip()

def pref(x):
    x=re.sub(r"[\s　]","",v(x))
    x=re.sub(r"^\d{1,2}","",x)
    return x if x in PREF_SET else None

def footnotes(ws, last):
    notes=[]
    for row in ws.iter_rows(min_row=last+1):
        for c in row:
            if isinstance(c.value,str) and (re.search(r"注\s*[７８9９]\s*[：:]|医療機関と調整中|経過措置",c.value) or "左記に加え" in c.value):
                notes.append({"cell":c.coordinate,"text":c.value})
    return notes

def note_text(note):
    return re.sub(r"[\s　]","",note["text"])

def extract_explicit(ws,last):
    notes=footnotes(ws,last)
    # Parse only literal "X県 ... 医療機関と調整中 ... －" notes for the named exact date.
    segments=[]
    for note in notes:
        raw=note["text"]
        if "調整中" not in raw or "－" not in raw or not re.search(r"注\s*[７８78]\s*[：:]",raw):
            continue
        num=re.search(r"注\s*([７８78])\s*[：:]",raw).group(1)
        num={"７":"7","８":"8"}.get(num,num)
        names=[p for p in PREFS if p in raw.split("については")[0]]
        if not names:
            continue
        # The first sentence specifies general/mid/severe scope by explicit parentheses.
        groups=MODSEV if ("うち重症者用・中等症Ⅱ患者用" in raw or "うち重症者用・中等症II患者用" in raw) else CORE
        # Parenthesized class notes may omit regular general-inpatient cells.
        if groups==CORE and "即応病床数" in raw and "確保病床使用率" in raw:
            cols=set(CORE)
        else:
            cols=set(groups)
        # In the strict class-limited note, secured_beds is not mentioned in primary sentence.
        if cols==MODSEV:
            cols-=MODSEV_SECURED
        segments.append({"note_number":num,"note_cell":note["cell"],"note_excerpt":raw[:500],
                         "prefectures":names,"columns":sorted(cols),"scope":"explicit_current_note_primary_sentence"})
    return notes,segments

def main():
    man=json.loads(MAN.read_text(encoding="utf-8"))
    older=json.loads(PREV.read_text(encoding="utf-8"))
    items=sorted([x for x in man["results"] if x.get("status")=="downloaded" and x["snapshot_date"]>="2023-10-04"],
                 key=lambda x:x["snapshot_date"])
    assert len(items)==26
    assert all(x["snapshot_date"]<="2024-03-27" for x in items)
    records=[]
    source_summaries=[]
    by_reason=Counter()
    all_note_texts=[]
    for item in items:
        path=ROOT/item["local_path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item["sha256"]
        wb=load_workbook(path,read_only=False,data_only=True)
        try:
            ws=wb.worksheets[0]
            rows=[(ri,pref(ws.cell(ri,1).value)) for ri in range(1,ws.max_row+1)]
            rows=[r for r in rows if r[1]]
            assert len(rows)==47 and {x[1] for x in rows}==PREF_SET
            notes,rules=extract_explicit(ws,rows[-1][0])
            all_note_texts.append({"date":item["snapshot_date"],"raw_footnotes":notes,
                                   "strict_primary_rules":rules})
            c=Counter()
            for ri,p in rows:
                for col,indicator in BASE.items():
                    addr=get_column_letter(openpyxl_column(col))+str(ri) if False else col+str(ri)
                    raw=ws[addr].value
                    if v(raw) not in DASH:
                        continue
                    matching=[r for r in rules if p in r["prefectures"] and col in r["columns"]]
                    if len(matching)==1:
                        flag="explicit_adjustment_note_candidate"
                        provenance=matching[0]["note_cell"]
                        reason="explicit_medical_institution_coordination"
                    elif len(matching)>1:
                        flag="ambiguous_multiple_notes"
                        provenance=";".join(r["note_cell"] for r in matching)
                        reason="HOLD"
                    else:
                        flag="unresolved_not_assigned"
                        provenance=""
                        reason="HOLD"
                    records.append({"date":item["snapshot_date"],"prefecture":p,
                        "sheet":ws.title,"original_cell":addr,"original_token":v(raw),
                        "bed_group_column":col,"indicator":indicator,
                        "note_link_status":flag,"note_cell":provenance,
                        "reason":reason,"original_sha256":item["sha256"],
                        "original_source":item["source_url"],"analysis_authorized":"false"})
                    c[flag]+=1
                    by_reason[flag]+=1
            source_summaries.append({"date":item["snapshot_date"],"source_sha256":item["sha256"],
                  "number_dash_cells_15_bed_columns":sum(c.values()),"classification":dict(c),
                  "explicit_primary_rule_count":len(rules)})
        finally:
            wb.close()
    assert len(records)==11455,(len(records),11455)
    # Safety: don't treat the 2023 October note as operative in November or later.
    assert all(r["note_link_status"]=="unresolved_not_assigned"
               for r in records if r["date"]>="2023-11-01")
    # Any reference attributed to a current footnote must have a cell anchor.
    assert all(bool(r["note_cell"]) for r in records if
               r["note_link_status"]=="explicit_adjustment_note_candidate")
    OUT.parent.mkdir(parents=True,exist_ok=True)
    now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
    with CSV.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    obj={"recorded_jst":now,"original_source_count":len(items),
         "all_15_bed_column_dash_cells":len(records),
         "classification":dict(by_reason),"source_summaries":source_summaries,
         "october_date_specific_note_excerpts":all_note_texts[:4],
         "csv":str(CSV.relative_to(ROOT)),"method":"Source-file SHA and same-date cell/note evidence only; conservative note-scope candidates",
         "limitations":["A candidate note link is NOT a verified cause of every dash; additional omitted/special-case reasons remain possible.",
                        "No extrapolation of October notes to November-March.","No zero replacement, imputation, ratios, national aggregation, or statistical analysis."],
         "analysis_authorized":False,"comparability_gate":"HOLD"}
    OUT.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines=["# A04 2023年10月〜2024年3月・原ダッシュと当日脚注の範囲対応","",
           f"記録日時（日本時間）: {now}","",
           f"- Excel原本・SHA-256確認: {len(items)}件",
           f"- 15病床関連列の原ダッシュ: {len(records)}セル",
           f"- 同日原文の「医療機関との調整中」脚注に合う候補: {by_reason['explicit_adjustment_note_candidate']}セル",
           f"- 同日脚注の根拠がない/適用範囲不明: {by_reason['unresolved_not_assigned']}セル",
           f"- 複数脚注で曖昧: {by_reason['ambiguous_multiple_notes']}セル",
           "",
           "2023年10月のみ、明示された県・病床区分・列で脚注への**候補リンク**を作成。理由を確定した数ではない。"
           " 11月以降に10月脚注を転用しない。","",
           "## 一次資料",
           "- https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00023.html",
           "- https://www.mhlw.go.jp/content/001178676.pdf",
           "- https://www.mhlw.go.jp/content/001164508.pdf",
           "- https://www.mhlw.go.jp/content/001238243.pdf",
           "",
           "## 保存先",
           f"- {CSV.relative_to(ROOT)}",
           f"- {OUT.relative_to(ROOT)}",
           "",
           "全て原表記「－」のままで、欠測ゼロ変換・補間・集計・推測は一切しない。",
           "**期間横断比較可能性 HOLD / 解析許可 false**"]
    DOC.parent.mkdir(parents=True,exist_ok=True)
    DOC.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"recorded_jst":now,"dash_cells":len(records),"classification":dict(by_reason),
      "source_count":len(items),"analysis_authorized":False},ensure_ascii=False))

if __name__=="__main__": main()
