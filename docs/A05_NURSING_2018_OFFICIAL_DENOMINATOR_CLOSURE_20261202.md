# A05 2018年就業看護職・人口10万人対分母の一次資料照合

記録日時（日本時間）: 2026-12-02 13:33 JST以降（本実行の正確な秒数は未取得）
範囲: 2018年、全国及び47都道府県、就業保健師・助産師・看護師・准看護師、人口10万人対公表率
状態: **2018年公表率再現性 VERIFIED / 年度横断比較と新しい解析 HOLD**

## 重要な新しい一次資料
- 厚生労働省「平成30年衛生行政報告例（就業医療関係者）の概況」利用上の注意(5): 人口10万対比率は総務省統計局「人口推計（平成30年10月1日現在）」を使用。
  https://www.mhlw.go.jp/toukei/saikin/hw/eisei/18/dl/gaiyo.pdf
- **同概況17頁「参考2 人口10万対比率の算出に用いた人口」** は、全国+47都道府県の実際の計算用人口を **単位「人」** で直接公表（値は1,000人の倍数）。
  https://www.mhlw.go.jp/toukei/saikin/hw/eisei/18/dl/sanko2.pdf
- 総務省統計局「人口推計（2018年10月1日）」第2表の総人口（単位：千人）は上記と対応。
  https://www.stat.go.jp/data/jinsui/2018np/pdf/tables.pdf
- 厚労省の2018年就業看護職公表表
  https://www.mhlw.go.jp/toukei/saikin/hw/eisei/18/dl/kekka1.pdf

## 原セル照合と計算
GitHub保存済み `data/metadata/a05/population2018_official_candidate.csv` を分母に使用（48地域の2018-10-01総人口、千人単位）、`data/metadata/a05/workforce_independent_regenerated.csv` の2018年看護4職種の実人数（count）と公表率（rate）を組にして再確認。外部の統計分析・回帰・年度間補間なし。

再現式: `published_rate = ROUND_HALF_UP(count * 100000 / (population_thousands * 1000), 1 decimal)`。

GitHub保存候補の48地域×4職種=**192公表率について小数第1位の再計算結果が192/192一致、0不一致**。浮動小数点の簡易照合と整数演算による四捨五入の両方で一致を確認。最大の丸め前公表率との差は約0.049862（1桁丸め許容誤差0.05未満）。再現スクリプトは `scripts/a05_nursing2018_official_denominator_qa.py`。

## 従来監査の読み替え
旧 `nursing_population_compatibility_audit.json` の2018年141/192不整合は**別の人口候補系列との照合結果**であり、公式算出分母の不整合を示さない。旧データは上書き・削除せず版の差として保持する。

旧 `population2018_official_source_discrepancy.json` は48/48地域での「丸め区間の互換性」だけを報告しているが、今回厚労省の参考2が**分母値を直接掲示**していることを追加確認した。したがって「厳密な未公表人数を推定した」わけではない。公表済み分母（人単位で表章された値）と公表率の**厳密な再現**という限定的な結論。

## QAと利用許可ゲート
- **2018年看護職の公表人口10万対率の再現可能性: VERIFIED**。独自の分母への置換は不要。
- **2018年以外への外挿、年次間の母集団・定義・人口推計の版の同値性: HOLD**。人年単位で調査対象と分母の地域・時点が同じか、別途確定。
- 2024年看護職全表の最新訂正状況: HOLD。既存8セルの訂正済照合は保持。
- A04週次の様式9種類とG-MIS母集団の変化: HOLD。
- 統計解析: **未実施**、許可状態 **false**。

## 再現用ファイル
- [Python QAスクリプト](../scripts/a05_nursing2018_official_denominator_qa.py)（GitHub Actions等で実行すると2018年の192原率を再検証し、SHA256を含むJSONを生成）
- [保存済み2018年公式人口候補](../data/metadata/a05/population2018_official_candidate.csv)
- [看護4職種の保存済み独立再生成データ](../data/metadata/a05/workforce_independent_regenerated.csv)
- [旧人口候補の互換性監査](../data/metadata/a05/nursing_population_compatibility_audit.json)

重要: 今回GitHubには再現コード・一次資料を明示した監査文書を保存。GitHub ActionsでのPython実行成功または生成JSONの本番保存は、この文書作成時点では未確認。
