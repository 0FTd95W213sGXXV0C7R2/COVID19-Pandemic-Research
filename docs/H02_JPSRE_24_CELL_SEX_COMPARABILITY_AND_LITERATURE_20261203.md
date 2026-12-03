# H02：2017–2024年自殺死亡数・男女別24セルの全件照合と統計定義監査

記録日時（日本時間）：**2026年12月3日18:59 JST**。対象研究：『日本におけるCOVID-19パンデミックに伴う倫理的課題の実証的検討』。

## 直接取得と完全性
- JPSRE v19 `get_statistics` から e-Stat 人口動態統計・確定数・表 **0003411699** の死因簡単分類 **20200 自殺**、年齢 **00100 総数**、性別 **00100 総数/00110 男/00120 女**、2017–2024年を再取得。
- JST取得時刻 **2026-12-03T18:58:08.048+09:00**。API STATUS=0。TOTAL_NUMBER=24、FROM_NUMBER=1、TO_NUMBER=24、pageAudit.complete=true、rows=24。
- **JPSRE API応答（原本ファイルではない）** SHA-256：`bbe29f39f7e2e87366bae2beb3b92a228b6ae4a2dfa29aae79ee7b4a960f8377`。
- 元統計表：[e-Stat dbview sid=0003411699](https://www.e-stat.go.jp/dbview?sid=0003411699)。
- 8年×男女総数・男・女＝24セルを性別コードも保持してCSV化。男女合計＝年次総数は8/8年一致。これは独立した外部ソース照合を意味せず同一統計内の算術整合。

## 警察庁・人口動態統計の男女別比較
- 警察庁の年次確定24値は既存の原データ監査CSV `data/curated/public_source_transcriptions/h02_npa_suicide_annual_final_2017_2024_24_published_cells_20261203.csv` をそのまま使用。典拠は同CSVに記録した厚生労働省掲載警察庁確定値の公表PDF https://www.mhlw.go.jp/content/11907000/001536781.pdf 。本回PDF原本のバイトSHAは再取得していない。
- 下表の差は **人口動態−警察庁**、単位人。警察庁統計と人口動態統計は対象人口、集計する死亡の時点・定義等に差があり、差分を漏れ人数・超過自殺数・COVID-19施策効果とみなしてはならない。厚労省定義：https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/hukushi_kaigo/seikatsuhogo/jisatsu/toukeinosyurui.html

| 年 | 人口動態男 | 警察庁男 | 男差 | 人口動態女 | 警察庁女 | 女差 | 総数差 |
|---|---:|---:|---:|---:|---:|---:|---:|
|2017|14336|14826|-490|6132|6495|-363|-853|
|2018|13851|14290|-439|6180|6550|-370|-809|
|2019|13668|14078|-410|5757|6091|-334|-744|
|2020|13588|14055|-467|6655|7026|-371|-838|
|2021|13508|13939|-431|6783|7068|-285|-716|
|2022|14362|14746|-384|6890|7135|-245|-629|
|2023|14388|14862|-474|6649|6975|-326|-800|
|2024|13354|13801|-447|6254|6519|-265|-712|

全ての年で総数差＝男女差の和（8/8年）。直接の数値比較は**別系列の記述的照合**であり、比較可能なリスク人口やカバー率を前提とした推論ではない。
2019→2020年の人口動態統計では、女性 **+898人**、男性 **-80人**。これは人数の年差であり、人口調整率でも政策の因果効果でもない。

取得CSV：[e-Stat 24セル](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/staging/H02_JPSRE_VITAL_SUICIDE_2017_2024_ALL_SEX_24_CELLS_20261203.csv)｜[異系列24セル比較](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/h02/H02_VITAL_VS_NPA_2017_2024_SEX_STRATIFIED_24_CELL_AUDIT_20261203.csv)。旧2024年追加監査は維持：[2024年追加](H02_JPSRE_2024_VITAL_SUICIDE_ADDITION_AND_8_YEAR_POLICE_COMPARISON_20261203.md)。

## Sider Scholarの文献照合
2026年12月3日（JST）、Sider Scholar/OpenAlexでCOVID-19・日本・男女別自殺研究の候補**10件**を取得。うち以下はPubMed原書誌・抄録を直接照合した文献：
- Nomura S et al. *Trends in suicide in Japan by gender during the COVID-19 pandemic, up to September 2020*. *Psychiatry Research* 2021. DOI: https://doi.org/10.1016/j.psychres.2020.113622 。**警察庁の月次自殺統計**を用いた準ポアソン回帰で、2020年7–9月の女性の超過自殺と男性での非検出を報告。警察庁と人口動態統計の混用を正当化する論文ではない。
- Matsumoto R et al. *Determining What Changed Japanese Suicide Mortality in 2020 Using Governmental Database*. *J Clin Med* 2021. DOI: https://doi.org/10.3390/jcm10215199 。政府データを用いた性別・地域等の変化検討（前回確認）。
他の候補は題名・検索メタデータだけで手法と数字の採否を決めない。**DOIを推測して採用しない。** 検索や自殺統計の差だけから政策の原因を断定しない。

## 現時点の受入と保留
- **受入**：2017–2024年の人口動態自殺死亡数24/24セル、8/8年の男女・総数内部整合；別系列（警察庁24セル）との性別差24/24セルの計算と記録。
- **HOLD**：人口動態原Excel/PDF原本SHA、警察庁原本バイトSHA再検証、H01分母114セル、統計定義統一によるプール、年齢調整・死亡率・因果効果推定。
- API応答SHAを原ファイルのSHAと呼ばない。都道府県・年齢階級等の詳細分母を未検証の状態で新規死亡率を算出しない。
