# C01：2020～2022年度『不登校児童生徒の欠席期間別実人数』原Excelの30日補正可能性監査

記録日時（JST）：2026-12-02T12:47:08+09:00
判定：PASS_THREE_ORIGINAL_DURATION_TABLES__BRIDGE_COUNT_NOT_POINT_IDENTIFIED
検証：22件、不一致：0件。

## 探索範囲と限界
e-Stat公開の不登校児童生徒の欠席期間別実人数に限定した原Excel3件をSHA256原本保存。
これらの欠席期間集計を、COVID期の全長期欠席者に対するA<30かつA+S>=30の人数と同一視しない。
文字列検査は原項目名の確認であり、未掲載を全国全資料について断定するものではない。

## 原本
- 2020年度：https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032126099&fileKind=0 ／詳細 https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0&toukei=00400304&tstat=000001112655&tclass1=000001158557&tclass2=000001158558&tclass3=000001158562&result_page=1&tclass4val=0&stat_infid=000032126099 ／SHA256 17364a3a3498ae3428e1fbce89ecd0a393ff19796beb6fd8e642ef82e8cfe4bd ／data/raw/education/c01/estat_2020_2022_absence_period/FY2020_nonattendance_duration_original_000032126099.xlsx
  - シート：小中長期欠席（4-1-2）
  - 明示的なA<30および出席停止等との組合せ候補数（文字列のみ）：0
- 2021年度：https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032250569&fileKind=0 ／詳細 https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0&toukei=00400304&tstat=000001112655&tclass1=000001171046&tclass2=000001171047&tclass3=000001171051&result_page=1&tclass4val=0&stat_infid=000032250569 ／SHA256 f7a0850816400c3088206eb5b613d782bc896b57e9da060fdb71e8b36b730289 ／data/raw/education/c01/estat_2020_2022_absence_period/FY2021_nonattendance_duration_original_000032250569.xlsx
  - シート：小中長期欠席(4-1-2)
  - 明示的なA<30および出席停止等との組合せ候補数（文字列のみ）：0
- 2022年度：https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040108346&fileKind=0 ／詳細 https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0&toukei=00400304&tstat=000001112655&tclass1=000001210480&tclass2=000001210481&tclass3=000001210485&result_page=1&tclass4val=0&stat_infid=000040108346 ／SHA256 4db6b5f580e51a3e91e2bc264f1ebdbc1f78f76fddf5fb5f50d57d69f308a5d6 ／data/raw/education/c01/estat_2020_2022_absence_period/FY2022_nonattendance_duration_original_000040108346.xlsx
  - シート：小中長欠（4-1-2）
  - 明示的なA<30および出席停止等との組合せ候補数（文字列のみ）：0

## 独立した政府一次資料
文部科学省公式用語解説：https://www.mext.go.jp/b_menu/toukei/chousa01/shidou/yougo/1267642.htm
このページは『病気』『経済的理由』『不登校』の理由で30日に満たず出席停止等を足して30日以上となるものを『その他』に含むことを説明する。
ただし『その他』には旅行・家庭の事情等の別理由もある。その他の全人数を橋渡し群とはしない。

## 未解決
年度別・学校種別別・設置者別・理由別の、欠席日数A<30かつ合算A+S>=30人数を含むクロス集計が必要。
公開全資料で当該集計が存在しないと断定したわけではない。分母は既存監査PASS、30日基準を統一した分子・率・因果はHOLD。

## QAエラー
