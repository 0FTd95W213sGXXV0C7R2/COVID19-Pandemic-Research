# A04 週次調査：原Excelの9様式代表列・脚注・原セル座標監査

実行日時（日本時間）: 2026-12-02T13:47:13.808625+09:00

- 原本SHA-256再確認: 171/171
- 47都道府県行の再確認: 8037/8037
- 様式構造: 9種、時系列連続期間は10（2021-01-13に単発様式）
- 代表＋境界時点: 17
- 代表＋境界の原列/多段見出し: 380 件
- 全171時点の使用率・入院率等の原列プロファイル: 686 件
- 使用率候補列の原ダッシュ表記: 4570 セル（数値化・ゼロ変換禁止）
- 使用率候補列の原パーセント文字列: 846 セル（数値換算なし）
- 2021-02-24および2021-03-31のH/M/R列は全47県で%付き文字列。2021-04-07は数値形式。
- 2023-11-01のH/N/T列は各45県で－、2023-12-06は各47県で－。すべて原表記保持。

## 受入判定
原表構造・出典・セル位置の保存: VERIFIED。定義の異なる期間の結合: HOLD。統計解析: 未実施。

## 一次資料
- https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00023.html
- https://www.mhlw.go.jp/content/001178676.pdf
- https://www.mhlw.go.jp/content/001164508.pdf
- https://www.mhlw.go.jp/content/001238243.pdf

## 生成済み再現データ
- data/metadata/a04/weekly_nine_schema_excel_header_note_qa_20261202.json
- data/metadata/a04/weekly_nine_schema_excel_column_qa_20261202.csv
- data/metadata/a04/weekly_all_rate_original_token_qa_20261202.csv

原セル単位の脚注意味は日付・県・列で再審査。2021年初期の率のスケール変化は未確定。
2024-02-02アーカイブ表示とリンク先PDFの2月7日表示の不一致は未解決。
