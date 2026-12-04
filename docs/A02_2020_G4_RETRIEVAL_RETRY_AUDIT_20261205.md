> **後続監査による状態更新（2026-12-05T00:42:09+09:00 JST）**：この文書の2019/2020年G4「原CSV未取得」「47都道府県合計HOLD」は当時の履歴であり、後にGitHub Actionsで原本が回収され、両年の47都道府県加算が全国総数と完全一致することを確認済み。2019–2024年の6年・47地域の算術検証も全年度PASS。詳細： [A02 6年・47都道府県一次資料監査](A02_2019_2024_SIX_YEAR_PREFECTURE_PANEL_VERIFICATION_20261205.md)。ただし、経年の定義同等性・報告完全性・因果推論は引き続きHOLD。過去の試行履歴を保持するため本文は改変しない。

# A02 2020年G4再取得監査

記録日時（日本時間）: 2026-12-05T00:32:14+09:00

対象: 厚生労働省令和2年病院報告 G4、統計コード00450023、原CSV statInfId=000032191427。

## 実施結果

- JPSRE v19・v20で2020年病院報告CSVカタログを再照会し、G4の表題と公式URLを確認。

- 公式CSV: https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032191427&fileKind=1

- 公式一覧: https://www.e-stat.go.jp/stat-search/files?cycle=7&layout=datalist&tclass1=000001165066&tclass2=000001165074&tclass3=000001165075&toukei=00450023&tstat=000001030749

- 今回のページ別取得の一部は prior_pages_required であり、今回のみを根拠に全ページ完了としない。既存の完全カタログは data/A02_2020_OFFICIAL_CSV_CATALOG_MANIFEST_20261205.json に保存済み。

- e-StatからのCSV直接取得はWeb internal error、ローカル実行はDNS名前解決失敗。CSVバイト・原本SHA256・2020年47都道府県の元行を未取得。

- JPSRE v20 getStatsListの絞込検索は0件だったが、getDataCatalogのG4存在と矛盾しない。

- JPSRE v21 PDF Experimentは固定PDFの準備用途であり任意のG4 CSV取得には未対応。

## 既存検証との整合

- 2019年全国年間外来患者延数483562467人、2020年436713058人、差-46849409人。既存年次監査ファイルを参照。

- 2021〜2024年の47都道府県合計と全国値は各年一致。2020年については未照合。

- 合計対象は47都道府県のみ。指定都市・特別区・中核市の再掲を加算しない。病院種類の総数を使う。

- 2019年PDFのページ画像照合・年次定義同等性・政策因果効果は未確定。

## Sider Scholar補助文献

- BMC Research Notes (2023-05-04), DOI https://doi.org/10.1186/s13104-023-06336-9。NDB請求データによる2020対2019人口当たり外来受診数-9.98%を抄録確認。病院報告との直接の同一指標比較には使用しない。

- https://openalex.org/W3137806580 と https://openalex.org/W4404501785 は書誌候補。本文未検証。

## 受入判定と次の工程

SOURCE_FOUND / CATALOG_RECONFIRMED / ORIGINAL_CSV_BYTES_HOLD / 2020_PREFECTURE_SUM_HOLD / LONGITUDINAL_SEMANTICS_HOLD / NO_CAUSAL_INFERENCE。

CSV取得後にバイトSHA256を保存し、文字コード・脚注・総数列・47都道府県行を検証して全国436713058人と照合する。原数値を推定しない。