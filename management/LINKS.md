# 4. リポジトリ内リンク集

- [最上位研究計画](../README.md)
- [監査記録ディレクトリ](../data/audits/)
- [研究管理スクリプト](../scripts/research_management/)

## 5. 正本へのリンク

- [R192横断取得台帳（109項目）](../data/audits/CROSS_ACQUISITION_REGISTER_R192_20261208.json)
- [R192独立監査](../data/audits/R192_INDEPENDENT_REPORT.md)
- [R192残存作業](../data/audits/R192_REMAINING_SOURCE_QUEUE.json)
- [R199プロファイル](../data/audits/R199_ANALYSIS_PROFILE.json)
- [R199分析準備](../data/audits/R199_ANALYSIS_READINESS.json)

これらは初期参照。新しい正式台帳が作成されたら本ページの参照先と指標を同時更新する。既存台帳を複製しない。

## 管理ページ相互参照（2026-12-08T21:59:44.447+09:00）

- [総合入口](README.md)
- [研究運用規程](POLICY.md)
- [Dot問題・修正報告](PROBLEMS.md)
- [全体進捗](PROGRESS.md)
- [引き継ぎ日誌](HANDOFF.md)
- [その他・予備](MISC.md)
- [JPSREリポジトリ](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine)（問題台帳から参照）
- [JPSRE障害記録 Issue 23](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/23)

既存CSV台帳の正式パスは未特定。確認後にここへ登録する。

## 台帳・エージェント入口（2026-12-08T22:02:06.737+09:00）

- [既存109項目取得CSV](../data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv)
- [AGENTS.md](../AGENTS.md)

- [研究チャット共通引き継ぎ指示書](HANDOFF_TEMPLATE.md)（固定送信用文書）

- [Dot独立品質監査・逐次報告](DOT_AUDIT.md)

- [R210正規化統合マニフェスト（34,424セル/20ファイル）](../data/audits/R210_COMBINED_NORMALIZATION_MANIFEST.json)
- [R210主台帳取得不足整理・重点7項目](../data/audits/R210_ACQUISITION_QUEUE_RECONCILIATION.json)

- [R211 C03-6 2024年度原本取得証拠](../data/audits/R211_C03_6_2024_ACQUISITION.json)

- [R212 PDF照合証拠](../data/audits/R212_C03_6_PDF_RECONCILIATION.json)
- [R212 2024年度候補CSV](../data/provisional/C03_6_2024_PDF_TABLE3_R212.csv)

- [R213月次原本取得](../data/audits/R213_C03_6_MONTHLY_ORIGINALS.json)
- [R213訂正照合](../data/audits/R213_C03_6_2018_REVISION_CHECK.json)

- [R214補足マニフェスト](../data/audits/R214_SUPPLEMENT_MANIFEST.json)

- [R215統合マニフェスト](../data/audits/R215_COMBINED_CORPUS_MANIFEST.json)

- [R216年間倒産取得証拠](../data/audits/R216_TSR_ANNUAL_COMPLETION.json)

- [R217月次暫定データ](../data/provisional/R217_TSR_MONTHLY_201701.jsonl)


## R218–R219 — 2026-12-09T18:48:01.953+09:00
R218 年間36/40本文一致、4未確認、1月10値本文確認。証拠 data/audits/R218_TSR_ANNUAL_COMPARISON.json。R219開始HEAD e625069deb7766082287aaef945134b05bbd6259。2017年2–12月TSR公表本文11件取得、[取得応答](../data/audits/R219_TSR_2017_MONTHLY_RETRIEVAL.json)保存読戻し解析成功。新規109数値（[60](../data/provisional/R219_TSR_MONTHLY_2017.jsonl)＋[49](../data/provisional/R219_TSR_MONTHLY_2017_SUPPLEMENT.jsonl)）保存読戻し一致。10か月100値は月総数一致、11月9値は本文直接記載、サービス業他未確認・差引補完なし。R217の10値と合わせ2017年119/120暫定。統合34752、PASS15/HOLD94、採用0、分析0維持。原本バイト・SHA256・独立監査未完。次回2018以降一括取得、11月画像確認、原本保存。取得時刻18:47:41.135 JSTは一括取得終了時刻。


## R220 — 2026-12-09T18:49:22.916+09:00
開始HEAD 1d1dc46928e8f9a9d4218ed89a3dff468cdc2442。2018年12か月TSR本文取得、[取得応答](../data/audits/R220_TSR_2018_MONTHLY_RETRIEVAL.json)保存読戻し解析成功。新規[120数値](../data/provisional/R220_TSR_MONTHLY_2018.jsonl)保存読戻し一致、月総数12/12、年業種合計10/10一致。[照合](../data/audits/R220_TSR_2018_CHECKS.json)。月次暫定含む359/960、統合34752維持、PASS15/HOLD94、採用0、分析0。原本バイト・SHA256・独立監査未完。取得終了18:49:04.799 JST。次回2019以降並列取得と別項目。

## R221 — 2026-12-09T18:50:50.751+09:00
開始HEAD a479e514cc32d6d1a2608cfeabbe7471fd482a65。2019年TSR月次12本文取得、[取得応答](../data/audits/R221_TSR_2019_MONTHLY_RETRIEVAL.json)読戻し解析成功、[暫定数値](../data/provisional/R221_TSR_MONTHLY_2019.jsonl) 117件保存読戻しtrue、月総数一致9/12。2月金融保険0は発生なし明記、3月サービス、8月農林漁鉱・金融保険は未確認、4月製造本文76は前年2018年83と矛盾し月合計も不一致、原文保持し要照合。月次暫定含む476/960（疑義含む）、統合34752、PASS15/HOLD94、採用0、分析0維持。原本バイト・SHA256・独立監査未完。取得終了18:50:37.339 JST。

## R222 — 2026-12-09T18:53:47.178+09:00
開始HEAD 8f70c9ae3f8b2b6eeae004dd1cf88fe157ff3ceb。2021・2022暦年24月TSR公表本文取得、2022後半URL候補6件は別年資料のため除外し正しいURL再取得。新規[暫定数値](../data/provisional/R222_TSR_MONTHLY_2021_2022.jsonl) 232件、読戻しtrue、[月別検算](../data/audits/R222_TSR_MONTHLY_CHECKS.json) 20/24一致。月次暫定含む708/960、統合34752、PASS15/HOLD94、採用0、分析0維持。原本バイト・SHA256・独立監査未完。2021未記載は画像確認、逆算補完なし。取得応答 R222_TSR_2021_MONTHLY_RETRIEVAL.json、R222_TSR_2022_MONTHLY_RETRIEVAL.json、R222_TSR_2022_SECOND_HALF_RETRIEVAL.json。

## R223 — 2026-12-09T18:56:25.265+09:00
C04-4 2023/24月次24URL特定、Firecrawl 2023年12要求は利用枠不足で拒否（取得値0）、2024本文未取得。[取得待ち台帳](../data/audits/R223_TSR_COVERAGE_QUEUE.json)保存読戻し一致。DOT-AUD-38/39の4不足値・2019訂正版を参照する候補範囲712/960、残248（2021年8、2023/24年240）。正式統合34752、PASS15/HOLD94、採用0維持。T04/A01/A02既存課題として代替原典取得経路をDotに依頼、課金変更なし。960充足未達。

- R224（2026-12-09T19:00:47.963+09:00）：[JPSRE v20代替取得可否の実測](../data/audits/R224_JPSRE_V20_FALLBACK.json)／[枯渇時の代替優先規程](POLICY.md)。TSRは許可外ホスト、値は取得せず。


## R225 — 2026-12-09T19:03:43.371+09:00
JPSRE v20 人口動態統計0003411659 Hi16 2017–24年2ページ各540セル、[取得応答](../data/audits/R225_H02_11_VITAL_STATISTICS.json)保存読戻し一致。[暫定正規化](../data/provisional/R225_H02_11_VITAL_STATISTICS.jsonl)1080セル、数値1000、原典記号80、固有1080、メタデータ直積欠落24（不詳死亡率の構造的非掲載は別確認）、[検査](../data/audits/R225_H02_11_CHECKS.json)。既存系列との重複確認・職業別・独立監査未完。警察庁系列とは混同しない。統合34752、PASS15/HOLD94、採用0、C04-4候補712/960維持。API limit2000拒否後1000以下で取得成功。

## R226 — 2026-12-09T19:05:40.349+09:00
DOT-AUD-40の248追加を確認、R225の712/960記述を訂正。9入力から[月次960候補](../data/provisional/R226_TSR_MONTHLY_COMPLETE.jsonl)を別版統合、重複0・欠落0・不正値0、[座標検査](../data/audits/R226_TSR_COVERAGE.json)・[年業種照合](../data/audits/R226_TSR_ANNUAL_RECONCILIATION.json) 80/80一致。2019訂正版を使用、原文温存。2020既存120は重複加算しない。全体統合34752は未更新、PASS15/HOLD94、採用0。ユーザーがDotへJPSRE最優先改善を再指示、研究側は修正完了未確認。残件は独立監査・原本証拠の全範囲確認・統合台帳更新。

## R227 — 2026-12-09T19:07:51.507+09:00
JPSRE v20 0004012621 Se34 2020年度職業別死亡統計3区画各450、[取得証拠](../data/audits/R227_H02_11_OCCUPATION_2020.json)、[暫定正規化](../data/provisional/R227_H02_11_OCCUPATION_2020.jsonl)1350セル、数値1258、記号92、固有1350、[構造検査](../data/audits/R227_H02_11_CHECKS.json)。2015年度表は対象外、2020年度と暦年R225を混同しない。職業別の他年・非掲載定義・既存重複・独立監査未完。統合34752、PASS15/HOLD94、採用0、C04-4候補960維持。JPSRE修正完了未確認。

## R228 — 2026-12-09 19:20 JST
- [H02-11 2020年度地域別自殺死亡数暫定213行](../data/provisional/R228_H02_11_REGION_2020.jsonl)
- [H02-11 2020年度産業別死亡数・率暫定2340行](../data/provisional/R228_H02_11_INDUSTRY_2020.jsonl)
- [R228 公式API取得・構造検査・出典日時](../data/audits/R228_H02_11_ADDITIONAL_ACQUISITION.json)
