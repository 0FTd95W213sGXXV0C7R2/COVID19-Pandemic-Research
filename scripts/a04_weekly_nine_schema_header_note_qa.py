#!/usr/bin/env python3
"""Audit A04 original weekly XLSX schema headers, notes and rate cells; no analysis."""
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "data/metadata/a04"
MAN = ROOT / "data/metadata/mhlw/weekly_inpatient_survey_manifest.json"
OLD = ROOT / "data/audits/mhlw/weekly_inpatient_survey_audit.json"
CELLS = MD / "source_cell_verification_audit.json"
SCHEMAS = MD / "weekly_nine_schema_boundary_review_20261202.json"
OUTPUT = MD / "weekly_nine_schema_excel_header_note_qa_20261202.json"
HEADERS = MD / "weekly_nine_schema_excel_column_qa_20261202.csv"
RATES = MD / "weekly_all_rate_original_token_qa_20261202.csv"
REPORT = ROOT / "docs/A04_WEEKLY_EXCEL_HEADER_NOTE_CELL_QA_20261202.md"
PREFS = ("北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 "
         "新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 "
         "奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 "
         "長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県").split()
PREF_SET = set(PREFS)
DASHES = {"－", "ー", "-", "―"}
EXTRA = {"2021-02-17", "2021-02-24", "2021-03-31", "2021-04-07",
         "2023-10-25", "2023-11-01", "2023-12-06", "2024-03-27"}
NOTES = re.compile(r"注\s*[0-9０-９一二三四五六七八九十]+\s*[：:]|修正|「[－ー―-]」")

def token(v):
    return "" if v is None else str(v).strip()

def kind(v):
    if not token(v): return "blank"
    if isinstance(v,(float,int)) and not isinstance(v,bool): return "numeric"
    if token(v) in DASHES: return "original_dash"
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?%", token(v)): return "literal_percent_string"
    return "other"

def pref(v):
    s = re.sub(r"[\s　]+", "", token(v))
    s = re.sub(r"^\d{1,2}", "", s)
    return s if s in PREF_SET else None

def headers(ws, first):
    d = {}
    for row in ws.iter_rows(min_row=1,max_row=first-1):
        for c in row:
            if token(c.value):
                d[(c.row,c.column)] = {"anchor":c.coordinate, "literal":token(c.value)}
    for rng in ws.merged_cells.ranges:
        left,top,right,bottom=rng.bounds
        if top >= first or (top,left) not in d: continue
        anchor = d[(top,left)]
        for row in range(top,min(bottom,first-1)+1):
            for col in range(left,right+1):
                d.setdefault((row,col),anchor)
    return d

def path_at(d,col,first):
    ans=[]; seen=set()
    for ri in range(1,first):
        t=d.get((ri,col))
        if t and t["anchor"] not in seen:
            seen.add(t["anchor"])
            ans.append(t)
    return ans

def csv_write(path,records):
    assert records, str(path)
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader();w.writerows(records)

def main():
    manifest=json.loads(MAN.read_text(encoding="utf-8"))
    original=json.loads(OLD.read_text(encoding="utf-8"))
    oldcells=json.loads(CELLS.read_text(encoding="utf-8"))
    schemas=json.loads(SCHEMAS.read_text(encoding="utf-8"))
    old={r["snapshot_date"]:r for r in original["snapshots"]}
    cached={r["date"]:r for r in oldcells["weekly"]["sources"]}
    groups={r["schema_id"]:r for r in schemas["schema_inventory"]}
    selected={r["representative_snapshot"] for r in groups.values()}|EXTRA
    records=sorted((r for r in manifest["results"] if r["status"]=="downloaded"),key=lambda r:r["snapshot_date"])
    assert len(records)==len(old)==len(cached)==171 and len(groups)==9
    assert len({r["representative_snapshot"] for r in groups.values()})==9
    assert selected<=set(r["snapshot_date"] for r in records)
    counts=Counter(); header_output=[]; rate_output=[]; representative=[]; dash_total=0; percent_literal_total=0
    for item in records:
        date=item["snapshot_date"]; oldr=old[date]; cr=cached[date]; sid=oldr["schema_id"]
        assert sid==cr["schema_id"] and item["sha256"]==cr["sha256"]
        p=ROOT/item["local_path"]; actual=hashlib.sha256(p.read_bytes()).hexdigest()
        assert actual==item["sha256"],date
        wb=load_workbook(p,data_only=True,read_only=False)
        try:
            ws=wb.worksheets[0]
            assert ws.title==cr["sheet"],date
            first_header=int(cr["header_row"]); namecol=int(cr["prefecture_column"])
            rows=[(ri,pref(ws.cell(ri,namecol).value)) for ri in range(first_header+1,ws.max_row+1)]
            rows=[x for x in rows if x[1] is not None]
            assert len(rows)==47 and {name for _,name in rows}==PREF_SET,(date,len(rows))
            first,last=rows[0][0],rows[-1][0]
            hm=headers(ws,first)
            special=date in selected
            cols=[]; rate_cols=[]
            for ci in range(1,ws.max_column+1):
                path=path_at(hm,ci,first)
                if not path: continue
                leaf=path[-1]["literal"]
                is_rate=bool(re.search(r"使用率|入院率|占有率",leaf))
                if not special and not is_rate:continue
                kinds=Counter(kind(ws.cell(ri,ci).value) for ri,_ in rows)
                assert sum(kinds.values())==47
                sample=[{"prefecture":name,"cell":f"{get_column_letter(ci)}{ri}",
                         "literal":token(ws.cell(ri,ci).value)} for ri,name in rows[:3]]
                rr={"date":date,"schema_id":sid,"source_sha256":actual,"source_url":item["source_url"],
                    "sheet":ws.title,"column":get_column_letter(ci),
                    "header_ancestors":json.dumps(path,ensure_ascii=False),
                    "leaf_label":leaf,"numeric":kinds["numeric"],"original_dash":kinds["original_dash"],
                    "blank":kinds["blank"],"literal_percent_string":kinds["literal_percent_string"],"other":kinds["other"],
                    "sample_original_cells":json.dumps(sample,ensure_ascii=False),
                    "comparison_gate":"HOLD"}
                if special:
                    header_output.append(rr)
                    cols.append({"column":get_column_letter(ci),"ancestors":path,
                                 "counts":dict(kinds),"samples":sample})
                if is_rate:
                    rate_cols.append(get_column_letter(ci))
                    rate_output.append(rr)
                    dash_total+=kinds["original_dash"]
                    percent_literal_total+=kinds["literal_percent_string"]
            if special:
                notes=[]
                for row in ws.iter_rows(min_row=last+1):
                    for c in row:
                        if isinstance(c.value,str) and NOTES.search(c.value):
                            notes.append({"cell":c.coordinate,"literal":c.value})
                representative.append({"date":date,"schema_id":sid,"role":"representative" if date in
                    {r["representative_snapshot"] for r in groups.values()} else "boundary_spotcheck",
                    "source_path":item["local_path"],"source_sha256":actual,
                    "first_prefecture_row":first,"last_prefecture_row":last,
                    "prefecture_column":get_column_letter(namecol),
                    "rate_columns":rate_cols,"columns":cols,"footnotes_after_data":notes,
                    "semantic_gate":"HOLD"})
            counts[sid]+=1
        finally:
            wb.close()
    # Exact original-token format controls. These distinguish percent-text from true missingness.
    rate_by={(r["date"],r["column"]):r for r in rate_output}
    checks=[("2021-02-17","HMR","numeric",47),
            ("2021-02-24","HMR","literal_percent_string",47),
            ("2021-03-31","HMR","literal_percent_string",47),
            ("2021-04-07","HMR","numeric",47),
            ("2023-11-01","HNT","original_dash",45),
            ("2023-12-06","HNT","original_dash",47)]
    format_spotchecks=[]
    for dt,columns,category,expected in checks:
        for col in columns:
            r=rate_by[(dt,col)]
            assert r[category]==expected,(dt,col,category,r[category])
            format_spotchecks.append({"date":dt,"column":col,"expected_kind":category,
                "matching_prefectures":r[category],"first_prefecture_original":
                json.loads(r["sample_original_cells"])[0]["literal"],
                "source_sha256":r["source_sha256"],"source_url":r["source_url"]})
    assert counts==Counter({sid:g["snapshots"] for sid,g in groups.items()})
    assert len([r for r in representative if r["role"]=="representative"])==9
    csv_write(HEADERS,header_output);csv_write(RATES,rate_output)
    now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat()
    out={"recorded_jst":now,"checked_sources":171,"schema_count":9,
         "prefecture_rows_rechecked":8037,"schema_counts":dict(counts),
         "selected_snapshot_count":len(representative),"header_column_entries":len(header_output),
         "all_snapshot_rate_column_entries":len(rate_output),"original_dash_on_rate_columns":dash_total,
         "literal_percent_string_on_rate_columns":percent_literal_total,
         "format_and_dash_spotchecks":format_spotchecks,
         "representative_and_boundary_evidence":representative,
         "outputs":[str(HEADERS.relative_to(ROOT)),str(RATES.relative_to(ROOT))],
         "method":"raw Excel SHA-256, exact worksheet cell position, merged-header ancestor expansion, literal tail note capture",
         "limitations":["The symbol －/ー/-/― is never converted to 0.","Semantic mapping from a footnote to an individual cell is NOT inferred.","Percent/rate numbers are not rescaled or recalculated.","Date-specific reporting period and population differences remain HOLD."],
         "semantic_gate":"HOLD","analysis_authorized":False}
    OUTPUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines=["# A04 週次調査：原Excelの9様式代表列・脚注・原セル座標監査","",
           f"実行日時（日本時間）: {now}","",
           f"- 原本SHA-256再確認: {len(records)}/171",
           "- 47都道府県行の再確認: 8037/8037",
           "- 様式構造: 9種、時系列連続期間は10（2021-01-13に単発様式）",
           f"- 代表＋境界時点: {len(representative)}",
           f"- 代表＋境界の原列/多段見出し: {len(header_output)} 件",
           f"- 全171時点の使用率・入院率等の原列プロファイル: {len(rate_output)} 件",
           f"- 使用率候補列の原ダッシュ表記: {dash_total} セル（数値化・ゼロ変換禁止）",
           f"- 使用率候補列の原パーセント文字列: {percent_literal_total} セル（数値換算なし）",
           "- 2021-02-24および2021-03-31のH/M/R列は全47県で%付き文字列。2021-04-07は数値形式。",
           "- 2023-11-01のH/N/T列は各45県で－、2023-12-06は各47県で－。すべて原表記保持。",
           "",
           "## 受入判定",
           "原表構造・出典・セル位置の保存: VERIFIED。定義の異なる期間の結合: HOLD。統計解析: 未実施。","",
           "## 一次資料",
           "- https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00023.html",
           "- https://www.mhlw.go.jp/content/001178676.pdf",
           "- https://www.mhlw.go.jp/content/001164508.pdf",
           "- https://www.mhlw.go.jp/content/001238243.pdf",
           "",
           "## 生成済み再現データ",
           f"- {OUTPUT.relative_to(ROOT)}",
           f"- {HEADERS.relative_to(ROOT)}",
           f"- {RATES.relative_to(ROOT)}",
           "",
           "原セル単位の脚注意味は日付・県・列で再審査。2021年初期の率のスケール変化は未確定。",
           "2024-02-02アーカイブ表示とリンク先PDFの2月7日表示の不一致は未解決。"
           ]
    REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({k:out[k] for k in
        ("recorded_jst","checked_sources","schema_count","selected_snapshot_count",
         "header_column_entries","all_snapshot_rate_column_entries",
         "original_dash_on_rate_columns","literal_percent_string_on_rate_columns",
         "semantic_gate","analysis_authorized")},ensure_ascii=False))

if __name__=="__main__":main()
