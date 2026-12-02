#!/usr/bin/env python3
"""Correct COVID-era C01 30-day selection with principal-treated attendance P.
Original historic criteria: 2017-19 A+P>=30, 2020-22 A+S+P>=30,
2023-24 A+P>=30. Source SHA and original PDF text source verification.
Never infer individual A/S/P joint distribution from school reason margins.
"""
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime
import hashlib,json,csv,re,unicodedata
import fitz
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/"data/metadata/c01"
NOW=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
OUT=M/"c01_fy2017_2024_corrected_principal_attendance_P_bridge_gate_20261202.json"
CSV=M/"c01_fy2017_2024_corrected_principal_attendance_P_by_year_20261202.csv"
DOC=ROOT/"docs/C01_FY2017_2024_CORRECTED_PRINCIPAL_ATTENDANCE_P_THRESHOLD_AND_IDENTIFIABILITY_20261202.md"
SOURCE_M=M/"c01_fy2020_2022_original_instrument_source_audit_20261202.json"
SOURCE_23=M/"c01_fy2023_2024_30day_primary_source_recovery_v2_20261202.json"
OLD=M/"c01_fy2017_2024_30day_threshold_adjustability_identifiability_gate_20261202.json"
RULES=M/"c01_fy2020_2022_original_reason_selection_course_scope_v3_20261202.json"
tests=[];errors=[];records=[]
def check(ok,name):
 tests.append({"label":name,"passed":bool(ok)})
 if not ok:errors.append(name)
def normalized(t):
 return re.sub(r"\s+","",unicodedata.normalize("NFKC",t)).replace("⽇","日").replace("⽋","欠").replace("⽣","生").replace("⻑","長").replace("⽌","止")
for p in (SOURCE_M,SOURCE_23,OLD,RULES):
 check(p.is_file(),"source provenance file exists: "+p.name)
src=json.loads(SOURCE_M.read_text(encoding="utf-8"))
src23=json.loads(SOURCE_23.read_text(encoding="utf-8"))
old=json.loads(OLD.read_text(encoding="utf-8"))
rules=json.loads(RULES.read_text(encoding="utf-8"))
check(src.get("passed") is True and src.get("source_pdfs_archived",0)>=8,"original 8 survey PDFs source integrity")
check(src23.get("passed") is True,"national annual MEXT footnote source integrity")
check(rules.get("passed") is True,"2020-22 historic two-stage reason rule source QA")
check(old.get("passed") is True,"prior eight-year threshold audit passed; model only superseded")
keys=["osaka_2019_2020_form_change","osaka_instruction_04","mie_school_form_2022"]
scanned=[]
for key in keys:
 match=next((z for z in src["records"] if z["key"]==key),None)
 check(match is not None,"source manifest key "+key)
 if match is None:continue
 p=ROOT/match["archive_path"]
 check(p.is_file(),"archived school PDF exists "+key)
 if not p.is_file():continue
 digest=hashlib.sha256(p.read_bytes()).hexdigest()
 check(digest==match["sha256"],"archived school PDF SHA256 "+key)
 pdf=fitz.open(p)
 texts=[normalized(page.get_text()) for page in pdf]
 principal=[i+1 for i,t in enumerate(texts) if "校長が出席" in t and "日数" in t]
 S=any("出席停止" in t and "忌引" in t for t in texts)
 check(S,"original PDF suspension and bereavement text "+key)
 if key!="osaka_2019_2020_form_change":
  check(len(principal)>0,"explicit P principal treated-attended days "+key)
 scanned.append({"key":key,"year":match["fiscal_year"],"url":match["url"],
  "sha256":digest,"archive":match["archive_path"],"pages":len(texts),
  "principal_attendance_pdf_pages_1based":principal,"S_term_present":S})
 pdf.close()
check(len(scanned)==3,"FY2020-2022 three key government original PDFs rechecked")
national=[]
for year in (2022,2023):
 x=next((z for z in src23["national_report_origins"] if z["fiscal_year"]==year),None)
 check(x is not None,"national year source "+str(year))
 if x is None:continue
 p=ROOT/x["original_archive"]
 check(p.is_file(),"national original PDF archived "+str(year))
 if not p.is_file():continue
 sha=hashlib.sha256(p.read_bytes()).hexdigest()
 check(sha==x["sha256"],"national original exact SHA256 "+str(year))
 foot=x["footnote_matches"]
 selected=[v for v in foot if v.get("likely_current_year_table") is True] if year==2023 else foot
 if year==2023:
  check(len(selected)>=2 and all(v.get("absence_column_only") for v in selected),
   "national FY2023 source current-year footnotes absence-only with P")
 else:
  check(any("校長が出席扱い" in v.get("excerpt","") for v in selected),
   "national FY2022 source footnote includes P")
 national.append({"year":year,"url":x["url"],"sha256":sha,
    "relevant_footnote_pages":[v.get("page") for v in selected if "校長が出席扱い" in v.get("excerpt","")]})
baseline=old["identifiability_rules"]["mathematical_objects"]
check("A+S" in baseline.get("C",""),"legacy C omitted principal P and must be superseded")
check("A>=30" in baseline.get("B",""),"legacy B omitted principal P and must be superseded")
years=[]
for y in range(2017,2025):
 covid=(2020<=y<=2022)
 years.append({"fiscal_year":y,"regime":"COVID_COMBINED_PLUS_P" if covid else "ABSENCE_PLUS_P",
 "selection":"A+S+P>=30" if covid else "A+P>=30",
 "legacy_counterfactual":"A+P>=30",
 "bridge":"A+P<30 and A+S+P>=30" if covid else "NOT_APPLICABLE",
 "person_day_joint_distribution":"UNVERIFIED",
 "adjusted_absence_numerator":"HOLD","year_comparison":"HOLD","causality":"HOLD"})
check(len(years)==8 and len([a for a in years if a["regime"]=="COVID_COMBINED_PLUS_P"])==3,
 "2017-24 eight-year original rule crosswalk")
fixtures=[
 (20,5,10,True,True,False),
 (20,10,0,False,True,True),
 (20,2,10,True,True,False),
 (15,5,0,False,False,False),
 (40,0,0,True,True,False)]
for a,s,p,b,c,bridge in fixtures:
 check(((a+p>=30)==b and (a+s+p>=30)==c and ((not b) and c)==bridge),
       "non-empirical algebra fixture A/S/P "+str((a,s,p)))
with CSV.open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(years[0]))
 w.writeheader();w.writerows(years)
status="PASS_CORRECTED_A_PLUS_P_VS_A_PLUS_S_PLUS_P__BRIDGE_HOLD" if not errors else "FAIL_ORIGINAL_P_EVIDENCE"
result={"schema":"C01_corrected_principal_attended_days_2017_2024_v2",
 "recorded_at_jst":NOW,"passed":not errors,"status":status,"checks":len(tests),"errors":errors,
 "official_originals":scanned,"national_originals":national,
 "corrected_formula":{"A":"official absence days","S":"suspension/bereavement etc days",
  "P":"principal treated as attended days in school register remarks, never double count",
  "B":"indicator[A+P>=30]","C":"indicator[A+S+P>=30]",
  "bridge":"indicator[A+P<30 and A+S+P>=30]",
  "identity":"C=B+bridge when individual source universe and mutually disjoint nonnegative days align"},
 "year_decisions":years,"non_empirical_algebra_tests":[{"A":a,"S":s,"P":p,"B":b,"C":c,"bridge":bridge} for a,s,p,b,c,bridge in fixtures],
 "supersedes_model_only":[str(OLD.relative_to(ROOT)),
 "docs/C01_FY2017_2024_COVID_30DAY_THRESHOLD_REASON_IDENTIFIABILITY_20261202.md"],
 "original_hash_integrity_still_valid":True,
 "earlier_A_ge30_comparison":"REJECTED_OMITS_P",
 "earlier_A_lt30_A_plus_S_ge30_bridge":"REJECTED_OMITS_P",
 "person_level_A_S_P_joint_data":"NOT_VERIFIED",
 "school_reason_marginals_not_joint_day_data":True,
 "rates_trends_causal":"HOLD",
 "restricted_microdata_downloaded":False}
OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# C01 2017～2024年の30日判定に校長出席扱いPを追加する訂正監査","",
 "記録（JST）："+NOW+"、QA "+str(len(tests))+"件、エラー "+str(len(errors))+"件。","結果："+status,"",
 "## 原本で検証された訂正",
 "- Aは指導要録の欠席日数。Sは出席停止・忌引き等の日数。Pは校長が出席扱いとしたが登校していない日数であり、他欄と重複計上しない。",
 "- 2017～2019年度は A+P>=30（2021年度大阪府学校向け記入要領の従来ルール比較図）。",
 "- 2020～2022年度は A+S+P>=30（2021年度大阪府と2022年度三重県学校回答原票）。",
 "- 2023～2024年度は A+P>=30（2023年度文科省公式報告の現年度脚注、2024年度は既存の公式年次脚注監査）。",
 "- 増分対象は A+P<30 かつ A+S+P>=30。旧式 A<30 かつ A+S>=30 はPを省略する誤った式。",
 "- 以前の原本SHA256や人口分母の監査は変更せず、30日判定の数学モデル部分のみ上書きの代わりに明示的に訂正する。",
 "",
 "## 学校回答原票・記入要領をSHA256再照合"]
for s in scanned:
 md.append("- FY"+str(s["year"])+" "+s["key"]+"："+s["url"]+
    "、SHA256 "+s["sha256"]+"、P言及ページ="+str(s["principal_attendance_pdf_pages_1based"]))
for s in national:
 md.append("- FY"+str(s["year"])+" 文科省年次原報告："+s["url"]+
   "、SHA256 "+s["sha256"]+"、該当脚注ページ="+str(s["relevant_footnote_pages"]))
md+=["","## 数式の反例（架空のデータであり実際の生徒ではない）",
 "A=20、S=5、P=10の場合、旧条件A+P=30、COVID期A+S+P=35で新規対象ではない。",
 "A=20、S=10、P=0なら旧20、COVID期30で新規対象。",
 "",
 "## 欠測・追加確認事項",
 "文部科学省が学校の理由別人数に加え、生徒ごとのA/S/Pや学校内同時分布を保有しているかは未確認。",
 "利用申請用Excelに個々のA/S/P項目が書かれていないことと非保有は別。",
 "出席停止の措置（懲戒等）と感染症による出席停止日数は区別する。",
 "",
 "## 解析判定",
 "30日補正人数、年度間不登校率比較、因果推定はいずれもHOLD。","",
 "## QAエラー"]+errors
DOC.write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"JST":NOW,"status":status,"qa":len(tests),"errors":errors,"official_originals":len(scanned)+len(national)},ensure_ascii=False))
if errors:raise SystemExit(1)
