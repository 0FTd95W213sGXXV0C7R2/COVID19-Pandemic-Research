# H03：2017–2024年度 学校保健統計・健診実施期間の比較可能性台帳

原資料定義の初回更新：2026-12-02T15:01:16+09:00。2017～19年度個別原典の確認更新（日本時間）：2026-12-02T15:04:36+09:00。対象は学校保健統計の**健康状態調査（裸眼視力を含む）**。既存の2017–24年度の**1,248原セルには一切変更を加えていない**。解析、補間、年次値の増減比較は未実施。

## 文部科学省確定値公表資料による年度別判定

| 年度 | 調査対象となる健診実施期間 | 制度上の状態 | 出典 |
|---|---|---|---|
| 2017 | 2017-04-01 ～ 2017-06-30 | 通常期間・個別確報で検証済み | [平成29年度 文科省確報](https://www.mext.go.jp/component/b_menu/other/__icsFiles/afieldfile/2018/03/26/1399281_01_1.pdf) |
| 2018 | 2018-04-01 ～ 2018-06-30 | 通常期間・個別確報で検証済み | [平成30年度 文科省確報](https://www.mext.go.jp/component/b_menu/other/__icsFiles/afieldfile/2019/03/25/1411703_01.pdf) |
| 2019 | 2019-04-01 ～ 2019-06-30 | 通常期間・個別確報で検証済み | [令和元年度 文科省確報](https://www.mext.go.jp/content/20200325-mxt_chousa01-20200325104819_1-1-1.pdf) |
| 2020 | 2020-04-01 ～ 2021-03-31 | COVID特例・年度末まで延長 | [文科省の当該年度確報](https://www.mext.go.jp/content/20210728-mxt_chousa01-000013187_1.pdf) |
| 2021 | 2021-04-01 ～ 2022-03-31 | COVID特例・年度末まで延長 | [文科省の当該年度確報](https://www.mext.go.jp/content/20221125-mxt_chousa01-000023558.pdf) |
| 2022 | 2022-04-01 ～ 2023-03-31 | COVID特例・年度末まで延長 | [文科省の当該年度確報](https://www.mext.go.jp/content/20231115-mxt_chousa01-000031879_1a.pdf) |
| 2023 | 2023-04-01 ～ 2024-03-31 | COVID特例・年度末まで延長 | [文科省の当該年度確報](https://www.mext.go.jp/content/20241127-mxt_chousa02-000038854_1.pdf) |
| 2024 | 2024-04-01 ～ 2024-06-30 | 通常期間に復帰・年度末延長なし | [文科省の当該年度確報](https://www.mext.go.jp/content/20250213-mxt_chousa01-000040132_1.pdf) |

**重要な一次資料の明示的な制約**：[2024年度確定値公表（2025-02-12）](https://www.mext.go.jp/content/20250213-mxt_chousa01-000040132_1.pdf)は、2020～2023年度の調査結果は測定時期が異なるため2024年度と比較できないと明記。2021年度、2022年度、2023年度の各確定値公表も調査期間の年度末延長と過去との単純比較不可を明記している。特例期間内であっても被検査者ごとの日付は公表データから復元できず、2020～2023年度同士の比較可能性は立証されない。

## 隣接年度の原数値比較ゲート（7件）

| 年度間 | 判定 | 理由 |
|---|---|---|
| 2017→2018 | `HOLD_FULL_MEASUREMENT_INVARIANCE_NOT_PROVEN` | 両年度の4～6月期間は年別確報で確認したが、詳細な測定不変性は未立証 |
| 2018→2019 | `HOLD_FULL_MEASUREMENT_INVARIANCE_NOT_PROVEN` | 通常期の一般規則のみで詳細な測定不変性は未立証 |
| 2019→2020 | `HOLD_MEXT_COVID_SURVEY_WINDOW_NONCOMPARABILITY` | 特例年度の影響。年度内の実測日分布不明 |
| 2020→2021 | `HOLD_MEXT_COVID_SURVEY_WINDOW_NONCOMPARABILITY` | 特例年度の影響。年度内の実測日分布不明 |
| 2021→2022 | `HOLD_MEXT_COVID_SURVEY_WINDOW_NONCOMPARABILITY` | 特例年度の影響。年度内の実測日分布不明 |
| 2022→2023 | `HOLD_MEXT_COVID_SURVEY_WINDOW_NONCOMPARABILITY` | 特例年度の影響。年度内の実測日分布不明 |
| 2023→2024 | `HOLD_MEXT_COVID_SURVEY_WINDOW_NONCOMPARABILITY` | 特例年度の影響。年度内の実測日分布不明 |

**結論：7件すべて、年度差や傾向・COVID効果推定の解析採用はHOLD。** 原セル監査がPASSしていることは時系列比較の妥当性を保証しない。2017–19年度の期間は今回の文科省確報で年度別に4～6月と独立検証した。ただし標本構造・校種・分母・測定不変性の詳細は未点検であり、単純な「比較可能」判定に格上げしない。

## 出典と管理

- [平成29年度・2018年3月26日](https://www.mext.go.jp/component/b_menu/other/__icsFiles/afieldfile/2018/03/26/1399281_01_1.pdf)
- [平成30年度・2019年3月25日](https://www.mext.go.jp/component/b_menu/other/__icsFiles/afieldfile/2019/03/25/1411703_01.pdf)
- [令和元年度・2020年3月23日](https://www.mext.go.jp/content/20200325-mxt_chousa01-20200325104819_1-1-1.pdf)
- [令和2年度・2021年7月28日](https://www.mext.go.jp/content/20210728-mxt_chousa01-000013187_1.pdf)
- [令和3年度・2022年11月30日](https://www.mext.go.jp/content/20221125-mxt_chousa01-000023558.pdf)
- [令和4年度・2023年11月28日](https://www.mext.go.jp/content/20231115-mxt_chousa01-000031879_1a.pdf)
- [令和5年度・2024年11月27日](https://www.mext.go.jp/content/20241127-mxt_chousa02-000038854_1.pdf)
- [令和6年度・2025年2月12日](https://www.mext.go.jp/content/20250213-mxt_chousa01-000040132_1.pdf)
- [令和6年度調査の概要](https://www.mext.go.jp/content/20250212-mxt_chousa01-000040132_2.pdf)
- [原セル1,248件の既存監査](H03_MEXT_VISION_2017_2024_1248_CELL_AUDIT_20261201.md)
- [比較可能性の機械可読台帳](../data/metadata/h03/h03_mext_2017_2024_survey_period_comparability_20261202.json)

統計的検定・グラフ・原セル補正を行わず、測定期間の定義とHOLD理由のみを更新。
