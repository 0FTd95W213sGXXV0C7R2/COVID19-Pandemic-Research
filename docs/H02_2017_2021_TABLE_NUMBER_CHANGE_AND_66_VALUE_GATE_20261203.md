# H02 精神保健福祉相談等（2017–2021年度）表番号変更・出典接続監査

記録日時：2026/12/03 19:29:01 JST（日本時間）

## 確定した資料構造

JPSRE v19の e-Stat getDataCatalog を年度別に実行。各年度の「地域保健編・第1章総括編」から同一名称の相談等に関するCSVを1件ずつ特定。**2017〜2020年度は表16、2021年度は表18**。2020/2021年度は同じ名前のCSVとDBが併存するため、件数の2重計上を禁止する。表番号単独では年度をまたいだ同定ができない。正式CSVはいずれも fileKind=1。

|年度|表番号|e-Stat datasetId|CSV resourceId|公式URL|DB tableId|
|---|---:|---|---|---|---|
|2017|16|`000001225443`|`000008402256`|[原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000031806411&fileKind=1)|未特定|
|2018|16|`000001250085`|`000008655179`|[原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000031963399&fileKind=1)|未特定|
|2019|16|`000001276517`|`000008951578`|[原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000032100847&fileKind=1)|未特定|
|2020|16|`000001290477`|`000009100090`|[原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000032184436&fileKind=1)|0004027959|
|2021|18|`000001406934`|`000010075584`|[原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000040037903&fileKind=1)|0004045104|

[５年度原CSV台帳（JST日時・API応答SHA付き）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/h02/H02_TABLE16_18_OFFICIAL_CSV_CATALOG_2017_2021_20261203.csv)。

## 全国値の実取得・コード辞書監査

2020年度は e-Stat表`0004027959`、2021年度は`0004045104`から、全国`area=00000`の各 **33セルを完全取得（合計66セル）**。2020年度の33セルは既存記録と同じ系列を再収集したもので、新たな独立セルの追加は2021年度33件。

- 2020年度：取得2026-12-03T19:28:58.365+09:00、metadata response SHA-256 `788fc7b87983ba05d86d54a76f3ef643e8c6fd8d9b204aa8b4503f4465d27653`、data response SHA-256 `9ef10c9b08f22fc6bbabf69ce863d1c55ea921d87e3c9b7fd50d2f6c65dc683c`。
- 2021年度：取得2026-12-03T19:29:00.694+09:00、metadata response SHA-256 `d1fc42d27022c8eb02cacef663f6e074c2ba0776f741fa242aae1a015cdadb0a`、data response SHA-256 `9ea2acac21586b16a36e299ca67bd2e5974ac53278058a7590ecdb5afe026a1e`。
- 2020/2021年度の33カテゴリ複合キー（tab/cat01/cat02）対照：片側だけ存在するキー 0 件。cat02カテゴリ名差分 0 件。値単位「人」。
- [両年度全国原値66セル・カテゴリ名称・API応答SHA付CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/staging/H02_NATIONAL_MENTAL_HEALTH_2020_2021_66_JPSRE_VALUES_20261203.csv)。

- `900|100` 被指導実人員・相談、デイ・ケア、訪問指導: 2020年度=387930、2021年度=382846（人）。
- `900|110` 被指導実人員・（再掲）相談: 2020年度=293171、2021年度=298618（人）。
- `180|110` 被指導延人員・（再掲）相談: 2020年度=825450、2021年度=841204（人）。
- `180|260` 被指導延人員・（再掲）相談_（再掲）自殺関連: 2020年度=26070、2021年度=25118（人）。

## 方法上の境界・保留事項

「被指導**実**人員」と「被指導**延**人員」は別概念。再掲カテゴリーには包含関係があるため、33行を単純合計して全国の人数として扱わない。表題・分類コードの一致は**原CSVと脚注の同一性や年度間比較可能性を証明しない**。2017〜2019年度の原CSV実データおよび脚注、2020〜2021年度CSV原本のバイナリと脚注、事業の実施体制・報告率の変化は未監査。2017〜2021の率・増減率・因果推論は HOLD。

各年度カタログAPIの保存可能なプロビナンス：
- 2017: 2026-12-03T19:28:40.269+09:00; API応答SHA-256 `7d098aa8258746d99f23de648053206a6af6d82e0888b11dee9a7d74546f4b00`; CSV原本バイナリSHAは**未取得**。
- 2018: 2026-12-03T19:28:44.594+09:00; API応答SHA-256 `175ae0556fc251c9a15f547878dd10e3ddc3a9d59318f39c62d6471354d74128`; CSV原本バイナリSHAは**未取得**。
- 2019: 2026-12-03T19:28:47.779+09:00; API応答SHA-256 `2f245f759d452a186be0b4015c7a3877788f99f35521aaca32b2c3ed1e649ea7`; CSV原本バイナリSHAは**未取得**。
- 2020: 2026-12-03T19:28:51.984+09:00; API応答SHA-256 `0627f7855d8fc94220c5c129160d03fe9001cc6d492328e9ab68d8378bf49034`; CSV原本バイナリSHAは**未取得**。
- 2021: 2026-12-03T19:28:56.365+09:00; API応答SHA-256 `e8c58f2c9c9a7281a2226e194d4d4ffe2706758dc89a8c03439d9b69b3f028af`; CSV原本バイナリSHAは**未取得**。

## 関連方法論文献

Sider Scholar: Duden G. S., Gersdorf S., Stengler K. (2022), *Global impact of the COVID-19 pandemic on mental health services: A systematic review*, [OpenAlex W4292466921](https://openalex.org/W4292466921), [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC9392550/)。国際的なサービス提供への影響を論じる候補であり、e-Stat日本年報の区分を直接立証するものではない。全文の独立検証・批判的評価は未完了。

**受入ゲート**: 2020/21全国APIの原値66件＝STAGED（コード・単位は照合済み）、2017–19原CSVセル＝UNRECEIVED、年度間比較＝HOLD、COVID政策との因果的解釈＝HOLD。
