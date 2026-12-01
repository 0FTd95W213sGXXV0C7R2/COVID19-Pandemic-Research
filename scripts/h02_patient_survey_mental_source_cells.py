#!/usr/bin/env python3
"""H02 2017/2020/2023 national Patient Survey primary 2023 Z3-2:
archival factual source cells of estimated patient numbers at survey day.
No time-series statistical analysis, annual interpolation or causal inference."""
import csv,io,json,hashlib
from decimal import Decimal
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1];META=ROOT/"data/metadata/h02";DOC=ROOT/"docs"
audit=json.loads((META/"h02_patient_survey_2023_official_z3_2_z146_source_audit_20261201.json").read_text(encoding="utf-8"))
source=next(x for x in audit["originals"] if x["key"]=="historical_patient_z3_2")
if not source["sha256"] or not source["raw_path"]:raise ValueError("Original source binary missing")
b=(ROOT/source["raw_path"]).read_bytes()
if hashlib.sha256(b).hexdigest()!=source["sha256"] or len(b)!=source["bytes"]:raise ValueError("Source checksum mismatch")
rows=list(csv.reader(io.StringIO(b.decode(source["encoding"]))))
if not rows[0][0].startswith("令和５年") or not rows[1][1].startswith("推計患者数の年次推移"):
    raise ValueError("Unexpected original table title")
if len(rows[12])<31 or len(rows[13])<31:raise ValueError("Unexpected 30-column yearly schema")
periods=[(2017,"２９年",22),(2020,"令和２年",25),(2023,"５年",28)]
for y,needle,start in periods:
    if needle not in rows[12][start]:raise ValueError(f"Source header mapping wrong for {y}")
    if rows[13][start:start+3]!=["総数","入院","外来"]:raise ValueError("Source setting labels changed")
categories=[
(30,"mental_and_behavioral_disorders","Ⅴ　精神及び行動の障害"),
(31,"schizophrenia_spectrum","統合失調症"),
(32,"mood_disorders","気分"),
(33,"neurotic_stress_somatoform","神経症性障害")]
at=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
ledger=[];check=[]
for line,code,name in categories:
    row=rows[line-1]
    if name not in row[0]:raise ValueError("Source disease classification missing "+str(line))
    for y,_,col in periods:
        vals=[Decimal(row[col+k]) for k in range(3)]
        if any(x<0 for x in vals):raise ValueError("Negative published patient estimate")
        residual=vals[1]+vals[2]-vals[0]
        if abs(residual)>Decimal("0.11"):raise ValueError(f"Patient source split exceeds rounding tolerance {y} {name} {residual}")
        check.append({"year":y,"disease":code,"difference_thousands":str(residual),"status":"WITHIN_PUBLISHER_0_1_THOUSAND_ROUNDING"})
        for j,setting in enumerate(["all_inpatient_outpatient","inpatient","outpatient"]):
            ledger.append({"survey_year":y,"disease_category":code,"source_disease_label":row[0],
                "care_setting":setting,"published_estimated_patients_thousand":str(vals[j]),
                "unit":"thousand_persons","observation":"survey_day_estimated_patient_count",
                "source_edition":"2023_patient_survey_historical_table_Z3-2",
                "source_source_url":source["download_url"],
                "original_source_path":source["raw_path"],"original_sha256":source["sha256"],
                "source_csv_line":line,"source_cell":chr(65+col+j)+str(line),
                "record_status":"SOURCE_EXTRACTED__CROSS_WAVE_DEFINITIONS_NOT_FULLY_RECONCILED",
                "recorded_at_jst":at})
if len(ledger)!=36 or len(check)!=12:raise ValueError("Wrong source cell count")
output="h02_patient_survey_2017_2020_2023_mental_original_cells_20261201"
with (META/(output+".csv")).open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(ledger[0]));w.writeheader();w.writerows(ledger)
manifest={"schema":"h02_patient_survey_2023_edition_2017_2020_2023_source_cells_v1",
    "recorded_at_jst":at,"source_statInfId":source["id"],"source_sha256":source["sha256"],
    "source_path":source["raw_path"],"years":[2017,2020,2023],
    "published_cells_transcribed":36,"disease_categories":4,"patient_settings":3,
    "inpatient_outpatient_additivity_rounded_checks":check,"within_0_11_thousand":12,
    "definition":"Patient Survey one-day estimated patients, not total continuously treated patients",
    "known_borders":"Official source notes ICD10 changes in 2008 and 2017 and the table uses ICD10(2013) edition; public 2017/2020/2023 are in current edition, but source coding and survey handling changes require review.",
    "statistical_analysis":False,"growth_rates_computed":False,"policy_effect_computed":False,
    "formal_research_adoption":"SOURCE_CELLS_VERIFIED__NO_CROSS_WAVE_EFFECT_CLAIMS"}
(META/(output+".json")).write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
doc=[
"# H02 患者調査：2017・2020・2023年の精神疾患・受療内訳を原表セルで監査",
"",f"記録日時（日本時間）：{at}","",
"一次出典：https://www.e-stat.go.jp/stat-search/files?stat_infid=000040234247",
"原Excel/CSVではなく、**公式CSV原バイト**を保全しSHA256を照合した。",
"",
"## 確認した原表",
"2023年版患者調査の全国編Z3-2「推計患者数の年次推移，入院－外来×傷病分類別（1996～2023年）」の公表行より、2017・2020・2023の3調査波を抽出。",
"対象：精神及び行動の障害、統合失調症等（再掲）、気分［感情］障害（再掲）、神経症性障害等（再掲）の4分類。",
"各分類に総数・入院・外来の3欄があり、**3年×4分類×3欄＝36原表セル**。",
"各セルの原CSV行と列、原本SHA256、版、分類をCSVへ保存。入院+外来と総数の差は公表単位（千人）の丸めを考慮し**0.1千人以内**を許容、12組とも合致。",
"",
"## 採用範囲と注意",
"- これは患者調査日に受診した人数の**推計患者数**。通院を継続する全患者の総数、年間の受診者数、病気が新たに発生した人数のいずれとも一致しない。",
"- 2017・2020・2023の３つの調査波であり、2018/2019/2021/2022を欠測として保持。欠測の年を補間しない。",
"- 同じ長期公表表であるが、ICD分類変更（2017年版対応）・調査実務や欠測の取り扱い等について根拠資料なしで因果推定をしない。",
"- 精神疾患の主傷病と副傷病の区別、精神科病院だけの患者と一般医療施設も含む患者の違いを保持。",
"- 公表値の年次比較や割合分析を行っていない。出典セルの再掲・内訳整合性の監査に限定。",
"",
"数値：data/metadata/h02/"+output+".csv",
"監査：data/metadata/h02/"+output+".json",
"原本：data/raw/mental_health/h02/patient_survey/mhlw_2023_z3_2_000040234247.csv",
"行政照会なし、独自統計分析なし。"
]
(DOC/"H02_PATIENT_2017_2020_2023_MENTAL_SOURCE_CELL_AUDIT_20261201.md").write_text("\n".join(doc)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":at,"cells":len(ledger),"additivity_checks":len(check)},ensure_ascii=False))
