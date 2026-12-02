# P02：人流・行動・遵守指標の取得状況と利用条件（公開資料のみ）

記録日時（日本時間）：2026-12-01T12:16:07+09:00

## GitHubの既存成果物棚卸し
`main` のリポジトリ全2048パスを確認したところ、P02関連として確認できたファイルは次の5つ。
1. `docs/audits/P02_MOBILITY_SOURCE_DEFINITIONS.md`（既存の指標定義）
2. `data/metadata/p02_p03_primary_studies_screening_20261129.csv`（一次研究の候補）
3. `data/metadata/figshare_voluntary_lockdown_storage.md`（Figshare v1の元ファイル名、SHA256、外部保管記録）
4. `data/metadata/p01_p02_archive_storage.md`（旧アーカイブ一時保管記録）
5. `scripts/acquire_figshare_voluntary_lockdown.py`（取得用コード）
**GitHubにP02の独立した人流原本CSV/XLSX本体は検出できなかった。** ファイル名/パスによる調査であり、各アーカイブZIP内や外部Driveの内容を再検証したことにはならない。

## 出典・研究指標の定義
- Watanabe & Yabu (2021) `Japan’s voluntary lockdown`: https://doi.org/10.1371/journal.pone.0252468 。著者は基地局人口情報から外出抑制に相当する指標を47都道府県について構築した。分析期間は2020-01-06～2020-06-28。公表研究に記載される効果推定値は**一次観測の人流データとは別**として保管する。
- データ：https://figshare.com/articles/dataset/Japan_s_Voluntary_Lockdown/14658618 。掲載ページに **CC BY 4.0** の表示があり、v1とv2の両版が存在する。論文が引用するのは `10.6084/m9.figshare.14658618.v1`。**最新版v2に勝手に置換しない**。
- 既存記録ではFigshare v1のファイル名 `covid19_japan.xlsx`、SHA256 `d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61`、731879 bytes、Driveへのアップロード受理済み。ただし外部Driveから独立した再ダウンロード・バイナリハッシュの検証は実施していない。
- Google Mobility公式：https://www.google.com/covid19/mobility/ 。2022-10-15で更新終了、過去資料の公開は継続。ダウンロード/利用には **Google Terms of Service** が適用される。
- Google Mobility定義：https://www.google.com/covid19/mobility/data_documentation.html 。参加者は位置情報履歴を有効にしていた人の一部であり、地域横断比較・欠測と0の混同に注意。
- Googleの住宅地 `residential` は自宅滞在時間の変化であり、Watanabe・Yabuの基地局指標（外出抑制）と同一視しない。
- 元研究の年齢別関連研究：https://doi.org/10.1007/s42973-021-00077-9 。同じ原データ供給元を共有しうるため、独立再現性の証拠に直ちに数えない。

## 再配布・原資料取得の品質ゲート
- **Google Mobilityの生データはGitHubへ追加しない**。利用規約・転載可否を精査するまで出典リンクのみ保全。
- Figshare v1は著者が示す原版を優先。外部保管された原データの実際の内容は今回未検証。原本を勝手にv2へ更新しない。
- 県別データとOxCGRTの全国政策コードを機械的に1対1でリンクしない。政策適用と遵守/行動との関係を断定しない。
- 人流、移動、外出、在宅時間、在宅勤務、接触、政策遵守は別変数として定義し、データが欠落している項目を人流で代理しない。
- 行政への照会を行わない。統計分析/効果推定はユーザーの明示許可まで停止。

## 今回の成果と次工程
- 6つの候補について原典・原版・公表粒度・再配布規則・実際の保存状況を区分した。
- 結果CSV：`data/metadata/p02/p02_source_and_rights_inventory_20261201.csv`。**新規の人流原データ取得は行っていない**。
- 次は公開データの具体的な日・月単位の入手可能性、既存外部アーカイブのバイナリ検証、Google利用規約の著作権判断、国交省の国内交通系列の定義確認を進める。
- 最上位計画 `docs/RESEARCH_DATA_ACQUISITION_EXPANDED_PLAN_20261129.md` のP02、P03に従う。

## 先行記録
- `docs/audits/P02_MOBILITY_SOURCE_DEFINITIONS.md`
- `data/metadata/figshare_voluntary_lockdown_storage.md`
- `data/metadata/p01_p02_archive_storage.md`
- `data/metadata/p02_p03_primary_studies_screening_20261129.csv`

---

## 2026-12-01追補：Figshare原本はGitHubで保全済み（日本時間：2026-12-01T12:21:48+09:00）

上記の元の棚卸し時点で未保存と記したWatanabe・YabuのFigshare v1の原本は、**その後再取得・ハッシュ検証してGitHub本体へ保全した**。上記歴史的な記述を現行状態として扱わない。

- 原本：`data/behavior/raw/covid19_japan.xlsx`（731,879バイト、SHA256 `d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61`）。
- 保存された原版： https://doi.org/10.6084/m9.figshare.14658618.v1 （論文が参照するv1）。
- 原本ファイルのGitHub保存：GitHub Actions https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46567528808 （成功）。
- 47都道府県×2020-01-06～2020-06-28の175暦日＝8,225行、20列。重複した都道府県日組合せ0、行列・日付・元IDの整合性の検証成功。
- 全件の監査記録：`data/metadata/p02/p02_figshare_v1_schema_integrity_20261201.json`、`docs/P02_FIGSHARE_V1_SOURCE_SCHEMA_CHECK_20261201.md`。
- 構造監査Actions：https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/46567869706 （成功）。
- 外部Driveの以前のコピーの独立ハッシュは未確認のまま。GitHub保存原本の品質ゲートは別に記録済み。
- 原著が使用する各政策ダミーの意味・符号、`stayhome`の定義と対象母集団についての意味論的監査が残っている。**原本に新しい列や補間・推定値は加えていない。正式採用は保留。**

別の年齢別論文の著者公開元は https://doi.org/10.6084/m9.figshare.14658753.v1 と特定できた。先行研究のDoCoMoデータとの重複は未確定であり、相互に独立した追試と主張しない。

Google Mobilityは引き続き出典リンク・定義のみ。利用条件上、元データを本GitHubへ再配布しない。

出典： https://doi.org/10.1371/journal.pone.0252468 、https://link.springer.com/article/10.1007/s42973-021-00077-9 、https://www.google.com/covid19/mobility/

---

## 2026-12-02訂正・追補（JST 2026-12-02T16:05:29+09:00）

歴史的記載でGitHub保管`covid19_japan.xlsx`を「Figshare v1」と記したのは版の誤同定。再取得・公式MD5＋SHA256および20列×8,225行を照合した結果、GitHub原Excelと全バイト一致する公式版はv2。論文が明記する版はv1で、値は3列改名後全セル一致。正本：[版監査](P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md)。さらに[文科省47県×8学校種再開状況監査](docs/P02_47_PREFECTURE_MEXT_20200601_SCHOOL_REOPEN_DEFINITION_20261202.md)で著者`close_end`と通常全面学校再開率が同一定義でないことを確認。誤記した旧版記録は削除せず訂正履歴で上書き解釈する。原Excelの改変は禁止、P01/P02結合や統計解析は禁止。
