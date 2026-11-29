# 研究データ集約の最終監査

記録日時 2026-11-29T09:57:14+09:00。[PR #6](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/pull/6)

## 最終探索と訂正

既存のGit履歴・ブランチ・Driveの探索結果を再利用した。未展開だったActions成果物8件をAPIとCLIで試行し、ダウンロード先は全件 Forbidden。ZIPの内容は未確認。東洋経済Rtは既存実体を特定できず、探索終了・再取得へ移した。324・324・935・934行の4 CSVは教育の不登校統計。非COVID診療としての指定を撤回し、不足する診療指標を一次資料単位で登録した。追加復旧・移管は各0件。[探索記録](../../data/metadata/consolidation/artifact_closeout.csv) · [前回探索](RESEARCH_CONSOLIDATION_PR6_FINAL_REVIEW_20261129.md)

## 品質判定

- 週次入院調査は513パスのハッシュを照合し、171調査日について代表ファイルを1件ずつ確認した。
- G-MISの実ヘッダー3表記（1、1、41ファイル）は表記正規化後に12列の同じ構成となる。隣接42組すべてで掲載施設コード集合が変化した。各時点の非空コードは2,214～3,516、無コードは計50行。確保病床は2023年10月以降に対象が変化。即応病床と入院中患者の短縮表記は位置と掲載文脈が対応するが、全期間の運用定義の一致、コードの恒久性、未報告を含む母集団の同等性は未検証。固定パネルや同一定義の全施設推移としての利用は保留。[厚労省資料の既存監査](mhlw_weekly_and_gmis_comparability_audit_20261119.md)
- 支援政策は574件の数値・指標名・期間ラベルの原セル一致を再利用した。単位は既存原表で380行、図2-1-34の週次・累積の両軸で194行を確認した。図34の対象はCOVID-19特例の支給決定。受給企業や労働者の実数ではなく、地理範囲と詳細な集計対象の定義は未確認。全必要項目の検証済み0行、意味的検証未完了574行、暫定164行。旧ファイル名にかかわらず738行すべての正式分析採用を保留し、CIで行別判定を照合する。[白書 II-49](https://www.chusho.meti.go.jp/pamflet/hakusyo/2022/PDF/chusho/00Hakusyo_zentai.pdf) · [支援政策の行別判定](../../data/metadata/consolidation/support_closeout.csv)

## 終了判定

合理的な探索を終了し、未発見資料を取得台帳へ引き継ぐ。既存成果の整理工程は完了と判定する。正式分析は系列ごとの採用条件に従う。次工程は政策適用時系列と東洋経済Rtを先行し、通常医療、救急分母、重症医療を続ける。新規取得は今回の監査範囲外。[不足データ台帳](../../data/metadata/consolidation/acquisition_gaps.csv) · [例外管理](../../data/metadata/consolidation/exception_registry.csv) · [A～F判定](../../data/metadata/consolidation/readiness_followup.csv) · [検証結果](../../data/metadata/consolidation/closeout_quality.json)

## 実行結果

2026-11-29T09:57:26.507832+09:00～2026-11-29T09:57:38.138658+09:00（JST、11.63秒）。追跡ファイル814件のハッシュを取得し、CSV・XLSX 653件を読込、エラー0件。その他161件は形式別読込対象外。完全重複173組・余剰344件、同名別ハッシュ候補2組。台帳エラー0。復旧20件とDrive移管台帳2件のリポジトリ側ハッシュ、保護対象のGitHub疫学データ13件、週次代表171件、READMEのローカルリンクを確認した。Drive MASTER6点は前回の開始・終了SHA-256一致記録を参照し、今回の読み直しは行っていない。

ローカル自動テスト10件成功。監査実行時のコミット 7180b3a は最新mainから3コミット先行し、競合なし。コミット差分の代表的な認証情報パターンは一致0件。原資料由来のCRLFはハッシュ保全のため維持した。[該当コミットのActions](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46208873751)
