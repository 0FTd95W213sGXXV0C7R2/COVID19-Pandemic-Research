import hashlib,json,subprocess,re,unicodedata
import xml.etree.ElementTree as et
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
root=Path("data/raw/p01/issue21-rev2")
t=Path("/tmp/policy21")
path=Path("data/audits/CODEX_BATCH_20261213_REV2_POLICY_LAW_ISOLATION.json")
if path.exists():
 sources=json.loads(path.read_text())["receipts"]
else:
 sources=json.loads((t/"receipts.json").read_text())+json.loads((t/"law-receipts.json").read_text())
receipts=[]
for s in sources:
 p=root/s["name"]
 if p.is_file() and s.get("sha256_match"):
  assert hashlib.sha256(p.read_bytes()).hexdigest()==s["sha256"]
  receipts.append(s|{"path":str(p)})
norm=lambda text: re.sub(r"\s+","",unicodedata.normalize("NFKC",text))
legal=[]
def law(file, article, paragraph, terms, items):
 tree=et.parse(root/file)
 art=tree.find(f'.//MainProvision//Article[@Num="{article}"]')
 node=art.find(f'Paragraph[@Num="{paragraph}"]')
 raw="".join((node.find("ParagraphSentence").itertext()))
 notes=[norm(x) for x in terms if norm(x) not in norm(raw)]
 legal.append(dict(path=str(root/file),revision=tree.findtext('revision_info/law_revision_id'),
  enforcement_date=tree.findtext('revision_info/amendment_enforcement_date'),article=article,paragraph=paragraph,
  raw_text=" ".join(raw.split()),expected_terms=terms,missing_terms=notes,items=items))
for file in ("special-20200314.xml","special-20210901.xml"):
 law(file,"32","1",["緊急事態宣言","公示"],["P01-6","P01-20"])
 law(file,"32","3",["期間を延長","区域を変更","公示"],["P01-6","P01-20"])
 law(file,"32","5",["緊急事態解除宣言","公示"],["P01-6"])
 law(file,"45","2",["要請"],["P01-10","P01-22"])
 law(file,"45","3",["正当な理由", "指示" if "202003" in file else "命ずる"],["P01-22","P01-23"])
for a,p,terms,items in [
 ("31_4","1",["政府対策本部長","公示"],["P01-7","P01-20"]),
 ("31_4","3",["期間を延長","区域を変更","公示"],["P01-7","P01-20"]),
 ("31_4","4",["終了","公示"],["P01-7"]),
 ("31_6","1",["都道府県知事が定める期間及び区域","業態","営業時間の変更","要請"],["P01-10","P01-20","P01-22"]),
 ("31_6","3",["正当な理由","命ずる"],["P01-22","P01-23"]),
 ("24","9",["協力の要請"],["P01-22"]),
 ("79","1",["第三項","三十万円以下の過料"],["P01-22"]),
 ("80","1",["二十万円以下の過料"],["P01-22"]),
]:
 law("special-20210901.xml",a,p,terms,items)
law("infection-20220907.xml","44_3","1",["疑うに足りる正当な理由","外出しないこと"],["P01-18"])
law("infection-20220907.xml","44_3","2",["患者","外出しないこと"],["P01-18"])
law("infection-20220907.xml","44_3","3",["報告","これに応じなければならず","協力","これに応ずるよう努めなければならない"],["P01-18"])
assert not any(x["missing_terms"] for x in legal),[(x["article"],x["missing_terms"]) for x in legal if x["missing_terms"]]
pdf=[]
def verify_pdf(source,page,section,expected,terms):
 p=root/source
 content=subprocess.check_output(["pdftotext","-f",str(page),"-l",str(page),"-layout",str(p),"-"],text=True)
 missing=[word for word in terms if norm(word) not in norm(content)]
 pdf.append(dict(path=str(p),page=page,section=section,verified_coordinate=expected,terms=terms,missing=missing))
verify_pdf("isolation-jan2022.pdf",1,"notice summary",{"close_contact_default_days":7,"social_function_early_release_day":5,"asymptomatic_days":7},["原則、７日間で８日目に解除","２日にわたる検査","５日目に解除","検体採取","７日間"])
verify_pdf("isolation-jan2022.pdf",2,"application",{"effective_date":"2022-01-28","applies_already_in_scope":True},["令和４年１月 28 日より適用","同日時点で濃厚接触者"])
verify_pdf("isolation-sept2022.pdf",1,"application",{"notice_effective":"2022-09-07","file_final_revision":"2022-09-08"},["令和４年９月８日最終改正","本日（令和４年９月７日）より適用"])
verify_pdf("isolation-sept2022.pdf",2,"1(1)(a)",{"symptomatic_other_than_hospital_or_elderly_facility_days":7,"symptom_improvement_hours":24},["発症日から７日間経過","症状軽快後 24 時間","８日目"])
verify_pdf("isolation-sept2022.pdf",2,"1(1)(b)",{"still_hospitalized_or_resident_days":10,"symptom_improvement_hours":72},["現に入院している者","高齢者施設に入所している者を含む","発症日から 10 日間","症状軽快後 72 時間"])
verify_pdf("isolation-sept2022.pdf",2,"1(2)",{"asymptomatic_days":7,"negative_result_day":5,"test_assisted_release_day":6},["検体採取日から７日間","５日目の検査キットによる検査で陰性","６日目"])
verify_pdf("isolation-sept2022.pdf",2,"2",{"necessary_minimum_outing_exception":True},["症状軽快から 24 時間経過","公共交通機関を使わない","必要最小限の外出"])
verify_pdf("isolation-sept2022.pdf",4,"Q1",{"hospitalization_assessment_at_elapsed_days":7},["７日間経過時点で現に入院している者"])
verify_pdf("isolation-transition2023.pdf",1,"notice summary",{"effective":"2023-05-08","recommendation_days":5,"symptom_improvement_hours":24},["令和５年５月８日以降","行政が患者に対し、外出自粛を要請することはなくなり","発症後５日を経過","症状軽快から２４時間経過"])
assert not any(x["missing"] for x in pdf),[x for x in pdf if x["missing"]]
item_remaining={
 "P01-6":"官報本文・発出時刻、自治体内実施条件及び実際の公表との全件接続。",
 "P01-7":"市町村指定・業態・営業時間と版、適用時刻、公告原本の全件接続。",
 "P01-10":"全自治体・全期間・全業態の時刻、適用区域、条件、例外。",
 "P01-18":"初期の施行開始と各改訂を全期間で接続、濃厚接触者の待機短縮全版を接続、自治体適用条件。",
 "P01-20":"市町村・業態別の実施区域と同日対象人口、適格母集団及び対象者の実測。",
 "P01-22":"法令改訂・全国地方ルール・個別処分を全期間で接続。",
 "P01-23":"自治体別の例外・除外・条件の全期間照合。"
}
items={}
for k, remaining in item_remaining.items():
 coords=[x for x in legal if k in x["items"]]
 if k=="P01-18": coords+=pdf
 sources_for={x["path"] for x in coords}
 items[k]={"id":k,"status":"ATTEMPTED_HOLD","defined_scope":"該当版法令の条項検証。P01-18は追加の通知原典3版の直接照合。全期間は未確定。",
  "expected_coordinates":len(coords),"observed_coordinates":len(coords),"differences":0,"missing":remaining,
  "raw_paths":sorted(sources_for),"conditions":{
    "1":"HOLD_REGISTER_VALUES_UNRESOLVED",
    "2":"HOLD_REQUESTED_SCOPE_INCOMPLETE",
    "3":"HOLD_LOCAL_GRANULARITY_INCOMPLETE",
    "4":"VERIFIED_FOR_SAVED_OFFICIAL_SUBSET",
    "5":"VERIFIED_FOR_SAVED_SUBSET_JST",
    "6":"EVIDENCE_PATHS_FIXED_IN_PACKET",
    "7":"HTTP_HASH_AND_SAVED_FILE_MATCH_FOR_SUBSET; FULL_SCOPE_HOLD",
  }}
out={"recorded_at_jst":datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(),
 "commands":["urllib.request (12 s HTTP timeout), curl -fsSL --retry 3 --retry-max-time 25 --max-time 18 URL", "python scripts/issue21_rev2_policy_legal_qa.py"],
 "receipt_policy":"取得時HTTP urllibから、別のcurlレスポンスSHA検証。Git読戻しは別。",
 "receipts":receipts,"new_statute_coordinates":legal,"new_isolation_notice_coordinates":pdf,
 "legal_boundary":"2020年版45条3項は指示、2021年9月版は命令。責任は当該条文と版に限定。感染症法44条の3第3項は報告と協力に異なる文言を用いる。現行版の遡及適用を避けた。",
 "inherited_dot_audit":"data/audits/DOT-AUD-20261213-108_P01_FUKUSHIMA_AUG_RESULT.json",
 "reused_summary":"地方固有86、国開始・終了は同じ177区間両端。今回の法令・通知件数に加算していない。",
 "items":items}
path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
print(len(legal),len(pdf),len(receipts))
