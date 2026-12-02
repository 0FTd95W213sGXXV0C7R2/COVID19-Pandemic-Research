# C01：学校提出用Excelと行政データ保有粒度の区別（2020・2021年度）

日本時間記録：2026-12-02T13:17:00+09:00
結果：PASS_TWO_GOVERNMENT_ORIGINAL_SCHOOL_EXCEL_FILE_NOTICES__MEXT_ASP_HOLD、原PDF 2件、QA 24件、エラー0件。

## 新たな原本の検証と保存
- FY2020 原資料：https://www.pref.osaka.lg.jp/documents/25823/00-1_fu_irai_02_3757_1.pdf、SHA256 d9dc8feda2f8a0e019d7ddaa1b7942f8083518a3002c7ea53219d870bf7f0484、PDFページ数=3、原本保管=data/raw/education/c01/official_submission_process_2020_2021/FY2020_Osaka_private_school_official_submission_notice.pdf
  - PDFの関連ページ（1始まり）：{"separate_submit_file": [1, 2], "restricted_file_channel": [1, 2], "school_unit": [1, 2], "input_vs_formula_cells": [2], "automatic_generated": [1]}
- FY2021 原資料：https://www.pref.osaka.lg.jp/documents/25829/00_fu_irai_03_3089.pdf、SHA256 bf5584ee399e42de4c7e690e70fcca5230b3a61bce10094f2e99aa8d8952df4f、PDFページ数=3、原本保管=data/raw/education/c01/official_submission_process_2020_2021/FY2021_Osaka_private_school_official_submission_notice.pdf
  - PDFの関連ページ（1始まり）：{"separate_submit_file": [1, 2], "restricted_file_channel": [1, 2], "school_unit": [1, 2], "input_vs_formula_cells": [2], "automatic_generated": [1]}

## 原本から確定できること
- FY2020・FY2021の大阪府私立学校向け依頼文では、学校調査票と別の学校名／学校提出用の電子ファイルが存在し、セキュアSAMBAを使用するExcel形式での提出が指定される。
- FY2021には学校単位でのExcelファイル分離、学校コード、入力可能な黄色セル、計算式入り灰色セルが明示される。
- 学校の回答後に学校提出用ファイルが自動生成されるという記載がある。
- 通知原文は公開だが、学校回答用の電子Excelテンプレート及び実際に提出されたファイルは今回アクセスしていない。

## この原本だけでは分からないこと
- 国・県に送られる提出用ファイルの**各フィールドの内容**は分からず、生徒別A/S/Pの日数を含むことも証明できない。
- これらは大阪府の私立学校向け2020/21年度手順であり、2022年度や他都道府県の手順を証明しない。
- 学校での出欠原記録と政府統計の提出ファイルは別の情報層である。後者を確認するには、学校用記入操作マニュアルのデータ出力仕様、年度別変数一覧が必要。
- 現行C01増分式は A+P<30 かつ A+S+P>=30。公表理由別集計だけで人数補正を実行しない。

## 未送信の事前相談で要求する情報
1. FY2020・2021・2022それぞれ、学校提出用ファイルの**空の変数定義表／セル項目一覧**と学校別・個人別のレコード構造。
2. 校長の出席扱いPを含むA/S/Pの共同条件について、元データ側に日数・人数の独立項目があるか。
3. 文科省に存在しない場合、都道府県・学校が保存する原出欠情報から匿名集計Dだけを再作成可能か、保存期間・法制度・匿名性を含めて判断。
4. 教職員名や児童生徒のID、個票を受領しないことと、秘匿セルの逆算を防止することを前提に依頼。

## 判定
行政上の学校単位Excel提出方法は確認済。国の変数コードブック、個人別A/S/Pの保有、30日判定補正人数、率比較、因果推定はHOLD。

## QAエラー
