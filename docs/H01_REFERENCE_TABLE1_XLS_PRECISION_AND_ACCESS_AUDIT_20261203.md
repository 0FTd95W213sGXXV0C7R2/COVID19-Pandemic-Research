# H01｜参考表1原本の取得失敗・分母精度ゲート（2026-12-03 JST）

## 作業日時
- 2026-12-03 18:42:27 JST（JPSRE v19最終公式カタログ再取得）
- 本監査は前回監査に追加するもので、原本の受領や統計分析は完了していない。

## 対象
- 2017～2019年の日本人人口、男女×19年齢群×3年＝114セルの「人」単位の補間補正人口分母。
- 出典基準は2015年および2020年国勢調査結果による補間補正人口。2015年基準の未補正値や丸め値に黙って置換しない。

## JPSRE v19 getDataCatalog 検証
- 検索: `searchWord=国勢調査結果による補間補正人口&limit=10`
- API正常終了、6件全件取得（pageAudit.complete=true）
- 取得日時: 2026-12-03T18:42:27.000+09:00
- API応答SHA-256: `57d6648d4b7ed8c0b7731a699628fff0301deb8550fbbfd2304f3ac5017630cd`（Excel原本のハッシュではない）
- データセット: `人口推計_国勢調査結果による補間補正人口_平成27年及び令和２年国勢調査結果による補間補正人口_2020年`
- 参考表1: resource `000009053177`, statInfId `000032166852`, `XLS_REP`
- 正式表名: 「年齢（各歳），男女別人口の計算表―総人口，日本人人口」
- 原本URL: https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000032166852&fileKind=4
- 公表日: 2022-02-03
- 比較対象「全国表1」: statInfId `000032166839`, https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000032166839&fileKind=0

## ファイル受領試行と結果
- e-Stat公式ファイルURLに直接アクセスを試みたが、Web読取ツールでは内部エラー、コンテナHTTP接続ではDNS名前解決失敗（www.e-stat.go.jp）。
- **参考表1の原本バイト取得は失敗**。HTTP 200、Excelファイル構造、シート名、セル値、精度、Excel原本SHA-256は全て未確認。
- JPSREのgetDataCatalogはメタデータを返すもので、原本Excel本体のバイト取得ではない。

## 丸めと受入判定
- 総務省統計局の補間補正人口公表説明では「千人未満は四捨五入している」との注記がある。公式説明：https://www.stat.go.jp/data/jinsui/2-6.html / https://www.stat.go.jp/data/jinsui/pdf/2-6.pdf
- 千人単位の公表値×1000は元の「人」単位データの復元ではない。丸め後の数値を正確な実人数と偽らない。
- 参考表1の計算表が人単位を収録しているかは未確定。表名から精度は判断不能。
- **2017～2019年の114セルについて、この探索による新規採用は0/114。年齢調整死亡率・因果分析はHOLD。**
- 既存の別系列・別ヴィンテージの2017年分母や2017～2024年死亡数の保存実績を取り消すものではない。

## 学術資料の位置づけ
- Sider Scholarで Wolf, Morgan, Flanigan「Age-Standardized Mortality Rates in the Caribbean: One Source, Three Different Interpretations」（OpenAlex W2791199134, https://openalex.org/W2791199134）を検索。本文の精査未了であり、解析手法の根拠には現段階で採用しない。

## 次段階ゲート
1. 公式 `XLS_REP` 実体をダウンロード可能な環境で入手。
2. 元バイトSHA-256、配布日時、単位、年・年齢・男女内訳、表示値と生セル値を確認。
3. 日本人人口の定義・補間補正ヴィンテージ、死亡側年齢区分、10月1日ストックと年人年の差を整理。
4. 全セルが公表実人数であると検証できた場合のみ再集計して受入。不能なら丸め不確実性を明示した代替設計を別途審査。

関連既存監査: https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/consolidation/H01_JPSRE_official_file_catalog_20261203.md
