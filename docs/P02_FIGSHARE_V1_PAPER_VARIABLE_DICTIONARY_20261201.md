# P02：Figshare v1原本20列の原著対応・定義ゲート

記録日時（日本時間）：2026-12-01T12:25:23+09:00

原本：`data/behavior/raw/covid19_japan.xlsx`（変更なし）。2026-12-01取得・SHA256独立照合済み。8,225行＝47都道府県×175日、20列。今回の作業は**原著文献の方法・回帰変数と元Excel列の対応に関する定義監査**であり統計分析ではない。

## 一次論文による確認
Watanabe & Yabu (2021), *Japan's voluntary lockdown*, PLOS ONE 16(6): e0252468 https://doi.org/10.1371/journal.pone.0252468 ; フルテキスト https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/

### stayhomeの定義：原著§4.1
- DoCoMo Mobile Spatial Statisticsの500m×500mメッシュ人口を利用。夜間0–5時、昼間9–17時の人口から住宅地メッシュを判定（原著の判定閾値0.8、0.7/0.9による頑健性確認）。
- 住宅地メッシュの夜間人口−昼間人口を「外出人数」に用い、県内で集計。
- **2020-01-06～01-31の通常時外出人数**を基準とする変化率に `−1` を乗じる。したがってプラス値は通常より外出が少ないことを示す。これは割合/変化率の概念であり、Google Mobility住宅地の「滞在時間」と一致しない。
- 参考：原著にある東京2020-04-26の外出抑制は基準からの減少として記述される。原著の推定係数（8.5%）はこの元の観測値とは異なる。

### 観測とモデル用変数を分離
- §4.2：著者はJAG Japan公開の感染者数を使用、先行7日の移動平均を参照、モデルには `arcsinh` 変換が導入される。ただし **Excelの`infections`、`infectons_total`列がどの変換段階にあるかは未確認**。
- §4.3：School Closureは各県の実施期間、School Closure Announcementは政府の全国への公表日後を示す別概念。北海道は当初の学校閉鎖扱いが異なる。
- §4.3：State of Emergencyの県別実施ダミーと、4月7日・4月16日の宣言発表／5月14日・5月21日・5月25日の解除発表が与える全国情報効果ダミーは**別概念**。元Excelの`emerg_start1`等への正確な番号対応を根拠なしに確定しない。
- Table 1注：Rain dummyは雨が降ったかの0/1、Weekend/Holiday dummyは週末・祝日に1と定義。しかし**原Excelの`rain`列は数値の1.5などもあり、論文のRain dummyとは一致しない可能性**がある。`mobilephones`も原著で回帰の重みに用いる2020年1月のスマホ加入者数との形式的一致は追加確認が必要。
- `infectons_total`は元原本にある綴りのまま保全し、機械的なリネームを行わない。

## 監査結果
20列すべてを「原著による確認済」「候補」「未確定」に分け、`data/metadata/p02/p02_figshare_v1_field_definition_register_20261201.csv`へ登録した。**独自の意味付けに使えない列は未確定**とする。
定義が確定していない列（感染関連処理、発表ダミー番号、rain、mobilephones等）について、事前に分析・他データとの結合を行わない。
原本のハッシュ・取得来歴：`data/metadata/p02/p02_figshare_v1_original_archive_20261201.json`。
研究の正式採用と分析開始は保留。行政機関への照会は行わない。

一次資料：https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/ §4.1–4.3, Table 1 footnote。
