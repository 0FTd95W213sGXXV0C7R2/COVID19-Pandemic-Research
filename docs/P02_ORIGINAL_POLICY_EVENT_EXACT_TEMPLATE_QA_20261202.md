# P02：原Excel政策10列と原著・政府イベントのセル一致検証

**実行・記録時刻（日本時間）：2026-12-02T15:52:00+09:00**

## 目的と非実施事項

- GitHub保管原ExcelはFigshare公式v2と全バイト一致（原論文のData Availabilityで明記された版はv1）。[両版の全セル照合](../docs/P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md)で同名17列の差異0、改名3列も別途検証。v2のSHA-256を照合し、全47県×175日×政策10列を読み取り専用で走査。
- 政府の[2020年発出原文](https://www.caicm.go.jp/citizen/corona/emergency.html)と[Watanabe・Yabu (2021)原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)の記述から独立して構成した**暦上の0/1テンプレート**と、原Excelセルとの完全一致だけを検査。
- 政策の介入効果・情報効果・個人の政策遵守・行政施行の厳密な開始時刻を因果推定したものではない。
- 10列の意味が原著のプログラムによって確定したとみなさない。複数テンプレート一致は曖昧とする。
- 元Excel・P01原表を変更せず、統計解析・P01/P02結合・欠測補間・因果推定を実施していない。

## テンプレート一致の監査結果

| 原Excel列 | 値の種類 | 8,225セル完全一致テンプレート | 判定 |
|---|---|---|---|
| emerg_start | 0:4731, 1:3494 | emergency_prefecture_first_start_cumulative_next_day | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |
| emerg_end | 0:6179, 1:2046 | なし | HOLD_NO_EXACT_TEMPLATE_MATCH_OR_NOT_BINARY |
| close_start | 0:2628, 1:5597 | school_prefecture_start_hokkaido_feb27_other_mar2 | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |
| close_starta | 0:2490, 1:5735 | school_announcement_hokkaido_feb27_other_feb28 | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |
| close_end | 0:6540, 1:1685 | なし | HOLD_NO_EXACT_TEMPLATE_MATCH_OR_NOT_BINARY |
| emerg_start1 | 0:4371, 1:3854 | emergency_announcement_start_2020_04_07_next_day | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |
| emerg_start2 | 0:4794, 1:3431 | emergency_announcement_start_2020_04_16_next_day | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |
| emerg_end1 | 0:6110, 1:2115 | emergency_announcement_end_2020_05_14_next_day | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |
| emerg_end2 | 0:6439, 1:1786 | emergency_announcement_end_2020_05_21_next_day | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |
| emerg_end3 | 0:6627, 1:1598 | emergency_announcement_end_2020_05_25_next_day | EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF |

**暦上のテンプレートに完全一致する列（1つ以上）：8/10。完全一致のない列：2/10。**

**注意：完全一致は必要なセル一致確認の一段階であり、著者がその列に与えた定義の直接証明にはならない。**

検査結果と日別1セル数の変化日は[機械可読JSON](../data/metadata/p02/p02_original_policy_event_exact_template_audit_20261202.json)に記録。

## 原公示・原著の県別割当てと、原表で異なる行

単なる全国共通ステップだけでなく、県別緊急事態適用開始、解除、および北海道が先行する学校休校の2種類の県別テンプレートを追加した。原著の定義：[PLOS ONE §4.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)、北海道の学校休業：[北海道庁2020年2月26日知事会見](https://www.pref.hokkaido.lg.jp/ss/tkk/hodo/pressconference/r1/r20226gpc.html)、全国休業要請：[首相官邸2020年2月27日](https://japan.kantei.go.jp/98_abe/actions/202002/_00042.html)。

| 原列 | 原著・政府の対象県/日付との不一致セル | 不一致がある都道府県 |
|---|---:|---|
| emerg_start | 0 | なし |
| emerg_end | 7 | 京都府 |
| close_start | 0 | なし |
| close_starta | 0 | なし |

**一致が確認されても意味の原典が確定したと認定しない。** 特に原著では政策施行と発表による情報効果の基準日が異なり、県別の発出翌日という操作的定義と公示当日の法的効力を同一視しない。

## 次工程の停止条件

著者コード／明示的コードブックが出ない限り、列名だけから独自にラベルを確定せず、手元で再構築した政策イベント系列を元Excelと取り違えない。政府宣言の公表日と法的適用、県独自の要請、学校休校の実施期間は区別する。2021年以降の宣言は本検証範囲外。

調査対象原著：[PLOS ONE](https://doi.org/10.1371/journal.pone.0252468)／論文が明記する公開元データ：[Figshare v1](https://doi.org/10.6084/m9.figshare.14658618.v1)／**本検証に用いたGitHub原Excelとバイト一致する公開版**：[Figshare v2](https://doi.org/10.6084/m9.figshare.14658618.v2)。詳細は[版管理差分監査](P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md)を参照。
