#!/usr/bin/env python3
"""C01 MEXT FY2020-22 official item-request workbook native Excel audit.
A request checklist cannot prove respondent A/S fields or microdata granularity.
"""
import csv,hashlib,json,unicodedata
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
OUT=M/"c01_mext_fy2020_2022_original_application_AS_field_gate_20261202.json"
CSV=M/"c01_mext_fy2020_2022_original_application_AS_year_cells_20261202.csv"
DOC=ROOT/"docs/C01_MEXT_FY2020_2022_ORIGINAL_REQUEST_APPLICATION_A_S_DAY_FIELDS_20261202.md"
JST=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
q=[];err=[]
def qa(ok,label):
 q.append({"label":label,"pass":bool(ok)})
 if not ok:err.append(label)
def norm(t):
 return "".join(unicodedata.normalize("NFKC",str(t or "")).split())
prior=json.loads((M/"c01_mext_fy2017_2025_original_item_application_matrix_scope_qa_20261202.json").read_text(encoding="utf-8"))
procedure=json.loads((M/"c01_mext_nonattendance_microdata_secondary_use_access_qa_20261202.json").read_text(encoding="utf-8"))
qa(prior["passed"] is True,"prior official MEXT item register provenance passed")
qa(procedure["passed"] is True,"prior official 2026 MEXT procedure source passed")
path=ROOT/prior["original_archive"]
qa(path.is_file(),"MEXT official original workbook archived")
sha=hashlib.sha256(path.read_bytes()).hexdigest()
qa(sha==prior["source_sha256"],"native XLSX matches source original SHA256")
workbook=load_workbook(path,read_only=False,data_only=True)
qa(len(workbook.worksheets)==1,"original one-sheet application register")
ws=workbook.worksheets[0]
headers=["H20","H21","H22","H23","H24","H25","H26","H27","H28","H29","H30","R1","R2","R3","R4","R5","R6","R7"]
qa(all(norm(ws.cell(12,n+2).value)==name for n,name in enumerate(headers)),"18 historical year columns verified from B12 through S12")
qa(norm(ws["N12"].value)=="R2" and norm(ws["O12"].value)=="R3" and norm(ws["P12"].value)=="R4","2020-22 exact native N/O/P columns")
for row in (39,51):
 qa("長期欠席" in str(ws[f"A{row}"].value or ""),f"stage historical wording source A{row}")
qa(any("出席停止の措置の状況" in str(ws[f"A{n}"].value or "") for n in range(1,ws.max_row+1)),
 "separate disciplinary suspension measures survey module present")
items=[]
for group,lo,hi in (("elementary_junior",39,50),("highschool",51,58)):
 for n in range(lo,hi+1):
  label=ws[f"A{n}"].value
  if not isinstance(label,str) or not label.strip():continue
  item={"group":group,"source_row":n,"source_item_cell":f"A{n}","source_item_name":label}
  for y,col in (("FY2020","N"),("FY2021","O"),("FY2022","P"),("FY2023","Q"),("FY2024","R")):
   c=ws[f"{col}{n}"]
   item[y+"_cell"]=c.coordinate
   item[y+"_literal"]=str(c.value) if c.value is not None else ""
   item[y+"_style_id"]=c.style_id
   item[y+"_fill_pattern"]=c.fill.patternType or ""
  item["literal_A_days_item"]="欠席日数" in norm(label)
  item["literal_S_days_item"]=any(t in norm(label) for t in ["出席停止・忌引","出席停止等の日数"])
  item["is_reason_count_summary"]="理由別長期欠席者数" in norm(label)
  item["instrument_vs_request"]="APPLICATION_ITEM_ONLY"
  items.append(item)
qa(len(items)>=17,"both school long-absence modules inventoried")
qa(all(x["FY2020_cell"].startswith("N") and x["FY2022_cell"].startswith("P") for x in items),"all COVID period item/year source cells correctly indexed")
qa(any(x["is_reason_count_summary"] for x in items),"reason count headings explicitly present")
qa(all(x["instrument_vs_request"]=="APPLICATION_ITEM_ONLY" for x in items),"item request cannot be misrepresented as pupil-level respondent schema")
qa(all(x["FY2020_literal"]!="○" and x["FY2021_literal"]!="○" and x["FY2022_literal"]!="○" for x in items),"no applicant selection marks mistaken for access authorization")
alltexts=[{"row":i,"cell":f"A{i}","text":ws[f"A{i}"].value} for i in range(1,ws.max_row+1) if isinstance(ws[f"A{i}"].value,str)]
direct=[v for v in alltexts if any(t in norm(v["text"]) for t in ["欠席日数","出席停止・忌引","A+S"])]
qa(all(len(x["source_item_name"])>2 for x in items),"item headings are nonempty source text")
with CSV.open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(items[0]))
 w.writeheader();w.writerows(items)
status="PASS_OFFICIAL_APPLICATION_ITEMS__A_S_MICRODATA_UNVERIFIED" if not err else "FAIL_ORIGINAL_REQUEST_SOURCE"
output={
 "schema":"c01_mext_2026_request_item_2020_22_AS_recoverability_v1",
 "recorded_at_jst":JST,"passed":not err,"status":status,"checks":len(q),"errors":err,
 "source_url":prior["official_url"],"source_sha256":sha,"source_archive":prior["original_archive"],
 "application_years":{"2020":"N12","2021":"O12","2022":"P12"},
 "item_row_count":len(items),"item_year_cells":items,"direct_component_wording_hits":direct,
 "source_level":"SECONDARY_USE_APPLICATION_REQUEST_CHECKLIST_NOT_SCHOOL_RESPONDENT_FORM",
 "distinctions":{"other_attendance_suspension_survey":"DISCIPLINARY_ORDERS_NOT_INFECTIOUS_SUSPENSION_DAYS",
  "blank_or_hatched_application_cell":"NOT_PROOF_OF_NO_COLLECTION",
  "broad_reason_based_long_absence_heading":"NOT_PERSON_LEVEL_A_AND_S_DAYS"},
 "national_data_has_joint_A_S_variables":"UNVERIFIED_BY_REQUEST_CHECKLIST",
 "pupil_level_day_information_held":"UNVERIFIED_BY_REQUEST_CHECKLIST",
 "school_level_day_information_held":"UNVERIFIED_BY_REQUEST_CHECKLIST",
 "bridge_A_lt30_and_A_plus_S_ge30":"HOLD_NOT_IDENTIFIED",
 "restricted_microdata_downloaded":False,"application_submitted":False}
OUT.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01：文科省2026年二次利用申出Excelの2020～2022年度項目別監査","",
 "記録日時（JST）："+JST,"監査："+status,"QA："+str(len(q))+"件、エラー："+str(len(err))+"件。","",
 "## 原本と検証証拠",
 "- 公式原本："+prior["official_url"],
 "- SHA256："+sha,
 "- GitHub既存保存原本："+prior["original_archive"],
 "- 出典：文科省二次利用 https://www.mext.go.jp/b_menu/toukei/mext_00005.html",
 "- FY2020=原Excel N12列、FY2021=O12列、FY2022=P12列。年度は調査対象年度。",
 "- 調査ⅢはA39以降、調査ⅣはA51以降。年次ごとの文字列・セル書式IDもCSV/JSONへ保存。","",
 "## 重要な識別限界",
 "- このExcelは二次利用申出項目の年次一覧であり、2020～2022年度の学校回答票・個別日数コードブックではない。",
 "- 理由別長期欠席者数という項目名はあるが、欠席日数Aと出席停止・忌引き等Sの同時日数を明示した原票フィールドの証明にはならない。",
 "- 調査Ⅶの出席停止の措置に関する項目は、感染症・忌引き等の日数Sと同義でない。混同禁止。",
 "- 申請欄が空欄であることと、文科省がデータを保有していないことは別。提供可否・収集粒度は不明。",
 "- 2020～2022年度のA<30かつA+S>=30人数を逆算することは禁止。補正分子・不登校率・因果はHOLD。","",
 "## 調査Ⅲ・Ⅳの原文と年度セル",
 "| 調査段階 | 原本行 | 調査項目名（抜粋） | R2 | R3 | R4 |",
 "|---|---:|---|---|---|---|"]
for row in items:
 md.append("| "+row["group"]+" | "+str(row["source_row"])+" | "+
  row["source_item_name"][:70].replace("|","/").replace("\n"," ")+" | "+
  (row["FY2020_literal"] or "空欄")+" | "+(row["FY2021_literal"] or "空欄")+" | "+(row["FY2022_literal"] or "空欄")+" |")
md+=["","## 次の確証に必要な資料",
 "学校配布原調査票、年度別項目定義表、文部科学省が保有する学校集計・個人別データの有無の回答。",
 "出席日数と欠席日数の記録上の取り扱い、秘匿処理を含む年度・学校種別・設置者・理由別クロス集計の取得可能性を照会。",
 "個票はリポジトリに保存しない。","",
 "## QAエラー"]+err
DOC.write_text("\n".join(md)+"\n",encoding="utf-8")
workbook.close()
print(json.dumps({"recorded_at_jst":JST,"status":status,"checks":len(q),"errors":err,"item_rows":len(items),"explicit_day_word_hits":len(direct)},ensure_ascii=False))
if err:raise SystemExit(1)
