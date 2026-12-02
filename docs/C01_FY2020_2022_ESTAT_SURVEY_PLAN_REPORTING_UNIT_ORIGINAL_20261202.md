# C01 e-Stat原調査計画：学校回答単位の根拠と個人A/S日数保有の限界

記録日時JST：2026-12-02T13:05:28+09:00
監査結果：PASS_OFFICIAL_ESTAT_SCHOOL_RESPONDENT_PLAN__CENTRAL_PERSON_A_S_HOLD、検証13件、エラー0件。

## 原資料
- e-Stat原調査計画PDF：https://www.e-stat.go.jp/surveyplan/p00400304001/download/sp001/mm001
- SHA256：a72a0be3448e130e2c44e51f3635a5df958627a2fe79f73d4f7f92b931812fe2
- 原本保存：data/raw/education/c01/official_survey_plan_2020_2022/eStat_official_school_guidance_survey_plan_original.pdf

## 記載箇所（PDFの1ページ始まり）
- school_respondent_population：p1
- elementary_respondents：p1
- school_submission_method：p2
- survey_delivery：p1,2,6
- elementary_aggregate_reasons：p3
- highschool_aggregate_reasons：p4
- all_school_types：p1,4

## 証明できる範囲
公式調査計画は国公私立の学校を対象に調査票を配布・回収し、学校が回答を記入する方式を説明する。
理由別長期欠席者数は学校回答・公開統計表として集計される。学校の生徒指導要録には欠席日数Aと出席停止・忌引き等Sの2欄が存在する（別資料の2020大阪公式Q&A）。
**学校がA/S欄を使って選定することは、中央に生徒ごとの日数A/Sが送られて保存される証拠ではない**。
年度別の個票データ項目、申出資格、匿名クロス集計可能性は未確定。
原調査計画の公表版が2020～2022年度の三年度すべてに同内容で適用されたと断定しない。

## 必要な問い合わせ（未送信）
学校から中央へ提出する元の電子調査票の2020～2022年度バージョンに、A/Sが生徒別・学校別集計別にどの粒度で含まれるか。
A<30、A+S>=30の人数が元回答データから計算できるか、第三者には匿名集計のみの提供ができるか。
集計不能なら元の回答変数・保有期限・資料の制約を確認する。

## 判定
COVID期分子の補正・年度横断率・因果推定：HOLD。

## 不一致
