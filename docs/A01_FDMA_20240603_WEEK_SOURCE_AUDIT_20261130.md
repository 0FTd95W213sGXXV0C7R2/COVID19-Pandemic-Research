# A01 消防庁2024年度週次PDF原表・追加取得監査

記録日時（日本時間）：2026-11-30 21時台 JST（正確な秒は未取得）

## 今回の取得（2024年6月3日～9日）
- 一次資料：総務省消防庁「各消防本部からの救急搬送困難事案に係る状況調査（抽出）の結果（各週比較）」
- 原PDF：https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60603.pdf
- PDFのテキスト解析で表示した原表52消防本部×6数値＝312値を `data/provisional/fdma/a01_20240603_52_departments_pdf_text.csv` に転記。
- 52本部の内訳を集計し、原PDFの合計行と以下の6列がすべて一致（数値不一致0）：
  - 搬送困難・今回 2,557件
  - 搬送困難・前週 2,361件
  - 搬送困難・前年同期 2,651件
  - 救急出動・今回 61,056件
  - 救急出動・前週 60,807件
  - 救急出動・前年同期 63,087件
- 原資料が表示する受入れ照会回数や現場滞在時間の定義を変換・再解釈していない。52消防本部は全国全本部ではない。
- GitHub mainに暫定CSVを登録し、再取得で53行（ヘッダー1＋52本部）を確認済み。

## 未完了・禁止事項
- PDF本体の固定版保存・SHA256照合、画面による独立照合、全文セル再抽出の独立再現、訂正履歴・利用条件の監査は未了。
- 消防本部名の字体・OCR表記揺れ（例：消防庁／消防厅）を統制済みとは扱わない。名称の照合と原PDFとの独立比較が必要。
- 今回の2024-06-03週は既存の2025-03-31以降の86週台帳には含まれない。2024-04-08～2025-03-30の51週が収録されたことを意味しない。
- 前週・前年同期列は各週の独立原本確認までそれぞれの週のデータに転用しない。
- 搬送困難事案件数／救急出動件数の比率計算、推測統計、政策効果分析、正式採用は禁止。現段階は原表値の暫定転記のみ。

## 次に進める作業
1. 2024-04-08～2025-03-30の52週の原PDF URL・対象週・公表版の台帳登録。
2. 各週の52本部表を独立取得し、合計行照合・原本SHA256・本部名称照合を完了する。
3. 従来の2024-04-01週暫定データと2025年度以降の86週台帳に接続するときは様式境界を明示する。

## 追加取得：2024年4月8日～14日（新様式の初週）
- 原PDF：https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60408.pdf
- CSV：`data/provisional/fdma/a01_20240408_52_departments_pdf_text.csv`
- 52消防本部×6指標＝312値を原表テキストから暫定転記。52本部の合計と公式公表合計の一致を6列確認（搬送困難今回2,519、前週2,680、前年同期2,558、出動今回59,656、前週60,603、前年同期58,216）。
- 前週出動60,603件は先に別のPDF（2024-04-01～07）の当週出動60,603件と一致。前週搬送困難2,680件も同じ週の今回値2,680件と一致。**ただし集計一致は個別52本部のセル独立検証・原PDF原本ハッシュを代替しない。**
- 新旧調査様式境界の連結に関する根拠を1週分追加したが、系列正式採用・比率分析は引き続き禁止。

## 2026年11月30日 21時台 JST：4週分の追加取得・検証（2024-04-15～2024-05-12）
- 新規CSV：`data/provisional/fdma/a01_20240415_20240506_four_week_pdf_text.csv`
- 消防庁公式PDF（週ごとに一次原表テキストを取得）：
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60415.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60422.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60429.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60506.pdf
- 4週×52消防本部×6指標＝208本部週・1,248数値。各週52本部の合計値を消防庁公表合計6列すべてと比較し、不一致0件（24/24一致）。
- 順序：搬送困難今回、搬送困難前週、搬送困難前年同期、救急出動今回、救急出動前週、救急出動前年同期。
  - 2024-04-15：[2496,2519,2548,60478,59656,58748]
  - 2024-04-22：[2458,2496,2610,61194,60478,59852]
  - 2024-04-29：[2905,2458,3122,63332,61194,62785]
  - 2024-05-06：[2613,2905,2494,61138,63332,59850]
- GitHubに書き戻したCSVを再取得し、4週それぞれ52本部・合計208行を確認済み。
- **注意：PDFテキスト抽出に消防本部名の文字化け・異体字が見られるため、名称は未照合。公表合計一致は各セルの独立照合ではない。** PDF原本SHA256の固定保存、版の確定、全文独立照合、再配布条件審査も未実施。
- 2024年度51週のうち、取得済み週：2024-04-08、04-15、04-22、04-29、05-06、06-03の計6週。残り45週。前週・前年同期列を別週の独立取得値として転用しない。正式採用・救急搬送困難率計算・統計分析禁止。

## 2026-11-30 21時台 JST：2024年度4週・1,248値を追加（2024-05-13,05-20,05-27,06-10）
- 登録CSV：`data/provisional/fdma/a01_20240513_20240610_four_week_pdf_text.csv`
- 消防庁公式一次PDF：
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60513.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60520.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60527.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60610.pdf
- 各週52本部、6指標の公式合計と本部別再集計が一致（24列中24一致）。原表数値計208本部週×6＝1,248値。
- 各週の合計は[搬送困難今回,前週,前年同期,救急出動今回,前週,前年同期]の順：
  - 2024-05-13 [2485,2613,2561,61195,61138,61830]
  - 2024-05-20 [2509,2485,2522,62615,61195,60332]
  - 2024-05-27 [2361,2509,2345,60807,62615,61751]
  - 2024-06-10 [2528,2557,2769,65410,61056,65633]
- GitHubに保存したCSVを再取得し、4週×52本部＝208行であることを確認。
- 2024-04-08～2025-03-30の51週のうち、今回までに10週分を暫定登録。残り41週。なお2024-06-03週も登録済みだが当該バッチへの再収録はしていない。
- **限界**：PDF全文バイナリのSHA256、画像でのセル検査、52本部の名称正規化、訂正履歴、再配布条件は未検証。抽出テキスト由来の表記揺れがあるため本部名一致には利用不可。正式採用・率計算・統計分析は禁止。

## 2026-11-30T22:06:05.815+09:00 JST：7週単位の定常取得開始（2024-06-17～2024-08-04）
- ユーザー指定：以降は1回7週ずつの取得・照合・登録を行う。実行不能な週があれば未検証のまま無理に採用せず、失敗と週番号を報告する。
- 追加CSV：`data/provisional/fdma/a01_20240617_20240729_seven_week_pdf_text.csv`。7週×52消防本部×6数値＝2,184値。
- 原PDF：https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60617.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60624.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60701.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60708.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60715.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60722.pdf
  - https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60729.pdf
- PDF第1頁の表から各週52本部を抽出し、[搬送困難今回,前週,前年同期,出動今回,前週,前年同期]の6列を52本部分再集計。全7週の公表合計42列に対し42列一致、差異0。
  - 2024-06-17 [2556,2528,2617,64022,65410,64653]
  - 2024-06-24 [2608,2556,2757,66629,64022,66803]
  - 2024-07-01 [2922,2608,2994,73222,66629,68737]
  - 2024-07-08 [3553,2922,3634,75088,73222,74814]
  - 2024-07-15 [4105,3553,4357,76775,75088,77623]
  - 2024-07-22 [4417,4105,4465,79465,76775,79880]
  - 2024-07-29 [4000,4417,4412,78678,79465,79079]
- GitHub main登録後、ファイルを再取得して7週×52本部＝364行を確認。
- **2024年度（2024-04-08～2025-03-30）51週中、17週を暫定転記、残り34週。**
- PDF原本バイナリ保存・SHA256・独立全セル照合・消防本部名OCR表記の精査・版管理は未完。ここで行ったのはPDFテキスト抽出と公表総計の整合性確認のみ。正式採用・率計算・統計分析は未実施。

## 2026-11-30T22:08:43.607+09:00 JST：2024年8月5日～9月22日分・7週追加（7週バッチ2回目）
- 新規CSV：`data/provisional/fdma/a01_20240805_20240916_seven_week_pdf_text.csv`。
- 7週×52消防本部×6指標＝364消防本部週・2,184値を一次PDFテキストから暫定転記し、週別公表合計42列中42列が完全一致。
- 週別[搬送困難今回,前週,前年同期,救急出動今回,前週,前年同期]と原PDF：
- 2024-08-05: [3902,4000,5273,74939,78678,77513] / https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60805.pdf
- 2024-08-12: [3637,3902,5357,72760,74939,76713] / https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60812.pdf
- 2024-08-19: [3117,3637,5356,69821,72760,75301] / https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60819.pdf
- 2024-08-26: [2341,3117,4710,62548,69821,72366] / https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60826.pdf
- 2024-09-02: [2439,2341,4312,65068,62548,68523] / https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60902.pdf
- 2024-09-09: [2552,2439,4349,65305,65068,69952] / https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60909.pdf
- 2024-09-16: [2654,2552,4154,64376,65305,67611] / https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60916.pdf
- GitHubへ登録したCSVの再取得結果は7週各52行・全364行。
- 2024年度2024-04-08～2025-03-30の51週に対する暫定転記は24週／51週。**残27週**。次バッチは2024-09-23開始週から7週。
- PDF原本バイナリSHA256、PDF画面での独立原セル検査、消防本部名のOCR文字化け・正規化、版と訂正履歴、利用条件の確認は未完。PDF抽出値の公表合計との一致を正式採用や分析の許可と解釈しない。比率・推測統計・政策評価は未着手。

## 2026-11-30T22:10:51.289+09:00 JST：2024-09-23～2024-11-10、7週分の追加取得
- 登録CSV：`data/provisional/fdma/a01_20240923_20241104_seven_week_pdf_text.csv`。7週×52消防本部×6項目＝2,184値。
- 原PDF1頁の週見出しと各本部表をテキスト抽出。7週全てで52消防本部、6指標の公表合計42/42一致。開始週・6指標の集計値と一次資料：
- 2024-09-23: [2371,2654,3302,61002,64376,64730] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60923.pdf
- 2024-09-30: [1982,2371,2900,60176,61002,62056] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r60930.pdf
- 2024-10-07: [2222,1982,3011,61128,60176,62760] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61007.pdf
- 2024-10-14: [2435,2222,2816,61895,61128,63141] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61014.pdf
- 2024-10-21: [2088,2435,2714,61727,61895,63212] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61021.pdf
- 2024-10-28: [1981,2088,2858,60440,61727,64566] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61028.pdf
- 2024-11-04: [2197,1981,2647,62672,60440,61287] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61104.pdf
- GitHubへ登録後のファイル再取得で7週とも52行・計364行を確認。
- 2024年度51週中、**暫定取得済み31週、未取得20週**。次回7週は2024-11-11～2024-12-29。
- 品質制限：PDF原本バイナリ／SHA256、図像原表との独立全セル照合、本部名OCR表記揺れと名称統制、改訂履歴は未検証。ここで実施したのはPDFテキスト抽出と週別公表合計照合であり、数値正式採用ではない。比率・統計分析・政策効果分析を開始しない。

## 2026-11-30T22:13:35.421+09:00 JST：2024-11-11～2024-12-29、7週分の追加取得
- 登録CSV：`data/provisional/fdma/a01_20241111_20241223_seven_week_pdf_text.csv`。7週×52消防本部×6指標＝2,184値。
- 消防庁公式PDF第1頁の表から本部別値を暫定転記し、週別公表合計42/42指標に一致。原本が示す6指標順序は[搬送困難今回,前週,前年同期,救急出動今回,前週,前年同期]。
- 2024-11-11: [2260,2197,2738,63475,62672,63284] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61111.pdf
- 2024-11-18: [2299,2260,3126,62409,63475,65865] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61118.pdf
- 2024-11-25: [2185,2299,2968,64275,62409,65940] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61125.pdf
- 2024-12-02: [2375,2185,3294,65926,64275,68899] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61202.pdf
- 2024-12-09: [3098,2375,3429,70097,65926,67557] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61209.pdf
- 2024-12-16: [4413,3098,3453,81390,70097,70400] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61216.pdf
- 2024-12-23: [5757,4413,4214,87532,81390,77265] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61223.pdf
- GitHub mainへ登録後の再取得で7週各52行・364行を確認。
- 2024年度51週中、暫定取得済み38週、未取得13週。次バッチは2024-12-30開始週から7週。
- 注意：PDF原本の固定保存とSHA256、原表画像による独立全セル照合、消防本部名OCR表記揺れ、訂正履歴・利用条件の検証は未完。公表合計との一致のみで数値の正式採用は不可。比率計算、統計分析、政策評価は未実施。

## 2026-11-30T22:15:51.294+09:00 JST：2024年12月30日～2025年2月16日、7週の追加取得
- 暫定CSV：`data/provisional/fdma/a01_20241230_20250210_seven_week_pdf_text.csv`。
- 7週×52消防本部×6指標＝2,184値、消防庁一次PDFの本部別表からテキスト抽出。週別公表合計42項目中42項目一致。
- 指標順：[搬送困難今回、前週、前年同期、救急出動今回、前週、前年同期]、各週の再集計と原PDF：
- 2024-12-30: [7773,5757,4757,89916,87532,74054] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r6/coronavirus_kekka_r61230.pdf
- 2025-01-06: [7768,7773,5594,80131,89916,70615] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70106.pdf
- 2025-01-13: [6804,7768,5770,71269,80131,67603] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70113.pdf
- 2025-01-20: [4888,6804,5046,65381,71269,66583] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70120.pdf
- 2025-01-27: [3246,4888,4181,62668,65381,64682] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70127.pdf
- 2025-02-03: [3575,3246,4812,65633,62668,66768] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70203.pdf
- 2025-02-10: [4119,3575,4741,69499,65633,66212] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70210.pdf
- GitHub main保存後にCSVを再取得し、7週すべて52本部・合計364行を確認。
- 2024年度51週中、暫定取得45週、残り6週（2025-02-17～2025-03-30）。ユーザー指定の通常7週バッチの最終残余は6週となるため、次回は残6週を処理。
- **未完**：PDF原本バイナリ保存・SHA256、画像原本に対する独立全セル照合、消防本部名のOCR文字化け検証と名称同一性チェック、改訂履歴。週別公表合計照合を正式採用と解釈せず、率計算・統計分析・政策評価を行わない。

## 2026-11-30T22:18:03.641+09:00 JST：2024年度の残り6週（2025-02-17～2025-03-30）を暫定転記
- 登録CSV：`data/provisional/fdma/a01_20250217_20250324_six_week_pdf_text.csv`。残余6週×52消防本部×6指標＝1,872値。
- 消防庁公式PDF第1頁の本部別値をテキスト抽出し、週ごとの52本部集計を公式公表合計と突合。6週×6指標＝36項目すべて一致。
- 各週の6指標順序：[搬送困難今回,前週,前年同期,救急出動今回,前週,前年同期]。
- 2025-02-17: [4047,4119,4066,68899,69499,62722] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70217.pdf
- 2025-02-24: [4102,4047,3559,69266,68899,63503] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70224.pdf
- 2025-03-03: [3661,4102,3693,65100,69266,62578] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70303.pdf
- 2025-03-10: [3556,3661,3836,64529,65100,63970] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70310.pdf
- 2025-03-17: [3481,3556,3553,66884,64529,61867] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70317.pdf
- 2025-03-24: [3120,3481,3667,64497,66884,63946] https://www.fdma.go.jp/disaster/coronavirus-situ/items/r7/coronavirus_kekka_r70324.pdf
- GitHubへの登録後に再取得し、6週各52本部・全312行を確認した。
- **A01 2024年度（2024-04-08～2025-03-30）の全51週が暫定転記上は揃った。週数51/51＝リンク・表取得範囲の充足であり、独立検証済み51/51を意味しない。**
- 次は原本の固定バイナリ収集とSHA256、PDF画像を使った独立セル検証、OCR文字化けを含む52消防本部名称の統一・本部同一性検査、訂正履歴・利用条件の確認を行う。
- **正式採用判定は保留。割合計算・推測統計・政策評価に進まない。**
