# H01 参考表1原本取得経路の再検証と解析ゲート（追加監査）

- 監査記録日：**2026-12-03 JST**
- 状態：**ORIGINAL-XLS-NOT-ACQUIRED / exact person cells newly accepted 0/114 / HOLD**
- 対象研究：『日本におけるCOVID-19パンデミックに伴う倫理的課題の実証的検討』
- 本監査の範囲：e-Statファイル目録全件検査、直接ダウンロード試験、公開ページ照合、利用可能な統計単位と既存ステージングの峻別、学術書誌再照合。原Excelを読んだ・SHAを計算したとは主張しない。

## I. 公式資料の同定

JPSRE v19 `search_official_files({searchWord:"年齢（各歳），男女別人口の計算表",limit:"100"})` を直接実行。e-Stat getDataCatalogの検索件数33、取得33（`pageAudit.complete=true`, upstream STATUS=0）。

- JPSRE取得：**2026-12-03T18:47:43.650+09:00**
- API応答SHA-256：`d162043786750647284ebc24746c38fbb52edb5ea3f6f6f8094c22f86fb2b75e`（**原ExcelのSHAではない**）
- 目的資料のresource id：`000009053177`
- `statInfId=000032166852`
- タイトル：**参考表1 年齢（各歳），男女別人口の計算表―総人口，日本人人口**
- e-Statカタログ形式：`XLS_REP`
- カタログ公表日・最終修正日：**2022-02-03**
- 原本の公式直リンク：https://www.e-stat.go.jp/stat-search/file-download?&statInfId=000032166852&fileKind=4
- Web上の該当ファイル情報ページ：https://www.e-stat.go.jp/stat-search/files?stat_infid=000032166852
- 総務省統計局の補間補正の手法・提供説明：https://www.stat.go.jp/data/jinsui/2-6.html
- 総務省統計局の年次/補間補正の公表履歴：https://www.stat.go.jp/data/jinsui/2.html

総務省統計局は2015・2020年国勢調査を基準に間の推計人口を補間補正したと説明している。この説明は対象系列の妥当性の根拠であるが、**参考表1の個々のセルが人単位整数か、千人丸め値かは証明しない**。

## II. ダウンロード経路の検証結果

- `web.open`でe-Statの直接ダウンロードURLへ到達できず（ツールのInternal Error）。
- 独立したPython `requests.get` による公式URLのHTTPS取得は `NameResolutionError`（DNS名前解決失敗）により実行不能。**HTTPステータスやレスポンス本体は得られなかった**。
- 既存のWeb検索と統計局HTMLは取得可能。公式メタデータの存在は確認済。
- **ファイルのバイト列、シート名、年/男女/年齢別セル、数値書式、元ファイルSHA-256、実人数精度、API系列との版の一致はすべて未検証**。
- 本監査は取得経路の環境依存障害を確認したもの。リンク失効・原本不存在・アクセス規制が原因とは決めつけない。

## III. APIステージングの扱い（前回結果の再確認）

- `0004021107`の男性306+女性306=**612セル**を2026-12-03にJPSREで取得・GitHubへ保存済。
- 2017–2019年×男女2×（全年齢総数+0〜99歳+100歳以上=102コード）であり、**単位は全件「千人」**。
- ステージングCSV：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/staging/H01_JPSRE_INTERCENSAL_JAPANESE_POP_2017_2019_BY_SEX_SINGLE_AGE_THOUSANDS_20261203.csv
- API原値が例 `482` `@unit=千人` のとき、実際の人口が**厳密に482000人**であったとは断定できない。原値×1000を「正確な人数」に変換したと主張する処理は禁止。
- 丸めが通常の最近接千人なら、1セルの理論的丸め誤差は最大約500人。複数各歳セルを合算した際の最悪誤差は個数×約500人となる（**条件付き算術的感度上限、公式の丸め方式/原本精度の確認ではない**）。
- 標準化死亡率の分子・分母を結合するには、同一定義の日本人人口、性・年齢帯・年、対象地域、10月1日ストックと年中曝露の差、標準人口・年齢区分の整合を別途確認する必要がある。

## IV. Scholar検証

- Sider ScholarのPubMed `pubmed_work_info` により下記論文の書誌・抄録を検証した（2026-12-03 JST）。
- Wolf NG, Morgan C, Flanigan JS. *Age-Standardized Mortality Rates in the Caribbean: One Source, Three Different Interpretations*. Journal of Global Oncology. 2018. DOI: https://doi.org/10.1200/JGO.18.00010
- 公開本文：https://pmc.ncbi.nlm.nih.gov/articles/PMC6223506/
- 抄録上、標準人口を揃えることが異なる出典の年齢調整死亡率比較に重大であるとの指摘。**日本の補間補正人口の単位・原Excelの精度を立証する研究ではない**。このターンで全文中の個別主張は監査していない。
- Scholarの広義検索 `age standardized mortality rates population denominator rounding sensitivity` は関連性の低い結果を多数含むため、検索ヒットを直接の方法論的根拠として追加採用しない。

## V. 原本受入ゲート（次段階）

1. e-Stat ID `000032166852` 直リンクから**実際のExcelバイト列**を取得（ブラウザ操作等の別経路を含む）。代替アップロード経路ならURL/取得元を保持。
2. ファイルサイズ、MIME/マジック、**原ファイルSHA-256**、取得日時JSTを証拠化。API応答ハッシュと混同しない。
3. ワークシートの原文・注記・単位と2017–19/日本人/男女/19年齢区分の対応を検証。**集計表内の整数が何人単位か**を直接確認する。
4. API `0004021107` /既存612セルとの照合は、同一版・同一地域・同一時点・同一階級に揃えて行う。
5. 人単位の114分母セルが原本に存在しない場合は、**欠損として原因を記録**し、「千人単位の再現可能な解析（事前に感度分析と丸め幅を定義）」の設計を別途審査する。整数単位は偽装しない。
6. このゲートを通過するまでH01の正確な年齢調整死亡率および政策因果分析への投入はHOLD。別ドメインの調査作業を停止する理由にはしない。

## 本監査の追加実績
- ファイルカタログ33/33を正常取得し、原本resourceを一意に確認。
- WebとPython双方でURLを試し、原本バイト列未取得という障害を実証。
- 統計局2022年の補間補正公式説明と発表履歴を確認。
- Scholarは方法論的適用範囲を限定。
- **114セルの新規人単位採用数：0**。原Excel SHA-256：**不明**。
