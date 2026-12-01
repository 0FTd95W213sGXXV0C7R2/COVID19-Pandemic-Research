#!/usr/bin/env python3
"""H02 K6 original-cell category crosswalk, 2019 exact scores to 2022 published bins.
Source consistency arithmetic and definitions only: no rates, statistical inference,
unobserved-year imputation, or claims that estimates are comparable across waves."""
import csv,hashlib,io,json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"data/metadata/h02";RAW=ROOT/"data/raw/mental_health/h02/k6";DOC=ROOT/"docs"
up=json.loads((META/"h02_k6_2019_2022_official_csv_binary_audit_20261201.json").read_text(encoding="utf-8"))
s={x["year"]:x for x in up["files"]}
if set(s)!={2019,2022} or any(not x["csv_like"] for x in s.values()):raise ValueError("Source originals unavailable")
def reader(y):
    entry=s[y]
    b=(ROOT/entry["raw_path"]).read_bytes()
    if hashlib.sha256(b).hexdigest()!=entry["sha256"]:raise ValueError("Raw SHA256 changed")
    return list(csv.reader(io.StringIO(b.decode(entry["encoding"]))))
r19=reader(2019);r22=reader(2022)
if not r19[1][1].startswith("世帯人員（12歳以上）") or not r22[1][1].startswith("第024表"):
    raise ValueError("Unexpected source publication")
if r19[3][2]!="総数" or r22[3][2].replace("　","").strip()!="総数":
    raise ValueError("Count header changed")
def count(v): 
    if not v.strip().isdigit():raise ValueError(f"Noninteger published cell {v!r}")
    return int(v.strip())
def scaled_categories(row):
    score=[count(x) for x in row[3:28]]
    if len(score)!=25:raise ValueError("2019 score cell count invalid")
    return [sum(score[i:j]) for i,j in [(0,5),(5,10),(10,15),(15,25)]]
date=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
out=[]
for yr,rows,line,source_type in [(2019,r19,8,"individual_score_0_to_24"),(2022,r22,5,"published_five_bands")]:
    row=rows[line-1];overall=count(row[2])
    if yr==2019:
        groups=scaled_categories(row);unk=count(row[28])
        # Values are rounded to thousands by publisher; keep cell sum difference, do NOT correct.
        source_ranges=["D8:H8","I8:M8","N8:R8","S8:AB8"]
        source_original_unknown="AC8"
    else:
        groups=[count(x) for x in row[3:7]];unk=count(row[7])
        source_ranges=["D5","E5","F5","G5"];source_original_unknown="H5"
    remainder=sum(groups)+unk-overall
    if abs(remainder)>40:raise ValueError(f"Large source total disagreement {yr}: {remainder}")
    for i,(title,n) in enumerate(zip(["0-4","5-9","10-14","15-24"],groups)):
        out.append({"survey_year":yr,"age":"12_plus","sex":"total","mental_distress_score_class":title,
           "published_estimated_people_thousands_or_grouped":n,"unit":"1000 persons",
           "source_category_method":source_type,
           "original_cell_range":source_ranges[i],"original_csv_line":line,
           "original_statInfId":s[yr]["id"],"original_sha256":s[yr]["sha256"],
           "sample_frame":"National Comprehensive Survey of Living Conditions health form; hospitalized persons excluded",
           "aggregation_status":"PUBLISHED_BAND" if yr==2022 else "SUM_OF_2019_ORIGINAL_ONE_POINT_CELLS",
           "adoption_status":"SOURCE_CELLS_CONFIRMED__CROSS_WAVE_DEFINITION_REVIEW_PENDING",
           "recorded_at_jst":date})
    meta={"survey_year":yr,"source_total":overall,"four_group_sum":sum(groups),
          "published_unknown":unk,"rounding_residual_from_official_total":remainder,
          "raw_source":s[yr]["raw_path"],"sha256":s[yr]["sha256"],"total_cell":f"C{line}","unknown_cell":source_original_unknown}
    if yr==2019: m19=meta
    else:m22=meta
with (META/"h02_k6_2019_2022_score_band_source_crosswalk_20261201.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(out[0]));writer.writeheader();writer.writerows(out)
audit={"schema":"h02_k6_public_score_categories_harmonization_gate_v1","recorded_at_jst":date,
 "source_years":[2019,2022],"source_cells":8,"2019_total_check":m19,"2022_total_check":m22,
 "same_age_population":True,"same_hospital_exclusion":True,
 "2019_disaggregated_scores_grouped_into_2022_bins":True,
 "no_rates":True,"no_interpolation":True,"no_statistical_comparison":True,"no_policy_effect_estimation":True,
 "formal_adoption":"SOURCE_GROUPS_AUDITED__DIFFERENT_SURVEY_YEAR_SAMPLING_AND_MISSINGNESS_REVIEW_PENDING"}
(META/"h02_k6_2019_2022_score_band_source_crosswalk_20261201.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines=["# H02 K6の公表点数階級：2019/2022原表の軸対応検査",
"",f"記録日時（日本時間）：{date}","",
"2019年公表『第24表』は0～24点各点の推計千人、2022年公表『第24表』は0–4・5–9・10–14・15点以上の原表。2019年25区分の公開セルを原数値のまま四階級へ合計するという**出典セルの変換監査**のみ実施。2022年は公表済みの四階級をそのまま記録。",
"",
f"- 2019年：原表総数 {m19['source_total']} 千人、公表四階級の和 {m19['four_group_sum']} 千人、不詳 {m19['published_unknown']} 千人、丸め由来の差 {m19['rounding_residual_from_official_total']} 千人。",
f"- 2022年：原表総数 {m22['source_total']} 千人、公表四階級の和 {m22['four_group_sum']} 千人、不詳 {m22['published_unknown']} 千人、原表差 {m22['rounding_residual_from_official_total']} 千人。",
"- 各出典セル座標・元URLをGitHubの2026-12-01原CSV監査台帳で追跡可能。**2019/2022年の値差・増減・割合を分析していない。**",
"- 入院者除外、12歳以上は両表の表題・注記で確認。調査設計と非回答の扱い、年次別母集団の相違、重み・比率の分母は別途監査まで未確定。",
"- 2019の元の0–24点を復元できる点別原本も保持。2022年の分類点の切断を2019原表に適用しただけで、不明値の配賦、再推計、疾病診断率への変換は行わない。",
"","一次資料：https://www.e-stat.go.jp/stat-search/files?stat_infid=000031964338 および https://www.e-stat.go.jp/stat-search/files?stat_infid=000040071796",
"成果：data/metadata/h02/h02_k6_2019_2022_score_band_source_crosswalk_20261201.csv",
"監査JSON：data/metadata/h02/h02_k6_2019_2022_score_band_source_crosswalk_20261201.json",
"行政照会なし、統計的分析なし、正式採用保留。"]
(DOC/"H02_K6_2019_2022_SCORE_BAND_DEFINITION_GATE_20261201.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(json.dumps({"recorded_at_jst":date,"rows":len(out),"2019":m19,"2022":m22},ensure_ascii=False))
