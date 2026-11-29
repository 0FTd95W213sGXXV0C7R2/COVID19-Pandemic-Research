# 全国月次病院報告・第1次分析対象
記録日時：2026/11/29 19:12:10 JST
入力blob d752dbbe9176d54bc7c20814115c4d5798df01fa。既存統合監査に依拠し原表再取得なし。national_total、hospital_type=all、bed_type=all、is_relisted=False、month>0、7指標を抽出。
結果：672行、96月×7指標、月・指標重複0、数値欠測0、品質フラグ28行。登録後全文一致確認。出力 data/processed/mhlw/hospital_report/integrated_v1/national_monthly_core_2017_2024.csv、blob 09e39adbed2be9396a83d953f6d8b85289b9e540。
全患者対象。非COVID患者限定ではない。平均在院日数は別扱い。災害フラグ保持。基準2017–19年は候補、比較分析未実施。条件付き採用。出典 https://www.e-stat.go.jp/statistics/00450023 。原表照合は既存統合監査に依拠し今回独立再実施なし。
