# C01：2020～2022年度e-Stat理由別長期欠席集計・原Excel（4-1-1）

記録日時（JST）：2026-12-02T12:48:38+09:00
結果：PASS_FY2020_2022_THREE_ORIGINAL_REASON_XLSX__BRIDGE_ESTIMATE_HOLD
QA：22件、エラー：0件。

対象：小・中学校（国公私立別）の理由別長期欠席者数。欠席期間別表4-1-2とは別原本。
この3原Excelが公表する理由別人数を、A<30かつA+S>=30の直接計数とは見なさない。

## 一次原資料・SHA256
- 2020 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032126098&fileKind=0 ／公式一覧 https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0&toukei=00400304&tstat=000001112655&tclass1=000001158557&tclass2=000001158558&tclass3=000001158562&result_page=1&tclass4val=0&stat_infid=000032126098 ／SHA256 1f8fa189b6c246da0fbc82241123530e014dbc7ca3c6c8c8f2d5ec8d2f6cfafc ／data/raw/education/c01/estat_2020_2022_reason_4_1_1/FY2020_reason_4-1-1_original_000032126098.xlsx
- 2021 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032250568&fileKind=0 ／公式一覧 https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0&toukei=00400304&tstat=000001112655&tclass1=000001171046&tclass2=000001171047&tclass3=000001171051&result_page=1&tclass4val=0&stat_infid=000032250568 ／SHA256 d7b33814e634af4e72cb1dc0220efa74c9b776c1fd0b66d91fed7524950d10c3 ／data/raw/education/c01/estat_2020_2022_reason_4_1_1/FY2021_reason_4-1-1_original_000032250568.xlsx
- 2022 https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040108345&fileKind=0 ／公式一覧 https://www.e-stat.go.jp/stat-search/files?layout=datalist&cycle=0&toukei=00400304&tstat=000001112655&tclass1=000001210480&tclass2=000001210481&tclass3=000001210485&result_page=1&tclass4val=0&stat_infid=000040108345 ／SHA256 90a710ec789000272ff8131121d22f2f7fa8c68d24d0246e635d85b1c0ebb504 ／data/raw/education/c01/estat_2020_2022_reason_4_1_1/FY2022_reason_4-1-1_original_000040108345.xlsx

## 今後の定量境界
一次回答票で『A<30の橋渡し群はその他または感染回避に分類』が確認できれば、条件付きで B >= C - (その他+感染回避) の下界が可能かを検証する。
これは校種・設置者・年度・分類の完全な一致が必要であり、現段階で人数の点推定として使わない。

## 未解決
全長期欠席者の欠席日数Aと出席停止等Sの同時クロス集計。未取得はゼロではない。率・因果解析はHOLD。

## 不一致
