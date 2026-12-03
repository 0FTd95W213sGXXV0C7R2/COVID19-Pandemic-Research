# H01｜JPSRE e-Stat 補間補正日本人人口612セル（千人単位・解析禁止ステージング）

記録日: 2026-12-03 JST。データ取得時刻は下記のJPSRE provenanceを参照。

## 一次資料と選択条件
- e-Stat統計表ID: `0004021107`（人口推計・2015～2020年国勢調査間の補間補正人口、年齢各歳・男女）
- 公式統計表: https://www.e-stat.go.jp/dbview?sid=0004021107
- JPSRE v19 API: getStatsData (statsDataId=0004021107, cdCat02=002 日本人人口, cdCat01=002 男 / 003 女, cdTime=2017,2018,2019, limit=500)
- 2017～2019年10月1日人口、男性306・女性306の計612公表セル。
- 内訳: 3年×男女2区分×102年齢コード（年齢総数1、0～99歳100、100歳以上1）=612。全612組キー相異・各年男女102コード検査済。
- **単位は全セル `千人`（e-Stat原メタデータ `@unit=千人`）**。生の表示数値をそのまま保存し、**1000倍していない**。これらは「人」単位の正確な人口ではない。
- 本ファイルは**HOLD / STAGING ONLY**。正確な人単位分母の114セルを新規受入したという意味ではない。
- 年齢階級別独自集計、年齢調整死亡率、超過死亡モデル、政策効果分析は実施しない。

## API取得証跡
- male: `306` 行、2026-12-03T18:45:31.925+09:00、API応答SHA-256 `332c53d74f304a6c35d43d9344644de6bf7bd6b745d4063962f36ee337955432`（原Excelのハッシュではない）
- female: `306` 行、2026-12-03T18:45:33.836+09:00、API応答SHA-256 `974bbf2ba62b107873e9eea66b1cc52e84020471d42f26a5ce3a089e67a729aa`（原Excelのハッシュではない）
- 2つの応答とも上流 `STATUS=0` かつ `pageAudit.complete=true`。全選択結果を各1ページで取得。
- ステージングCSV: [data/staging/H01_JPSRE_INTERCENSAL_JAPANESE_POP_2017_2019_BY_SEX_SINGLE_AGE_THOUSANDS_20261203.csv](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/staging/H01_JPSRE_INTERCENSAL_JAPANESE_POP_2017_2019_BY_SEX_SINGLE_AGE_THOUSANDS_20261203.csv)
- 先行した同表のメタデータ応答SHA-256 `94a6e799f583b4e83ceaa2306a28056bf7fcf75e6982dde6ac4f892f03849d03`（2026-12-03T18:44:20.636+09:00）
- API表の公表時点: 2024-09-30; API結果の更新日: **2026-12-01**。2022-02-03公表参考表1（XLS_REP）と**異なる版の可能性**を残し、同一原本とみなさない。

## 残存の受入条件
- e-Stat参考表1 `statInfId=000032166852` の原Excel実体、セル単位、整数精度、SHA-256が未受領・未検証。
- 本CSVの年齢総数（`01000`）は0～100+細分との重複値につき、後続の合計対象に含めない。
- 「千人単位」の値を人単位実数に復元できない。また10月1日人口ストックを年間person-yearsと同一視しない。
- 現時点の **人単位114セル受入=0/114（今回取得による増加なし）**。
- 総務省統計局の補間補正説明：https://www.stat.go.jp/data/jinsui/2-6.html

## 文献照合
- Sider Scholar / PubMedで Wolf N.G., Morgan C., Flanigan J.S., *Age-Standardized Mortality Rates in the Caribbean: One Source, Three Different Interpretations*（2018, DOI:10.1200/JGO.18.00010）abstractを取得。標準人口の違いが組織間の年齢調整死亡率比較を妨げるという研究であり、日本の対象人口の人単位精度を保証するものではない。
- 原著全文：https://pmc.ncbi.nlm.nih.gov/articles/PMC6223506/ （本文未精査）
