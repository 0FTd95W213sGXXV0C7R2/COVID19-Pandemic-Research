# H02｜e-Stat社会・人口統計体系と警察庁自殺統計：2017–2023系列差監査

記録日：**2026-12-03 JST**。対象：日本におけるCOVID-19パンデミックに伴う倫理的課題の実証的検討（H02）。**原因説明や政策効果推定を行わない。**

## 直接取得した一次統計
JPSRE v19 `get_statistics`にて e-Stat 社会・人口統計体系「都道府県データ 基礎データ／I 健康・医療」統計表 `statsDataId=0000010109` を実取得。
- 絞り込み：全国 `cdArea=00000`、2017–2024各年、分類 `I9108,I910801,I910802,I910803,I9109`、最大200件。
- 取得時刻 **2026-12-03T18:52:28.385+09:00**、API応答SHA-256 `f1eac22cfd41eae44d9c95f2ed56962dcd26ee67a6160a5c25f2971b65934b51`（**元統計Excel/PDFのハッシュではない**）。
- 上流STATUS=0、`pageAudit.complete=true`、TOTAL_NUMBER=21、実取得21件、キー重複0。
- 実際の収録：`I9108` 自殺者数・7年×1、`I910803` 自殺率（人口10万対）・7年×1、`I9109` 65歳以上自殺者数・7年×1。**2017–2023の3指標のみ**。今回の検索対象だった男性`I910801`・女性`I910802`及び2024年の5指標は**このAPI応答には含まれなかった**。欠測を0と扱わない。
- e-Stat目録：https://www.e-stat.go.jp/stat-search/database?query=自殺者数
- JPSREメタデータ `get_metadata` のI9108・I9109 `@unit=人`、I910803 `@unit=‐`。率の人口10万対は指標名から認識できるが`@unit`自体は人数単位を示していない。
- 生値保存先：`data/staging/H02_JPSRE_SOCIAL_STATS_SUICIDE_NATIONAL_2017_2023_21_CELLS_20261203.csv`。**警察庁確定値のcuratedファイルには混入しない**。

## 警察庁の既存監査系列との差（同じ値を意味しない）
既存の監査済CSV `data/curated/public_source_transcriptions/h02_npa_suicide_annual_final_2017_2024_24_published_cells_20261203.csv`と年別に同一表で比較し、差を計算。ただし指標定義が違うので**矛盾や転記誤りを示すものではない**。

| 年 | 社会統計 I9108（人）| 警察庁年次確定値（人）| 差（人） |
|---|---:|---:|---:|
| 2017 | 20468 | 21321 | -853 |
| 2018 | 20031 | 20840 | -809 |
| 2019 | 19425 | 20169 | -744 |
| 2020 | 20243 | 21081 | -838 |
| 2021 | 20291 | 21007 | -716 |
| 2022 | 21252 | 21881 | -629 |
| 2023 | 21037 | 21837 | -800 |

- 比較CSV：`data/metadata/h02/H02_SUICIDE_SOCIAL_VS_NPA_2017_2023_DEFINITION_DIFFERENCE_20261203.csv`
- 2023年のI9108=`21037`は**独立の直接取得**：JPSRE `get_statistics(statsDataId=0003411700,cdCat01=00100,cdCat02=00100,cdCat03=20200,cdTime=2023000000)` で「人口動態統計確定数／下巻 死因簡単分類 20200 自殺」の**2023年21,037人**と完全一致した（1/1件、STATUS=0、取得2026-12-03T18:51:47.025+09:00、応答SHA `e18de5a38f87a846d8bd6130aaa0cb349d0bb7ed14bb16048088a035b4e9d64b`）。
- これは2023年**値の一致**の確認であり、他の全年次I9108が同じ改訂版・同じ元データという証明ではない。
- e-Stat確定数表：https://www.e-stat.go.jp/dbview?sid=0003411700

## 定義根拠、文献
厚生労働省「[自殺統計（警察庁）と人口動態統計（厚労省）の違い](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/hukushi_kaigo/seikatsuhogo/jisatsu/toukeinosyurui.html)」は、警察庁系列は日本国内の日本人・外国人、人口動態統計系列は日本国内の日本人のみ等の相違を明示。死因判定・集計時点も異なり、単純な時系列の結合不可。

Sider Scholar（PubMed）で Eguchi et al. (2021) 「Suicide by gender and 10-year age groups during the COVID-19 pandemic vs previous five years in Japan: An analysis of national vital statistics.」 DOI: https://doi.org/10.1016/j.psychres.2021.114173 の抄録を再取得（2026-12-03 JST）。同研究の死亡票由来の日次観測は、警察庁確定値とは異なる被説明変数として管理する。抄録にない効果量は創作しない。

## 受入状態
- 新規データ**21セル**：JPSRE/e-Statから取得、stagingに記録。比較値**7年組**：差を機械的に計算、独立系列のまま保持。
- 全国2024年はJPSRE `0000010109`の対象抽出応答に存在せず、元の警察庁2024確定数20,320人をこの統計系列へ補填しない。
- 特定政策効果、政策因果、年間自殺率再計算、欠測補完、H01全死因死亡数との結合は行っていない。
- 次のゲート：I9108の元データ・改訂履歴の厳密同定、年齢・性別分類の収録状況、国籍差の検討。図表で両系列を混合・接合しない。
