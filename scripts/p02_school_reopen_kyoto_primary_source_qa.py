#!/usr/bin/env python3
"""Read-only P02 source audit: 47 prefecture original close_end transitions, Kyoto."""
import json
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from p02_original_policy_event_exact_template_audit import verify_and_load

OUT = Path("data/metadata/p02/p02_close_end_47prefecture_kyoto_20261202.json")
DOC = Path("docs/P02_CLOSE_END_47_PREFECTURE_KYOTO_SOURCE_AUDIT_20261202.md")
PAPER = "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0252468"
FIGURE = "https://doi.org/10.1371/journal.pone.0252468.g005"
PREPRINT = "https://cigs.canon/en/uploads/2020/09/202009_watanabe_wp.pdf"
GOV = "https://www.caicm.go.jp/citizen/corona/emergency.html"
KYOTO = "https://www.pref.kyoto.jp/koho/kaiken/200521.html"
KYOTO_POLICY = "https://www.pref.kyoto.jp/kikikanri/news/coronavirus-sengenkaijogohoushin.html"
MEXT = "https://www.mext.go.jp/a_menu/coronavirus/mext_00007.html"

def prefecture_series(records, field, prefecture):
    seq = sorted((dt, values[field]) for dt, _english, jp, values in records if jp == prefecture)
    if len(seq) != 175 or seq[0][0] != date(2020, 1, 6) or seq[-1][0] != date(2020, 6, 28):
        raise ValueError("Unexpected prefecture source coverage: " + prefecture)
    if any((dt - seq[i-1][0]).days != 1 for i, (dt, _) in enumerate(seq) if i):
        raise ValueError("Non-continuous source rows: " + prefecture)
    if any(type(v) is not int or v not in (0,1) for _,v in seq):
        raise ValueError("Nonbinary original value: " + prefecture)
    return seq

def main():
    now = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
    records, original_sha = verify_and_load()
    prefectures = list(dict.fromkeys(jp for _dt, _en, jp, _values in records))
    if len(prefectures) != 47:
        raise ValueError("Source prefecture count drift")
    rows = []
    day_distribution = Counter()
    for pref in prefectures:
        seq = prefecture_series(records, "close_end", pref)
        transitions = [{"source_date": dt.isoformat(), "old":seq[i-1][1], "new":v}
                       for i,(dt,v) in enumerate(seq) if i>0 and seq[i-1][1]!=v]
        first = next((dt for dt,v in seq if v==1), None)
        if first is None:
            raise ValueError("No close_end 1: " + pref)
        day_distribution[first.isoformat()] += 1
        rows.append({
            "prefecture_jp":pref,
            "source_first_close_end_1":first.isoformat(),
            "source_last_close_end_0":(first-timedelta(days=1)).isoformat(),
            "first_original_value":seq[0][1],
            "last_original_value":seq[-1][1],
            "transitions":transitions,
            "source_1_cells":sum(v for _dt,v in seq),
            "published_fig5_individual_date_verified":False,
            "mext_prefecture_single_reopen_date_verified":False,
            "author_exact_codebook_verified":False
        })
    if sum(day_distribution.values())!=47 or sum(r["source_1_cells"] for r in rows)!=1685:
        raise ValueError("Original close_end prior QA count mismatch")
    if any(len(r["transitions"])!=1 or r["transitions"][0]["old"]!=0
           or r["transitions"][0]["new"]!=1 for r in rows):
        raise ValueError("Original close_end not a single 0->1 step for every prefecture")
    if min(day_distribution)!="2020-04-06" or max(day_distribution)!="2020-06-01":
        raise ValueError("Source dates outside the peer-reviewed article's stated reopening range")
    compare = {}
    for pref in ["京都府","大阪府","兵庫県","東京都"]:
        seq = prefecture_series(records, "emerg_end", pref)
        compare[pref]=next(dt.isoformat() for dt,v in seq if v==1)
    expected = {"京都府":"2020-05-15","大阪府":"2020-05-22",
                "兵庫県":"2020-05-22","東京都":"2020-05-26"}
    if compare!=expected:
        raise ValueError("Emergency ending column differs from prior audit: "+str(compare))
    kyoto_vals = dict(prefecture_series(records,"emerg_end","京都府"))
    conflicts = [d.isoformat() for d in sorted(kyoto_vals)
                 if date(2020,5,15)<=d<date(2020,5,22) and kyoto_vals[d]==1]
    if len(conflicts)!=7:
        raise ValueError("Kyoto seven-source-row discrepancy changed")
    source = {
        "schema":"p02_47prefecture_close_end_and_kyoto_original_first_1_source_qa_v1",
        "recorded_at_jst":now,
        "original_source_sha256":original_sha,
        "original_xlsx_path":"data/behavior/raw/covid19_japan.xlsx",
        "original_rows":8225,
        "original_prefectures":47,
        "original_days":175,
        "close_end":{
            "raw_first_one_and_transition_by_prefecture":rows,
            "raw_first_one_date_prefecture_counts":dict(sorted(day_distribution.items())),
            "raw_first_one_unique_dates":len(day_distribution),
            "all_47_have_one_monotonic_zero_to_one_transition":True,
            "raw_one_cell_total":1685,
            "earliest_source_first_1":"2020-04-06",
            "latest_source_first_1":"2020-06-01",
            "published_original_fig5_reported_same_date_range":True,
            "each_of_47_fig5_source_dates_verified":False,
            "author_preprint_short_reclosure_not_counted_as_reopening":True,
            "school_level_MEXT_surveys_not_equivalent_to_one_prefecture_date":True,
            "school_reopening_official_date_equality":"HOLD",
            "author_original_column_semantics":"HOLD"
        },
        "emerg_end":{
            "original_first_1_comparator_prefectures":compare,
            "kyoto_official_release_announcement":"2020-05-21",
            "kyoto_official_announcement_next_day":"2020-05-22",
            "kyoto_source_first_1":"2020-05-15",
            "kyoto_7_conflicting_dates":conflicts,
            "kyoto_conflicting_cells":7,
            "primary_source_paper_and_kyoto_government_reconcile":"PUBLISHED_PAPER_AND_KYOTO_PRIMARY_SOURCE_CONCUR_ON_MAY_21",
            "discrepancy_classification":"AUTHOR_ORIGINAL_EXCEL_VS_PUBLISHED_AUTHOR_PAPER_AND_PREFECTURAL_PRIMARY_SOURCE",
            "author_replication_code_unknown":True,
            "typo_or_alternative_operational_definition":"UNKNOWN_NO_SILENT_CORRECTION"
        },
        "QA":{
            "original_sha256_verified":True,
            "47_prefectures_x_175_dates_verified":True,
            "existing_original_one_cell_count_rechecked":True,
            "source_original_modified":False,
            "official_school_reopen_47_prefectures_independently_verified":False,
            "existing_17_semantic_holds_maintained":True,
            "cross_domain_merge_performed":False,
            "statistical_analysis_performed":False,
            "causal_effect_estimation_performed":False
        },
        "sources":{
            "peer_reviewed_paper":PAPER,
            "original_paper_fig5":FIGURE,
            "author_working_paper":PREPRINT,
            "paper_cited_figshare_v1":"https://doi.org/10.6084/m9.figshare.14658618.v1",
            "repo_original_excel_exact_figshare_v2":"https://doi.org/10.6084/m9.figshare.14658618.v2",
            "official_cross_version_audit":"data/metadata/p02/p02_figshare_version1_vs_version2_cell_provenance_20261202.json",
            "government_emergency_notices":GOV,
            "kyoto_official_2020_governor":KYOTO,
            "kyoto_2020_prefecture_post_release_policy":KYOTO_POLICY,
            "mext_school_survey_source_index":MEXT,
            "mext_2020_05_11_school_closure":"https://www.mext.go.jp/content/20200513-mxt_kouhou02-000006590_2.pdf",
            "mext_2020_06_01_reopening":"https://www.mext.go.jp/content/20200603-mxt_kouhou01-000004520_4.pdf"
        }
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(source,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines=[
        "# P02：原Excel47都道府県・学校終了原列と京都府7セルの一次資料監査",
        "",
        "**記録日時（日本時間）："+now+"**",
        "",
        "## 方法・停止条件",
        "",
        "SHA-256検証済の[Figshare公式v2（GitHub保管原Excelとバイト一致）](https://doi.org/10.6084/m9.figshare.14658618.v2) 8,225行から47都道府県・175日を直接再読み込み。原著Data Availabilityが指定する版は[v1](https://doi.org/10.6084/m9.figshare.14658618.v1)であり、[公式両版の差分QA](P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md)で10列の値一致を別途確認。原表close_endの初めて1になる日と全0→1転換を監査。原本セル変更0、統計解析0、政策効果推定0。",
        "",
        "close_endの1への転換は元データの原値であり、設置者ごとの実際の再開日や全学校が再開した日を意味すると断言しない。",
        "",
        "## 観測原値と原著の対照",
        "",
        "- 47/47都道府県でclose_endは0→1に一度だけ切り替わり、原表の1は計1,685セル。9種類の切替日。",
        "- 最初の転換日は2020年4月6日、最後は6月1日。[原著本文§4.3.1]("+PAPER+")／[原著Fig.5]("+FIGURE+")に記載された最初と最後の日付と一致。ただし各県47件のFig.5数値を1件ずつ図像転記して照合したわけではない。",
        "- [著者ワーキングペーパー§4.3]("+PREPRINT+")では短期間の再休校を挟む一時再開は再開扱いにしない。MEXTの[2020年臨時休業・再開状況調査一覧]("+MEXT+")は学校の設置者等の統計であり、元Excelの県一括の再開日と同一の定義とは認定できない。",
        "",
        "### 全47都道府県のclose_end初回1転換日（原データの値、学校再開日とは未認定）",
        "",
        "| 都道府県 | 最初の1の日 | 直前の0の日 | 切替数 |",
        "|---|---|---|---:|"
    ]
    for r in rows:
        lines.append("| "+r["prefecture_jp"]+" | "+r["source_first_close_end_1"]+
                     " | "+r["source_last_close_end_0"]+" | "+str(len(r["transitions"]))+" |")
    lines+=["","### 原値転換日の分布（原表構造QAのみ）","","| 原表転換日 | 都道府県数 |","|---|---:|"]
    for dt,n in sorted(day_distribution.items()):
        lines.append("| "+dt+" | "+str(n)+" |")
    lines+=["","## 京都府の原著本文・公式一次資料に対する不一致","",
        "- 原表emerg_endは京都府2020-05-15に1へ転換。5/15～5/21の7セルは政府発表翌日基準の解除ダミーと一致しない。",
        "- [京都府2020年5月21日の知事会見]("+KYOTO+")で政府による京都府の宣言解除が同日決定と明記。[京都府対策本部2020年5月21日発表]("+KYOTO_POLICY+")でも宣言解除後の対応が示されている。",
        "- [原著Watanabe・Yabu（2021）§4.3.2]("+PAPER+")も、最初39県5月14日、3府県5月21日、残り5都道県5月25日の解除と記載。原Excelの京都府について公的原文と原著本文との両方で不整合があることを確認。",
        "- 比較：原Excel初回1は大阪府"+compare["大阪府"]+"、兵庫県"+compare["兵庫県"]+"、東京都"+compare["東京都"]+"で公示翌日と整合。京都だけ原本改変しない。",
        "- 作者変数生成コードを見つけておらず、誤記か作者独自の操作的定義かは不明。確定までHOLD。",
        "",
        "## 残る品質ゲート","",
        "- 著者Fig.5の47県分転換日の独立画像照合、県別学校再開の一次資料同定、短期再休校の取扱い、作者コードブックの確認が未了。",
        "- 既存17列の意味論保留、P01/P02結合禁止、政策効果の統計解析未許可、原本修正禁止は継続。",
        "",
        "- [機械可読詳細JSON](../"+OUT.as_posix()+")",
        ""]
    DOC.parent.mkdir(parents=True,exist_ok=True)
    DOC.write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps({"recorded_at_jst":now,"47_prefectures":len(rows),
                      "school_first_one_unique_days":len(day_distribution),
                      "school_day_distribution":dict(sorted(day_distribution.items())),
                      "kyoto_discrepant_rows":len(conflicts),
                      "original_modified":False,"analysis":False},ensure_ascii=False))

if __name__=="__main__":
    main()
