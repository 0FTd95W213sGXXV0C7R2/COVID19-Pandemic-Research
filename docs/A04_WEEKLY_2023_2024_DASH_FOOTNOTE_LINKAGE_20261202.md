# A04 2023年10月〜2024年3月・原ダッシュと当日脚注の範囲対応

記録日時（日本時間）: 2026-12-02T13:49:55.003682+09:00

- Excel原本・SHA-256確認: 26件
- 15病床関連列の原ダッシュ: 11455セル
- 同日原文の「医療機関との調整中」脚注に合う候補: 320セル
- 同日脚注の根拠がない/適用範囲不明: 11135セル
- 複数脚注で曖昧: 0セル

2023年10月のみ、明示された県・病床区分・列で脚注への**候補リンク**を作成。理由を確定した数ではない。 11月以降に10月脚注を転用しない。

## 一次資料
- https://www.mhlw.go.jp/stf/seisakunitsuite/newpage_00023.html
- https://www.mhlw.go.jp/content/001178676.pdf
- https://www.mhlw.go.jp/content/001164508.pdf
- https://www.mhlw.go.jp/content/001238243.pdf

## 保存先
- data/metadata/a04/weekly_2023_2024_dash_footnote_linkage_20261202.csv
- data/metadata/a04/weekly_2023_2024_dash_footnote_linkage_20261202.json

全て原表記「－」のままで、欠測ゼロ変換・補間・集計・推測は一切しない。
**期間横断比較可能性 HOLD / 解析許可 false**
