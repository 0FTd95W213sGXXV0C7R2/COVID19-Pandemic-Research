# C04〜C07 産業・家計・家庭・文化：原資料再利用・比較可能性ゲート

記録日時（日本時間）：2026-12-05T09:01:23+09:00

上位研究計画・従属実行計画の12/9工程を前倒し。27領域維持。統計分析と論文本文の代筆は実施しない。

## 独立の算術QA

C04：2017年1月〜2024年12月の月次倒産96/96行で「全負債区分総数＝1000万円未満＋1000万円以上」の転記内訳一致。C06：2017〜2024年度DVセンターの8/8年度で電話・面接・その他＝相談総件数。C07：2019〜2024年度文化直接鑑賞の6/6年度で回答割合合計100%。既存GitHub CSVに対する再検査で、原本PDF・XLSの新規保存ではなく、政策効果分析でもない。

## C04企業

負債1000万円以上に揃えた96か月系列は既存監査で外部36か月一致。2019年はBMAA 8384件、TSR系白書8383件、差1件をHOLD。倒産と休廃業・解散は別調査母集団（後者TDB）なので結合しない。文献候補はMiyakawa, Oikawa and Uedaの日本企業退出論文、原著全文の手法は未認証。

## C05家計

既存の家計・CPI CSV原本8件のSHA・対象月監査を再利用。公式2018年家計簿変更による原数値と変動調整値を分離。新たに2024年1月以降の公表結果変更・一部季節調整値作成取りやめの官公庁告知を確認。対象系列のどこに断絶があるかは未監査。JPSRE v19キーワード検索（家計調査2024）は0件だったが、統計コード00200561のカタログは56件確認。v19最初の5件、v20の第1〜2頁計10件を取得。ただしv20第2頁監査はprior_pages_requiredであり56件すべての取得を主張しない。

## C06家庭

DV相談内訳は8年度すべて一致するが、相談＝実被害発生ではない。センター数変動、DVプラス2020年追加で観測過程の変化あり。児相の2022年度旧速報219170→訂正版214843の4327件訂正は行政集計ルール上の問題として既存一次公文書で確認済。2017〜21年度の訂正リスクHOLD。研究候補はYamaokaほかの養育行動研究。

## C07文化

文化庁の直接鑑賞率6行内部整合。ただし2019年度標本n不明、2021年度『分からない』回答選択肢削除と標本数変化、自治体・交通・スポーツの他系列不足。A-CHILD文化活動と精神保健の横断研究 DOI 10.3390/ijerph182413404 はSider Scholarで書誌・PDF所在確認、政策因果効果の根拠とはしない。

## JPSRE/Sider確認

- v19: getStatsList検索0件（否定証拠にはならない）、getDataCatalog 5/56件。
- v20: getDataCatalog 10/56件まで照会、ページ2は prior_pages_required。
- v21 PDF Experiment: C04〜C07に無関係な固定PDF 306986 bytes、SHA256 b43b9664442e6435c2244088b62b84a6c7f3036dd63aae94c2230ded992738bb。取得完遂に計上しない。
- Sider Scholar: C04 7件、C06 8件、C07指定DOI 1件、C05 8件の書誌候補。重複・対象外・非査読資料の可能性あり、原著全文未査読。

## 主要HOLDおよび次の作業

C04 2019年の1件差／C05 2018・2024系列断絶／C06児相過年度訂正・DVの窓口追加／C07回答設計変更・2019 n不明。いずれも因果効果の主張には転用不可。次はG01とX01の政策決定・財政・交絡・格差の監査。原本未取得の産業別・地域別・文化スポーツ・公共交通も維持。

## 原典

- C04-01 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/c04/c04_bmaa_2017_2024_96month_debt_threshold_source_cells_20261201.csv
- C04-02 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/C04_BMAA_96MONTH_THRESHOLD_RECONCILIATION_20261201.md
- C04-03 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/C04_BMAA_96MONTH_THRESHOLD_RECONCILIATION_20261201.md
- C04-04 https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/b1_1_8.html
- C04-05 https://pmc.ncbi.nlm.nih.gov/articles/PMC9181203/
- C05-01 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/audits/rebuild_2026/economy_household_cpi_20261128/README.md
- C05-02 https://www.stat.go.jp/info/today/140.html
- C05-03 https://www.stat.go.jp/data/kakei/change/change24.html
- C05-04 https://www.e-stat.go.jp/stat-search/files?toukei=00200561
- C05-05 https://doi.org/10.1007/s11205-024-03478-6
- C06-01 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/c06_cao_dv_center_fy2017_2024_national_source_values_20261203.csv
- C06-02 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/c06_cao_dv_center_fy2017_2024_national_source_values_20261203.csv
- C06-03 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/C06_FY2022_CHILD_ABUSE_4327_CORRECTION_PRIMARY_NOTICES_AND_PRE2022_HOLD_20261203.md
- C06-04 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/C06_FY2022_CHILD_ABUSE_4327_CORRECTION_PRIMARY_NOTICES_AND_PRE2022_HOLD_20261203.md
- C06-05 https://pmc.ncbi.nlm.nih.gov/articles/PMC8609455/
- C07-01 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/c07_culture_direct_attendance_2019_2024_20261203.csv
- C07-02 https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/C07_H04_H05_PUBLIC_EVIDENCE_AND_COMPARABILITY_GATE_20261203.md
- C07-03 https://doi.org/10.3390/ijerph182413404
