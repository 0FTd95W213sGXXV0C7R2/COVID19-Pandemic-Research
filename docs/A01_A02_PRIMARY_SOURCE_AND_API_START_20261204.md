# A01/A02 一次資料・e-Stat原系列の取得開始

記録日時（日本時間）: 2026/12/4 23:55:52 JST
状態: A01/A02 原典特定、A02 API小標本取得。全期間・全地域データ取得完遂ではない。
準拠: README.md最上位研究計画、2026-12-15提出向け従属実行計画。未完遂領域で研究全体を止めない。統計分析は再開せず、論文本文は代筆しない。

## A01 救急医療
- 公式一次資料（消防庁）: https://www.fdma.go.jp/publication/rescue/post1.html （過去の救急救助の現況）
- 公式一次資料（消防庁）: https://www.fdma.go.jp/disaster/coronavirus-situ/post-1.html （救急搬送困難事案に係る状況調査）
- 定義確認資料（消防庁）: https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60603.pdf 、照会4回以上かつ現場滞在30分以上。本調査は抽出された消防本部の集計であり全国すべての救急出動の分母と自動的に結合しない。
- 2023年の救急自動車による出動7,638,558件、搬送6,641,420人: https://www.fdma.go.jp/publication/hakusho/r6/chapter2/section5/68130.html 。ヘリコプターを含む総数とは分ける。
- 全地域・全週の電子データ、元PDFの表セル、年次比較可能性: HOLD。原数値再計算・因果解釈なし。

## A02 一般診療、公式API実取得
- 政府統計「病院報告」、厚生労働省、統計コード00450023、月次・都道府県別「病院の1日平均外来患者数・外来患者延数，病院の種類・都道府県別」統計表ID 0004024140。公式ページ https://www.e-stat.go.jp/dbview?sid=0004024140
- JPSRE v19 getMetaInfo 実行日時 2026-12-04 23:55:22.322 JST、SHA256 074170548d5da1f1dc86894e355f6114d2bac52fa4d220c2c8d733b63d91fd5d、ステータス0。tab=260 (1日平均外来患者数) / 240 (外来患者延数)、cat01=100(総数),130(精神科病院),150(一般病院)、area=00000全国、01000〜47000都道府県。表示された時間軸は2024/04〜2025/09であり、2020〜2023年は別版や別表の確認が必要。
- JPSRE v20 getStatsData(0004024140, limit=10, metaGetFlg=N)、実行日時 2026-12-04 23:55:25.115 JST、SHA256 6f6e6af9d108ca4740909a4e690054bc62ab5c46123929e93cee59635d6cf3ec。全体5184セル、先頭10セル取得、NEXT_KEY 11。ページネーション未完了。元の数値文字列は全期間登録済みと扱わない。
- 原APIの欠測記号注記: '-' 計数なし、'0' 比率等が微小、'…' 不明・表章不適当、'･' 非該当。後続監査でそのまま保持。
- 2021年「病院報告」年間表ID 0004019986（在院患者延数等）、0004019999（外来患者延数）をJPSREの検索で発見したが未取得。概数と確定年報の混用禁止。

## Sider Scholar 書誌候補（結果の採録は未実施）
- Katayama et al. Influence of the COVID-19 pandemic on an emergency medical service system: a population-based, descriptive study in Osaka, Japan. https://openalex.org/W3033850900
- Rashed et al. Knowledge discovery from emergency ambulance dispatch during COVID-19: A case study of Nagoya City, Japan. https://openalex.org/W3129301637
- Hattori et al. Impact of the COVID-19 Pandemic on Emergency Medical Services: A Three-Year Analysis. https://openalex.org/W7140114206
- Katayama et al. Outcome of emergency patients transported by ambulance during the COVID-19 pandemic in Osaka Prefecture, Japan. https://openalex.org/W4390742859
- Ke et al. The impact of COVID-19 on heat-related ambulance calls and the challenges for emergency medical transport in the Kansai region, Japan. https://openalex.org/W4398198992
- 検索結果ID 3ff3db14-1af1-4bef-85ba-73f86a6846f8。原著の本文・効果量・バイアスを未確認のため数値を採用しない。

## その他のツール監査
- JPSRE v19「救急搬送人員」完全一致キーワード検索では候補を特定できなかった。これは消防庁に原資料がないという意味ではない。
- JPSRE v20同キーワードresolveはno_match。統計コード00450023から病院報告を特定。
- JPSRE v21 PDF Experiment prepare_pdf_transferは固定のe-Stat statInfId 000040156095 のPDF、306986 bytes、SHA256 b43b9664442e6435c2244088b62b84a6c7f3036dd63aae94c2230ded992738bb（2026-12-04 23:54:48.374 JST）。A01/A02の任意PDFを取得した証拠ではない。

## 次のデータ取得
1. A02：病院報告の2020〜2024年月次表の各版IDを収集し、外来延数、病床利用率、新入院・退院患者数等の地域×月次原系列を取得。
2. A01：消防庁の週次救急搬送困難事案の抽出消防本部・週単位の分子分母、定義変遷を監査して保存。
3. A03〜A05：既存GitHub/Drive原資料を再利用し、未取得の一次資料を補完。
判定: SOURCE_FOUND / METADATA_VERIFIED / API_10_CELLS_ACQUIRED / LONG_SERIES_HOLD。独自統計分析は未実施。
