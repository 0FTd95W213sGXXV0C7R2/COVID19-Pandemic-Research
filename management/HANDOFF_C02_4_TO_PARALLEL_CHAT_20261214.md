# C02-4（休業者数）別チャット担当への引継ぎ

**記録日時（日本時間）:** 2026-12-14T21:32:00+09:00
**対象:** COVID-19研究 C02-4、以後の担当は別チャット。このチャットはC02-4に対する新規取得・QA認定・開発変更を停止する。
**研究リポジトリ／枝:** `0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research` / `research/acquisition-qa-r142`
**主な正式台帳:** `data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json`
**エンジン:** JPSRE v20 / `0FTd95W213sGXXV0C7R2/japan-public-statistics-engine`

## 到達状況と検証済み証拠

1. **理由別・全国四半期（既存R444～R447）**: e-Stat `0003024374` の2017～2024年32四半期×男女計／男／女×理由9、期待864座標中861座標を取得。未収録3座標：2017年Q4男性「出産・育児」（2017001012, sex1, reason006）、2018年Q2同（2018000406, 1, 006）、2023年Q4女性「景気が悪かった」（2023001012, 2, 003）。JPSRE個別照会3/3が `STATUS=1, TOTAL_NUMBER=0`、対照3件正常。**未収録≠数値ゼロ。**
2. **未収録を別集計で独立確認**: e-Stat `0003024373` の対応3座標も未収録。年齢別4試験も未収録。ただし同一調査による別クロス表であって別の独立調査ではない。[監査](../data/audits/CHATGPT_C02_4_CROSS_TABLE_MISSINGNESS_20261214_2122.json)。
3. **未収録記号の意味**: 総務省の注記では「0」「－」「…」は異なり、e-Stat表表示の「***」もそのまま実数ゼロにできない。3座標それぞれの**原表セル表示記号・欠落理由は未判定**。親分類／隣接四半期の6座標は全件有数値。[独立個別再照会](../data/audits/CHATGPT_C02_4_THREE_ABSENT_COORDINATES_DIRECT_ESTAT_20261214_2120.json)／[親分類6件](../data/audits/CHATGPT_C02_4_MISSING_MARKER_PARENT_ADJACENT_20261214_2122.json)。
4. **産業別・全国月次**: e-Stat公式表 `0003022755`（労働力調査基本集計、全国・男女計・15歳以上・就業者総数・月末1週間の就業時間「休業者」）の全産業、製造業、宿泊業・飲食サービス業、医療・福祉について2017年1月～2024年12月、各96件、**384/384件**取得。期間キー欠落・重複・非数値0。[全384行とAPI応答SHAとJST](../data/audits/CHATGPT_C02_4_INDUSTRY_MONTHLY_2017_2024_FOUR_SECTORS_JPSRE_20261214.json)。公式表：https://www.e-stat.go.jp/dbview?sid=0003022755
5. **原PDFとの値比較**: 総務省2022年3月29日「労働力調査 追加参考表」表3 `https://www.stat.go.jp/data/roudou/sokuhou/tsuki/pdf/202202sankou.pdf#page=3` の2020年2月～2022年2月、25か月×上記4系列＝**100/100表示値が保存済みAPI値と一致**。36件初回照合＋追加64件で、計100件（36+100と二重加算しない）。[固定100セル比較証拠](../data/audits/CHATGPT_C02_4_OFFICIAL_PDF_2020_2022_FULL_TABLE_100_CELL_CROSSCHECK_20261214.json)。残る384-100=284座標はこの原PDFでの照合範囲外。
6. **数値・母集団と版の注意**: 2020年4月「全産業休業者」は当時公表597万人に対し、後年の遡及補正版599万人。2022年3月PDFには2020～2021年数値を2020年国勢調査基準人口で遡及・補正した旨の注記。産業別の休業者分類はCOVID-19原因の休業や休業理由別表 `0003024374` と同一ではない。雇用者のみの四半期別表 `0003212220` とも母集団・周期が違う。全国以外の産業×県の取得範囲は未認定。
7. **PDF原本保存の障害**: JPSRE v20 `download_official_url` へ上記フルPDF URLを入力したが、診断の `sourceUrl/finalUrl` が `https://www.stat.go.jp`、HTTP 404、`originalSaved=false`（2026年12月14日21:29:46.646 JST）。公開PDFを別経路で閲覧可能なので発行元で当該PDFが404とは断定できない。**JPSRE原本PDFのオリジナルSHA-256・所有者保存・認証読戻しは未検証**。エンジン開発Issue [#55](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/55)に詳細と修正受入条件を登録。#51ホスト未許可とは別。
8. **QA状態**: C02-4 **S=HOLD、C=PARTIAL_ACQUISITION、I=NOT_ASSESSED、A=NOT_AUTHORIZED**、旧七条件HOLD、正式研究採用なし。API原値とPDF表示値の100件一致のみで全C02-4 PASSにしない。最後に確認した研究全体の四段階S集計は**PASS32/HOLD77**（H05-6別担当による限定PASSが反映）、従来七条件PASS20/HOLD89。必ず着手前に最新正式台帳を再読して更新を確認する。

## 次担当の優先工程（このチャットとの重複を回避）

1. Issue #55のセキュリティ制約を保持したPDF URLパス処理の修正・受入を追跡。修復まで無益な同一URL再試行を避け、**既存の原本保管索引は `nextOffset` がある間は未検索範囲を不存在と判定しない**。
2. 公表原PDFの生バイトSHA-256、所有者保存の来歴と認証読戻しを確認し、100セル表示比較の原本品質を必要範囲でS再審査する。修正の試験は開発リポジトリ、研究原値の証拠は研究リポジトリに分離。
3. 未収録3座標の公表原表の実際の記号・注記を取得し、ゼロ／無該当／非集計を明示区別。根拠不十分なら `API_NOT_RETURNED_UNKNOWN_MARKER` を維持。
4. 産業分類・ベンチマーク改訂年の差、県別の適切な公表系列の存在、384件のうち未照合284件のリスクに応じた追加確認。公表版を混ぜない。
5. 正式QA昇格は既採用の2026年12月14日四段階QA基準に従い、独立原本QAと研究範囲Cを混同せず、対象セル・出版版を明示する。

## 関連記録
- [PROGRESS](./PROGRESS.md)、[HANDOFF](./HANDOFF.md)、[NEXT_ACTIONS_109](./NEXT_ACTIONS_109.md)
- [研究Issue #20 最終報告](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/issues/20#issuecomment-7698973597)
- [エンジンIssue #55](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/55)

**受渡し**：本ファイルの作成・読み戻し以降、このチャットの担当範囲からC02-4を除外する。他のチャットへ直接メッセージ送信はできないため、固定リンクを転送すること。
