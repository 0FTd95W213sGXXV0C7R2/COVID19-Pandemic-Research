# 研究実行計画・引継ぎ

更新日時 JST：2026-12-17T18:08:26.518+09:00

## 目的・優先順位
日本のCOVID-19対応の有効性と悪影響の5W1Hを実証的に検討し、倫理的課題と将来の政策改善につなげる。最上位計画を変更しない。Type Iは有効性、Type IIは悪影響・実態。結果を先取りしない。H01感染抑制、H02医療提供、H03健康、H04経済、H05雇用家計、H06支援、H07教育、H08社会構造、H09人権医療倫理、H10格差・代替（横断評価）。3変数以上も最終倫理アウトカムを明示する。

## 再開時に読む正本
- [最上位計画](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/RESEARCH_MASTER_PLAN_20261217.md)
- [方法論v1.2](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/METHODOLOGY_V1_2_FINAL_20261215.md)
- [測定・証拠・125候補](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_MEASUREMENT_EVIDENCE_20261217.json)
- [統一CSV台帳](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/MASTER_DATA_CATALOG.csv)
- [進捗チェックポイント](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_PROGRESS_CHECKPOINT_20261217.json)
- [概念ネットワーク](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_CONCEPT_NETWORKS_20261217.json)
- [経路設計](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/management/ETHICS_HYPOTHESIS_NETWORK_PATHS_20261217.json)

## 現在地
125候補＝主要103＋追加8＋同時モデル9＋横断5。補助32は別保持。74概念、100関係の予備評価、正式109項目中93対応。48候補に測定指標あり（43台帳＋5補足）、77不足。これは結合可能性や科学的立証ではない。H10は再利用。分析許可0。
H01の陽性・重症・死亡報告増分の全国日次結合は1095行、完全数値1094、2020-05-09～2023-05-08、保存・全文照合済み。[結合CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/research/acquisition-qa-r142/data/analysis_ready/H01_EPI_DAILY_STRUCTURAL_JOIN_20261217.csv)。E00-13は694行の2024年時点集計で対象期と重ならない。報告制度変更前870日、移行3日、後222日という区分は作業上の区分で、原典定義の再確認が必要。重症者ストックと新規重症化を区別。

## 実行順序と完了条件
1. H01の2021～2023年接種時系列を既存原本から探索し、不足時のみ公式資料を追加取得。接種回数別・年齢別・分母・日/週粒度を確認。政策厳格度、病床逼迫、変異株等も実測共通キーで結合。既存結合を再利用する。
2. 48候補を順次実数値結合。H02～H09も並行可能。各候補の具体的な系列、単位、母集団、期間、地域、属性、定義版を選択し、重複・欠測・共通キー・有効行数を確認。2変数だけでなく3変数以上を実際に結合。同じファイルを再利用できる場合は参照のみ。結合不能なら理由と不足を記録し他候補へ進む。
3. 77不足候補を解消。優先は社会的孤立16候補、感染不安9、予防行動8、社会規範8、医療中断・資金繰り・支援アクセス・学習機会・申告忌避各6（重複あり）。既存資料→JPSRE v20等の公的統計→必要時Consensus/Undermind等の原著。代理指標を直接測定とみなさない。追加取得は検証に必要なものに限定し、原典URL・取得日時JST・定義・原本・抽出・照合・許可を既存台帳へ反映。
4. 全125候補の測定指標・結合・不足・科学的根拠・時間順序・交絡・比較条件を確定。個別アウトカムに分解し、重複検定IDを付す。方法論v1.2のM01記述、M02基準比較、M03 Pearson、M04 Spearman、M05時間差相関、M06偏相関、M07重回帰、M08 DID、M09固定効果パネルの適用可否を全候補で判定。適用不能な手法を強制しない。全候補の結合完成または根拠ある検証不能判定を報告し、未解決はユーザー判断を求める。
5. 全組み合わせの準備完了後、ユーザーの明示許可と正式データ分析許可を得て初めて本分析。95%CI、BH-FDR、必要なHAC/クラスタ標準誤差等は方法論に従う。結果は支持・反証・不明を区別し、因果を過大主張しない。
6. 結果から倫理的評価と政策提言を構成。便益と損失を対にし、必要性・比例性・公平性・代替可能性等を評価。総合点の恣意的作成なし。論文本文はユーザーの指示に従う。

## 固定運用ルール
- GitHubが正本。main最上位計画、作業ブランチ research/acquisition-qa-r142。Notionは本ページを継続更新し、新しい引継ぎページを乱立させない。
- 毎ターン最新の該当台帳・成果物を読み、既に終わった監査や設計を繰り返さず、実取得・実結合を優先。Codex不使用。
- 統一27列CSVを使用。欠測をゼロ化・年次を月次補間・全国値を地域差として複製しない。政策非指定ゼロは確認済みの場合のみ。異なる母集団の相関を連結して因果を主張しない。
- 取得・品質・採用・分析許可を分離。原典と保存物を照合し、JST実記録日時、URL、コミット、行数、欠測、残課題を残す。12月15日は管理上の取得基準日で実取得日時とは別。
- 本ページの進捗欄と既存台帳を更新し、同じ目的の新規管理表を増やさない。新チャットは本ページと正本を読み、次の未完了作業から開始。方針変更はユーザー承認を要する。

## 次のチャットへの指示
「研究実行計画・引継ぎページとリンク先の最新版を読み、未完了の最優先作業を実行してください。計画の再作成ではなく実データ取得・結合・保存を進め、完了した内容と残課題を同じページに記録してください。本分析は明示許可まで開始しないでください。」
