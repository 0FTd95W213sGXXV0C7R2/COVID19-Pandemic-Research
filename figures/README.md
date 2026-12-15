# 論文用グラフ管理ページ

更新日（JST）：2026-12-16

## 正式掲載図

現在、正式QA PASS・分析許可・仮説適合性をすべて確認した掲載図は未登録です。HOLDの図はここに掲載しません。

## 生成・採用基準

[正式図表選定方針](../management/FIGURE_SELECTION_POLICY_20261215.md) / [正式分析方法論](../management/METHODOLOGY_V1_2_FINAL_20261215.md)

- 強い関連：BH-q < 0.05 かつ |標準化係数| >= 0.50。
- 実質同等性：HAC 90% CI が (-0.30, +0.30) に完全に含まれること。有意な小さい関連を無関連に分類しない。
- 重要な感度分析：方向・大きさの変化を研究上の重要性に基づき確認。
- 正式QA PASS、分析許可、事前指定の仮説・検定群、感度分析の確認を必須とする。
- PNG 400dpi・ベクターPDF。全検定と選定記録を保存。

## 探索用の既存図（論文採用不可）

以下は旧9組の探索的スクリーニングの生成物であり、現在の正式掲載基準を満たしたことを意味しません。旧分類の再検証が必要です。

[旧選定マニフェスト](selected_results/figure_selection_manifest.json) · [全検定表](selected_results/all_tested_pairs.csv) · [感度分析](selected_results/trend_seasonality_sensitivity.csv)

<details>
<summary>既存探索図を表示（HOLD）</summary>

### 学校閉鎖日数 × 実質賃金指数
![探索図](selected_results/school_code3_days__real_wage_index.png)

[PDF](selected_results/school_code3_days__real_wage_index.pdf)

### 学校閉鎖日数 × 失業率
![探索図](selected_results/school_code3_days__unemployment_rate_pct.png)

[PDF](selected_results/school_code3_days__unemployment_rate_pct.pdf)

### 外出制限日数 × 実質賃金指数
![探索図](selected_results/stayhome_code1_days__real_wage_index.png)

[PDF](selected_results/stayhome_code1_days__real_wage_index.pdf)

### 政策厳格度 × 実質賃金指数
![探索図](selected_results/stringency_mean__real_wage_index.png)

[PDF](selected_results/stringency_mean__real_wage_index.pdf)

</details>

## 最新確定入力37組

[実行監査](../data/analysis_results/methodology_v12_confirmed/EXECUTION_AUDIT_20261216.md) · [確定入力](../data/analysis_confirmed/README.md)

全37組は探索分析専用HOLD。既存の回帰結果には正式選定に必要な標準化HAC 90% CI・事前定義検定群等の不足があるため、正式図を新規生成しない。

今後、正式採用判定と図表選定を同じ記録で管理し、採用済み図のみ正式掲載欄へ追加する。
