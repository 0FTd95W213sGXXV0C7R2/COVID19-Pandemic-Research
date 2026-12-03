# H02 2017–2019年度公式CSV再照合・API到達範囲判定

記録日時：2026/12/03 19:58:47 JST（日本時間）

## 検証結果

JPSRE v19 の `search_official_files` で各年度「地域保健・健康増進事業報告」から厚生労働省「地域保健編・第１章総括編」の「保健所及び市区町村が実施した精神保健福祉相談等の被指導実人員－延人員」を特定した。各年度、e-Stat getDataCatalog は `STATUS=0`、ヒット9件中9件取得、`pageAudit.complete=true`。**CSV原本の中身・脚注を取得したという意味ではない**。

|年度|表番号|datasetId|resourceId|statInfId|公開日（カタログ値）|公式CSV|
|---|---:|---|---|---|---|---|
|2017|16|`000001225443`|`000008402256`|`000031806411`|2019-03-13|[e-Stat原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000031806411&fileKind=1)|
|2018|16|`000001250085`|`000008655179`|`000031963399`|2020-07-16|[e-Stat原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000031963399&fileKind=1)|
|2019|16|`000001276517`|`000008951578`|`000032100847`|2021-06-29|[e-Stat原CSV](https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000032100847&fileKind=1)|

## プロビナンス（JPSRE API応答）

- 2017年度：取得 2026-12-03T19:58:02.318+09:00、カタログAPI応答 SHA-256 `07e98a33f75c604f9b1da0b930c88462c5896fcbeed68772d6dcd56b5e4e0b07`、原CSVバイナリSHA-256は未取得。
- 2018年度：取得 2026-12-03T19:58:23.018+09:00、カタログAPI応答 SHA-256 `9198e5f1f6dfda97e8f1d7fd2b62b60d8f6b6e945aefe071c0c87cc1c1a07df3`、原CSVバイナリSHA-256は未取得。
- 2019年度：取得 2026-12-03T19:58:12.085+09:00、カタログAPI応答 SHA-256 `22b834c6090fdbc0bbe867bb0a152204f369072dfa9dc96447a8a3b654b46a94`、原CSVバイナリSHA-256は未取得。

## 検索ルートの実施状況と問題の切り分け

- e-Stat `search_statistics({searchWord:"精神保健福祉相談等",limit:"100"})` を実行。該当総数106件、初回100件の `pageAudit.complete=false (duplicate_or_invalid_key)`。検索結果には同一統計表IDの全国/都道府県表示重複を含み、2017〜2019年度の目的のDB表IDを確定できなかった。2ページ目（101–106件）は `prior_pages_required` と報告された。上流 `STATUS=0` はページ監査の完了を意味しない。初回応答SHA-256 `be093dc83c8acf3778181a62ea83f03b717041fda1d8c103b9e8d36f64c88a9e`、JST 2026-12-03T19:57:19.224+09:00。
- 年度名を組み合わせた長い `search_statistics` キーワードは2017/18年度について `no_matching_data`（`upstreamStatus=1`）であり、**統計不存在の証明ではない**。
- 原CSVを公式リンクからWeb取得する試行は3件ともアクセス失敗。原本の実データ、CSVのレコード件数、脚注、ファイルサイズ、バイナリSHA-256を確認していない。原本のリンク切れとは判定しない。
- 前回の2020/2021年度 `statsDataId=0004027959/0004045104` 全国66セルは引き続き STAGED、2021年度表18への番号変更も維持する。

## 研究上の受入ゲート

1. 2017〜2019年度はカタログ所在＝**VERIFIED**、原CSV内容＝**UNRECEIVED**、全国統計実数＝**0件 newly accepted**。
2. 2017〜2019年度を2020/21年度の数値に接続するのは**HOLD**。表番号一致だけではコード、脚注、実人員・延人員の解釈や、報告体制の同等性は担保されない。
3. 進めるためには原CSVの実体を入手し、文字コード、カラム、全脚注、対象年度、全国値の一致、合計/再掲の包含関係、政府による改訂履歴を検証する。e-StatでDBが公開されていない年度に、根拠なく架空の`statsDataId`を割り当てない。

## 研究方法に関する関連文献

Sider Scholar `get_open_access_work` で書誌を再確認：Duden GS, Gersdorf S, Stengler K (2022), *Global impact of the COVID-19 pandemic on mental health services: A systematic review*, [OpenAlex W4292466921](https://openalex.org/W4292466921), [全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9392550/)。本レビューは、行政統計の特定・年度間の定義の一致を証明するものではない。日本の時系列比較・政策因果性は未受入れ。

**進捗**：2017〜2019公式カタログID・URL・公開日が二重確認された。**追加の数値セルは0件**。研究の時系列比較 HOLD 継続。
