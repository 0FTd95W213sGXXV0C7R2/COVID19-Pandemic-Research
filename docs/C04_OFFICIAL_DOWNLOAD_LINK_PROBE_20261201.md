# C04 全国月次・年次統計の一次配布元URL実測

記録日時（日本時間）：2026-12-01T12:29:59+09:00

この検査では公式ページにアクセスしてHTTP結果、ページSHA256、Excelリンクと周辺文脈を記録。表の数字は抽出せず、原ファイルの統計的な採用を行わない。

| 掲載元 | HTTP | Excelリンク件数 | 判定 |
|---|---:|---:|---|
| [SME_MONTHLY](https://www.chusho.meti.go.jp/koukai/chousa/tousan/index.html) | 200 | 1 | PAGE_FETCHED |
| [SME_WHITEPAPER](https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html) | 200 | 8 | PAGE_FETCHED |
| [SMALL_WHITEPAPER](https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/shokibo/b1_1_8.html) | 200 | 8 | PAGE_FETCHED |
| [TOKYO_MONTHLY](https://www.sangyo-rodo.metro.tokyo.lg.jp/data/sangyo/tosan) | 200 | 31 | PAGE_FETCHED |

2025年版白書の第1-1-60/61/62図は倒産件数と休廃業・解散件数の**別系列**。暦年・年度、月次・年次、TSR・TDBの公表規則を区別する。
2025年8月以降の中小企業庁の業種分類見出し変更は2017～2024の系列への機械的接続の可否に影響するので版を保全。
HTML取得403/503等の場合は未取得を記録し、原ファイルリンクを捏造しない。
出典の公表条件・第三者ライセンス未確認の間はTSR等のデータを無断再配布しない。
行政機関への照会なし。分析停止。

詳細：data/metadata/c04/c04_primary_source_links_probe_20261201.json
