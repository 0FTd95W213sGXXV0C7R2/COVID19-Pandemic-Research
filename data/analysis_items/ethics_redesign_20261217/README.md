# 新最上位計画に基づく109変数・優先78組の再分類（第1段階）
記録日時（JST）：2026-12-17T12:03:12.208+09:00
新最上位計画の10仮説・2系統・5W1Hに照合。研究設計の分類、既存データの読み戻し及び構造的結合のみ。正式分析許可は変更なし。統計推定・仮説検定は行っていない。
## 109変数・78組
| 仮説 | 領域 | 主対応変数 | Type I | Type II |
|---|---|---:|---:|---:|
| H01 | 感染抑制・救命 | 16 | 21 | 1 |
| H02 | 医療提供・診療機会 | 13 | 2 | 7 |
| H03 | 身体的・精神的健康 | 14 | 0 | 11 |
| H04 | マクロ経済・企業活動 | 4 | 0 | 4 |
| H05 | 雇用・家計・生活困窮 | 7 | 0 | 11 |
| H06 | 経済支援・財政 | 2 | 3 | 0 |
| H07 | 教育・児童の発達 | 9 | 0 | 8 |
| H08 | 社会構造・同調圧力・差別 | 5 | 0 | 2 |
| H09 | 人権・自律・医療倫理 | 14 | 0 | 6 |
| H10 | 社会的不平等・代替可能性 | 25 | 0 | 2 |
| 合計 | | 109 | 26 | 52 |
主対応のみ集計（変数は副対応・共通調整可能）。H10の25変数には分析基盤9件等を含む。H03/04/05/07/08/09/10のType I既存組が0件、H08のType IIは#50 DV相談、#61差別の2件で、同調圧力・集団規範・相互扶助の直接検証がない。31等のH03の利用変化を必要なサービス喪失と同一視しない。
既存109=100研究対象+9基盤。全78組の9方法=702セルの過去判定・適用要件を維持して添付、最新の適用判定と混同しない。旧R8資料の JOIN_FILE_FOUND=38、DESCRIPTIVE_ONLY=6、他34（summary上44 foundという区分に記述6を含む）。収録・結合証拠は適合性/許可を意味しない。旧native key候補は5組。
## H08/H09の5W1H再読
[h08_5w1h.csv](h08_5w1h.csv)：B02-9、C06-1、H02-8、C07-9、C06-2、B02-11の実ファイルを読戻し、現に読める5W1Hと不明点を記録。B02-9は1002/5121=19.6%の同一調査複合回答の2表記；日次月次・地域別の差別率ではない。DV相談と児童虐待相談は全国8年度ずつ総数系列あり、真の被害発生件数ではない。孤独感・文化参加の統一CSVの日付欄は空白、元の調査年は残る。P02-13は指定統一CSVパスが404、台帳は論文モデル推定4件、独立実測系列未確認。日本特有性を断定しない。
## 新規候補の優先調査
[gap_screen.json](gap_screen.json)：追加組合せ17件+三変数経路1件の設計候補、追加・定義の不足11束。すべてG1目的適合を暫定通過、G2反証可能設計及びG3手法適合性は未確定/条件付き/阻害。既存850のID照合あり。追加の正式採用0件。R01–04は既存共通キーを実ファイルで再読（124週、36月、36月、36月; 同じファイルの別用途は独立標本でない）。R05–06とR18は以下の新規構造結合で共通キーを確認した。
## 経済系の新規結合
- [飲食店売上×完全失業率 72月](restaurant_unemployment_monthly_72.csv)：全国2017-01～2022-12、原測月72/72、重複なし、基準36月+主期間36月。
- [政策厳格度×飲食店売上×完全失業率 36月](policy_restaurant_unemployment_monthly_36.csv)：全国2020-01～2022-12、36/36、重複なし、失業率既存保存値36/36一致。売上は名目百万円、失業率は全国総数、政策厳格度は営業時間短縮そのものではない。季節性、物価、景気、先行感染等を検証する。全国系列につきM08/M09条件未達、M03–M07は追加確認。M06で同時点売上を自動的に交絡因子扱いしない。推定・因果・正式採用なし。
## 次工程
追加候補G05–09（直接的社会構造・差別尺度）とG01–04（経済・財政・教育支援）の原資料探索を優先し、既存原資料・台帳の中に対応する資料があるかを確認。R01–06・R18は共通キーだけではなく原典・分母・定義・時系列特性・標本数・9方法適合性と分析許可の個別確認。新規推測統計なし。
## 出典
- [docs/RESEARCH_MASTER_PLAN_20261217.md](../../../docs/RESEARCH_MASTER_PLAN_20261217.md) (blob 44eba4853e6e93ff3c647a239e55a867558f9b26)
- [data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv](../../../data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv) (blob 59bcab515f166e182ebb3296885d53f12c085df7)
- [management/V12_PRIORITY_78_METHOD_GAP_MATRIX_20261216.json](../../../management/V12_PRIORITY_78_METHOD_GAP_MATRIX_20261216.json) (blob 492861c2ee15173bbc53151c058d37eb4840b275)
- [management/V12_RESEARCH_PURPOSE_PRIORITY_PAIRS_20261216.json](../../../management/V12_RESEARCH_PURPOSE_PRIORITY_PAIRS_20261216.json) (blob 2d1c30dc658989255738881c78c71b84426d4ce9)
- [data/analysis_items/ANALYSIS_MASTER_MANIFEST_850_20261216.csv](../../../data/analysis_items/ANALYSIS_MASTER_MANIFEST_850_20261216.csv) (blob bec7b2acca2bcbcb9b0e8c90551ea7e6f7738a70)
- [management/V12_ETHICAL_VARIABLE_CLASSIFICATION_109_20261216.json](../../../management/V12_ETHICAL_VARIABLE_CLASSIFICATION_109_20261216.json) (blob e676ea63943905aa5f7ca1506b86885e64ee9f10)
- [management/V12_ETHICAL_ENDPOINT_SECONDARY_SELECTION_20261217.json](../../../management/V12_ETHICAL_ENDPOINT_SECONDARY_SELECTION_20261217.json) (blob 3fcea220fc0463a7c858f8f69936102945cfccfb)
- [management/V12_ETHICAL_ENDPOINT_NATIVE_SCREEN_20261217.json](../../../management/V12_ETHICAL_ENDPOINT_NATIVE_SCREEN_20261217.json) (blob 275a325b5ddcdbb3592a46b569ed3d85be55302f)
- [management/V12_RH10_PRIORITY78_NATIVE_COVERAGE_20261216.json](../../../management/V12_RH10_PRIORITY78_NATIVE_COVERAGE_20261216.json) (blob a7b0b9416a0e5377bb1f8d97859fbe51718b2181)
- [management/V12_PRIORITY78_CONFIRMED_JOIN_QUEUE_R8_20261216.json](../../../management/V12_PRIORITY78_CONFIRMED_JOIN_QUEUE_R8_20261216.json) (blob 931b273751b5a170dc0af437f38fdda44b69425a)
- [data/analysis_results/ethical_multivariable_screen_20261217/summary.json](../../../data/analysis_results/ethical_multivariable_screen_20261217/summary.json) (blob 27ef9263263ae4da67aa7e7c51719bb82095d5b6)
- [売上調整系列](../../../data/analysis_unified/rh10/revisions/C04-9_adjusted_v1.csv)（135d2f88dcb3e971ea827677e65364e60d3c071f）
- [失業率公式保存監査](../../../data/analysis_results/methodology_v12_labour_m01/official_baseline_audit_20261216.json)（903c91ccaba7321052d1124b41d2ff100c2bbdd7）
- [既存3変数結合](../../../data/analysis_results/ethical_multivariable_screen_20261217/README.md)
- [data/audits/DOT-AUD-20261217-260_JNA_B02_9_STRATA_DENOMINATOR_LIMITS.json](../../../data/audits/DOT-AUD-20261217-260_JNA_B02_9_STRATA_DENOMINATOR_LIMITS.json) (blob 3c75b60adf366810221ba6c2775307412dd44f38)
- [data/audits/DOT-AUD-20261217-258_ETHICAL_PATH04_05_MONTHLY_SOURCE_AND_SCOPE.json](../../../data/audits/DOT-AUD-20261217-258_ETHICAL_PATH04_05_MONTHLY_SOURCE_AND_SCOPE.json) (blob 2a8317f27069f3d67bd2d9e1cb87f846ad2e65b6)
- [data/audits/DOT-AUD-20261217-254_RH10_C02_2_UNEMPLOYMENT_FREQUENCY_ADJUSTMENT.json](../../../data/audits/DOT-AUD-20261217-254_RH10_C02_2_UNEMPLOYMENT_FREQUENCY_ADJUSTMENT.json) (blob 014abd107a79857a51ba5d3d9d66e0226d94ac5d)

## 既存独立監査の反映
B02-9は統一CSVに属性がない一方、Dotによる原典表127–128の38セル照合では職種・職位別集計を確認済み。全体5,121人と職位集計5,028人（退職者93を除く）、その他106の別区分を混同しない。個人単位の関連、地域・月別の被害発生率は判明していない。R02は2020年6・7月熊本の報告範囲注記と日本人死亡数・総人口の分母不一致により率分析保留。R03/R04の自殺は警察統計であり人口動態統計と区別し、月次失業率は原数値（季節調整なし）として扱う。R05/R18も原数値。いずれも既存監査記録の参照であり原典の独立再検査ではない。
