# 重症医療データ探索・採用判定
記録日時 2026/11/29 19:16:38 JST
工程3の探索結果。既存監査 docs/audits/RESEARCH_CONSOLIDATION_CLOSEOUT_20261129.md に週次171日とG-MIS43ファイルの記録あり。G-MIS隣接42組すべて施設集合変化、2023年10月確保病床範囲変更、未報告には過去値あり。固定パネル・同一母集団の推移として保留。
- 厚労省週次重症者・重症病床使用率：既存データ優先、定義変更区間別、今回抽出なし。https://covid19.mhlw.go.jp/extensions/public/index2.html
- G-MIS 確保/即応/入院は別指標、疑い例・臨時施設対象外。https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000121431_00327.html
- CRISIS https://www.ecmonet.jp/crisis 、https://crisis.ecmonet.jp/en-general/ 。参加施設集計、遡及修正あり。人工呼吸集計はECMO除外の系列あり、2023-03-31集計終了。全数でない。施設別非公開、新規研究受付停止との記載 https://www.ecmonet.jp/research 。公開日次機械可読数値の取得未達、グラフ推定禁止。
- 厚労省資料 https://www.mhlw.go.jp/content/10802000/000951151.pdf の本文明記4値を data/processed/critical_care/crisis_published_aggregates.csv に登録、814+466+7=1287。登録後一致 true。条件付き背景指標、時系列ではない。再配布は公表集計数値のみ。
- 研究 https://pmc.ncbi.nlm.nih.gov/articles/PMC10826037/ の2020-02-01〜2023-03-31集計 IMV 12203、ECMO 1426、別集計として参照のみ。県別表未抽出。
探索と出典特定は完了。ICU実稼働・ECMO/IMV日次の取得は未完了、公開機械可読系列未確認。週次既存抽出も未実施。重症病床をICUの直接代替としない。CRITICAL-CARE gap維持。次工程並行可能。
