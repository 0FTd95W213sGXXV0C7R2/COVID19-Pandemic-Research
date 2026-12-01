# P01 政策強度データの既存資料棚卸し・次工程

記録日時（日本時間）：2026-12-01T12:09:07+09:00

## 根拠：研究最上位計画
最上位計画 `docs/RESEARCH_DATA_ACQUISITION_EXPANDED_PLAN_20261129.md` がP01に求める項目：OxCGRTの4政策指数、個別政策、対象・期間・法的拘束力・例外・罰則・自治体差。取得できていない内容だけを補足し、原資料にない要素を捏造しない。統計分析はユーザー指示まで停止。

## 既存GitHub原系列・監査記録の所在
| ファイル | 確認した内容 | 使用条件 |
|---|---|---|
| `data/policy/verified/oxcgrt_jpn_daily_indices_v1.csv` | 国内NAT_TOTALの4指数、2020-01-01～2023-02-28、1155日、うち59日欠測・1096観測 | 指数は0–100。欠測補間禁止。全国スコアを都道府県別実施・遵守と同一視しない |
| `data/policy/verified/oxcgrt_jpn_compact_national_v1.csv` | 2020-01-01～2022-12-31、1096日、56項目 | 項目コードとflagの意味は公式コードブックで確認。政策強度と政策実施を区別 |
| `data/policy/verified/oxcgrt_adoption_registry.csv` | 個別項目の暫定採否判断 | V系は欠損/意味に追加制限、財政E3/E4/H4等は除外条件を保持 |
| `data/policy/verified/oxcgrt_adoption_decision.md` | 16項目C/E/Hの序数値の有効範囲確認、V系条件付き | 過去の「Python実行待ち」は後続再現試験で解消済み |
| `data/policy/verified/p01_python_reproduction_20261129.md` | 2026-11-29のPython再現結果をGitHub Actionsから確認 | 結合/集計の再現性のみ。因果評価の根拠ではない |
| `data/policy/verified/oxcgrt_domestic_comparison_20261129.json` | OxCGRTと国内政策パネルの1096日結合、カバレッジ欠落0 | 2つの政策強度概念を同一視せず、都道府県指定期間との比較は記述的 |
| `data/policy/verified/policy_daily_2020_2024.csv` | 国内政策パネル85869行 | 発出/解除境界時刻94箇所未確定（47+47）。上位計画の現場実施証拠に自動変換しない |
| `data/policy/verified/quality.json` | 国内政策パネルのデータ品質監査 | 実施・遵守の有無の証拠としない |

## 一次資料
- OxCGRT政策データ正本：https://github.com/OxCGRT/covid-policy-dataset
- 公式変数コードブック：https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md
- 日本全国の原CSV：https://github.com/OxCGRT/covid-policy-dataset/blob/main/data/OxCGRT_compact_national_v1.csv
- 引用と利用条件：OxCGRT、CC BY 4.0、https://creativecommons.org/licenses/by/4.0/ （出典は個別メタデータにも保存済み）
- オックスフォードの政策指標について https://doi.org/10.1038/s41562-021-01079-8

## 既存記録から確認した既知の制約
- 2023年のOxCGRT主要指数には59日欠測。ゼロと扱わず補間しない。
- 2020～2022年の全国政策指標は都道府県政策・適用範囲・実施遵守の直接測定値ではない。
- Vのワクチン関連はカテゴリ/年齢帯/欠損を正しい意味で保持し、数値の政策強度と混同しない。
- 日本国内パネルの発出・解除境界47+47件は厳密な時間として未確定。時刻を捏造しない。
- 広義の法的拘束力、適用の例外、罰則、政策の実施率・遵守率は本ファイル群だけでは確定できず一次資料の補足が必要。

## 優先する次の非分析作業
1. 既存のOxCGRT 4指数とcompact rawの識別子・日付・観測数・sha・CC BY 4.0出典をPythonでGitHub Actions再照合する。現在の正本で再検証するが、原ファイルを再ダウンロードしない。
2. 16序数項目、10ワクチンV項目、旗・欠測・4指数の時期境界を公式コードブックと比較し、条件付き採否表へ反映する。
3. 国内政策パネルについて自治体ごとの公示・法的根拠・例外・罰則の根拠資料を絞り、強度指数と実施実績の区別を保持する。
4. 次にP02人流、P03政策効果の一次研究、C02/C04/C05、H01/H02/C01/H03と並列の取得工程へ進む。倫理的問題の抽出という研究目的に沿って原資料をリンクする。

**A01への追加照会は行わない**。行政機関への直接照会も作業キューに組み込まない。**分析停止、元データの改変禁止。**
