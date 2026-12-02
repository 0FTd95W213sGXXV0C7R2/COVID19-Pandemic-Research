#!/usr/bin/env python3
"""Audit original 2020–2022 MEXT e-Stat 4-1-1 reason cell identities.

Directly verify illness, economic, nonattendance, COVID avoidance and other
sum to combined long-absence total for 3 school stages x 4 owners x 3 years.
Do not label (other+COVID) an actual A<30 bridge. The two-step source rule
is based on historical reason-day conventions, not necessarily an individual
FY2023-compatible A>=30 indicator including principal attendance treatment.
"""
from io import BytesIO
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json,csv,hashlib
import openpyxl
ROOT=Path(__file__).resolve().parents[1];M=ROOT/"data/metadata/c01"
SOURCE=M/"c01_fy2020_2022_reason_original_4_1_1_source_cells_20261202.json"
RULE=M/"c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json"
OUT=M/"c01_fy2020_2022_reason_source_category_36_owner_stage_cell_qa_20261202.json"
CSV=M/"c01_fy2020_2022_reason_source_category_36_owner_stage_cell_qa_20261202.csv"
DOC=ROOT/"docs/C01_FY2020_2022_REASON_CATEGORY_ORIGINAL_36_CASES_AND_BRIDGE_BOUND_LIMIT_20261202.md"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
STAGES={"elementary":(10,13,16,19,"小学校"),"junior_high":(22,25,28,31,"中学校"),
        "elementary_junior_combined":(34,37,40,43,"小・中合計")}
OWNER=["national","public","private","all"]
OWNER_JP=["国立","公立","私立","計"]
COLUMNS={"enrolled":"E","illness":"F","economic":"G","nonattendance":"H",
 "90_or_more_absences_within_nonattendance":"I","ten_or_fewer_attendance_days_within_nonattendance":"J",
 "zero_attendance_days_within_nonattendance":"K","COVID_avoidance":"L","other":"M",
 "combined_long_absence_total":"N"}
CHECK=[];ERR=[];ROWS=[];DOCS=[]
def qa(ok,desc):
 CHECK.append({"test":desc,"passed":bool(ok)})
 if not ok:ERR.append(desc)
def count(ws,col,r):
 x=ws[f"{col}{r}"].value
 if isinstance(x,bool) or not isinstance(x,(int,float)) or x<0 or int(x)!=x:
  raise ValueError(f"Invalid original person count {ws.title}!{col}{r} = {x!r}")
 return int(x)
src=json.loads(SOURCE.read_text(encoding="utf-8"))
rule=json.loads(RULE.read_text(encoding="utf-8"))
qa(src.get("passed") is True and len(src.get("original_workbooks",[]))==3,"three government eStat 4-1-1 original source files audited")
qa(rule.get("passed") is True and rule.get("two_stage_selection",{}).get("cross_year_threshold_rule")=="CONSISTENT_AT_DOCUMENT_LEVEL_FOR_2020_2022","original historical 2020-22 two-stage reason selection validated")
for file in src["original_workbooks"]:
 year=file["fiscal_year"];path=ROOT/file["archive"]
 try:
  raw=path.read_bytes()
  digest=hashlib.sha256(raw).hexdigest()
  qa(digest==file["SHA256"],f"FY{year} native original reason XLSX SHA256 unchanged")
  book=openpyxl.load_workbook(BytesIO(raw),read_only=True,data_only=True)
  qa(len(book.worksheets)==1,f"FY{year} expected one original 4-1-1 reason table")
  ws=book.worksheets[0]
  official_headers={"illness":"病気","economic":"経済的理由","nonattendance":"不登校",
   "COVID_avoidance":"新型コロナウイルスの感染回避","other":"その他","combined_long_absence_total":"計"}
  for key,name in official_headers.items():
   cell=f"{COLUMNS[key]}9"
   qa(name in str(ws[cell].value or ""),f"FY{year} 4-1-1 original {cell} category header: {name}")
  DOCS.append({"year":year,"official_original":file["official_source_url"],"SHA256":digest,
      "archive":file["archive"],"original_sheet":ws.title})
  for stage,config in STAGES.items():
   for owner,original_row,expected_owner in zip(OWNER,config[:4],OWNER_JP):
    stage_text=str(ws[f"A{original_row}"].value or "")
    owner_text=str(ws[f"B{original_row}"].value or "")
    unit_text=str(ws[f"C{original_row}"].value or "")
    qa(stage_text==config[4] and owner_text==expected_owner and unit_text=="人数",
       f"FY{year} {stage}/{owner} original sheet row identity A/B/C{original_row}")
    values={key:count(ws,col,original_row) for key,col in COLUMNS.items()}
    categories=values["illness"]+values["economic"]+values["nonattendance"]+values["COVID_avoidance"]+values["other"]
    qa(categories==values["combined_long_absence_total"],
      f"FY{year} {stage}/{owner} F+G+H+L+M exact N total")
    qa(values["combined_long_absence_total"]<=values["enrolled"],
      f"FY{year} {stage}/{owner} published total does not exceed enrolled")
    for child in ("90_or_more_absences_within_nonattendance","ten_or_fewer_attendance_days_within_nonattendance","zero_attendance_days_within_nonattendance"):
     qa(values[child]<=values["nonattendance"],f"FY{year} {stage}/{owner} {child} subset of nonattendance")
    ROWS.append({"fiscal_year":year,"school_stage":stage,"school_ownership":owner,
     "source_row":original_row,**values,
     "non_COVID_original_three_reasons":values["illness"]+values["economic"]+values["nonattendance"],
     "COVID_plus_other_marginal":values["COVID_avoidance"]+values["other"],
     "source_reason_sum_verified":categories==values["combined_long_absence_total"],
     "original_statInfId":file["statInfId"],"original_sha256":digest,
     "bridge_exact_count":"NOT_IDENTIFIED",
     "reconstructed_absence_only_total":"NOT_IDENTIFIED",
     "comparability_of_rates":"HOLD"})
  book.close()
 except Exception as ex:ERR.append(f"FY{year} original reason categories: {type(ex).__name__}: {str(ex)[:230]}")
qa(len(ROWS)==36,"3 original years x 3 school groups x 4 owner cells verified")
qa(len(DOCS)==3,"three SHA-verified government eStat 4-1-1 original Excel")
for year in (2020,2021,2022):
 for stage in STAGES:
  d={v["school_ownership"]:v for v in ROWS if v["fiscal_year"]==year and v["school_stage"]==stage}
  if len(d)!=4:continue
  for key in COLUMNS:
   qa(d["all"][key]==sum(d[o][key] for o in ("national","public","private")),
      f"FY{year} {stage} original {key} three owners sum to all")
 for owner in OWNER:
  d={v["school_stage"]:v for v in ROWS if v["fiscal_year"]==year and v["school_ownership"]==owner}
  if len(d)!=3:continue
  for key in COLUMNS:
   qa(d["elementary_junior_combined"][key]==d["elementary"][key]+d["junior_high"][key],
      f"FY{year} {owner} original {key} elementary+junior equals combined")
qa(all(v["bridge_exact_count"]=="NOT_IDENTIFIED" for v in ROWS),
 "no marginal reason count mislabeled as exact 30day bridge")
if ROWS:
 with CSV.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(ROWS[0]));w.writeheader();w.writerows(ROWS)
status="PASS_FY2020_2022_REASON_MARGINAL_36_ORIGINAL_CASES__BRIDGE_COUNT_HOLD" if not ERR else "FAIL_ORIGINAL_REASON_SOURCE_QA"
out={"schema":"C01_FY2020_2022_original_reason_marginals_stage_ownership_integrity_v1",
 "recorded_at_jst":NOW,"passed":not ERR,"status":status,"checks":len(CHECK),"errors":ERR,
 "original_workbooks":DOCS,"owner_stage_year_cases":ROWS,
 "number_of_year_school_owner_cases":len(ROWS),
 "directly_verified_COVID_plus_other_marginals":"PUBLIC_AGGREGATE_COUNTS_NOT_BRIDGE_COUNTS",
 "hypothetical_bridge_upper_pool":"L_plus_M_is_only_a_CANDIDATE_envelope_conditional_on_original_reason_day_selectivity",
 "FY2023_compatible_A30_absence_only_numerator":"NOT_POINT_IDENTIFIED",
 "under30_A_plus_S30_bridge_count":"NOT_POINT_IDENTIFIED",
 "principal_attendance_record_convention":"REQUIRES_FURTHER_AUDIT",
 "reason_labels_not_correction_values":True,
 "cause_and_rates":"HOLD"}
OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
report=["# C01：2020～2022年度の長期欠席理由別原Excelを設置者×校種別に直接検証","",
 "監査日時（JST）："+NOW,"判定："+status+"。検証"+str(len(CHECK))+"件、エラー"+str(len(ERR))+"件。","",
 "## 一次資料の分類",
 "e-Stat表4-1-1原セル：F=病気、G=経済的理由、H=不登校、L=COVID感染回避、M=その他、N=長期欠席計。I/J/Kは不登校の内数であり、Nの足算に二重計上してはならない。",
 "年ごと3校種（小学校、中学校、小中合計）×4設置者（国、公、私、計）を検証。各セルは政府XLSX SHA256原本から再読込。","",
 "## 全国小中合計（公表理由別集計）",
 "| 年度 | 病気 | 経済的理由 | 不登校 | COVID感染回避 | その他 | 長期欠席計 |",
 "|---|---:|---:|---:|---:|---:|---:|"]
for q in ROWS:
 if q["school_stage"]=="elementary_junior_combined" and q["school_ownership"]=="all":
  report.append("| "+str(q["fiscal_year"])+" | "+str(q["illness"])+" | "+str(q["economic"])+
  " | "+str(q["nonattendance"])+" | "+str(q["COVID_avoidance"])+" | "+
  str(q["other"])+" | "+str(q["combined_long_absence_total"])+" |")
report+=["","## 誤用防止",
 "COVID感染回避+その他は、両理由区分の公表上の合計であって、欠席30日未満・合算30日以上の実人数ではない。",
 "2020～2022年度の学校配布原票は条件付きの理由分類ルールを持つが、年度横断で欠席日数Aの定義が同一とは証明できていない。",
 "従って、単純にN-(L+M)を2023年度方式での長期欠席数と見なすことは禁止する。追加の同時クロス集計を要する。",
 "","## 原ExcelとSHA256"]
for d in DOCS:report.append("- "+str(d["year"])+" "+d["official_original"]+" ／SHA256 "+d["SHA256"]+" ／"+d["archive"])
report+=["","## 研究採用ゲート","原本の理由別人数と足算はPASS。30日橋渡し群・2023年度方式に換算した2020～2022年度人数・不登校率比較・因果推定はHOLD。","",
 "## 検証エラー"]+ERR
DOC.write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"status":status,"checks":len(CHECK),"errors":ERR,
 "originals":len(DOCS),"cases":len(ROWS),
 "national":[{"year":x["fiscal_year"],"total":x["combined_long_absence_total"],
 "COVID":x["COVID_avoidance"],"other":x["other"],"nonattendance":x["nonattendance"]}
 for x in ROWS if x["school_stage"]=="elementary_junior_combined" and x["school_ownership"]=="all"]},ensure_ascii=False))
if ERR:raise SystemExit(1)
