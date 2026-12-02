# P02：Figshare公開原データv1とv2の完全バイト・全セル差分監査

**実行・保存日時（日本時間）：2026-12-02T15:51:28+09:00**

## 決定的な版管理検証

- [Watanabe・Yabu（2021）原著Data Availability](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0252468)の明示的引用は**Figshare v1**。
- GitHubの従来の監査用原Excel（data/behavior/raw/covid19_japan.xlsx）は提供元から改めて取得した**Figshare v2の全バイトと完全一致**。v1の全バイトとは一致しない。
- 公開元の[公式API v1](https://api.figshare.com/v2/articles/14658618/versions/1)/[公式API v2](https://api.figshare.com/v2/articles/14658618/versions/2)が記載したMD5とサイズをダウンロード実体で再検証。
- これまでのGitHub文書の「Figshare v1原Excel」という注記のうち当該研究リポジトリ内原Excelを指す箇所は**訂正が必要**。原本ファイルを勝手にv1へ上書きせず、両版の識別を再監査してから研究での採用版を確定する。

| 項目 | 公式v1 | 公式v2 |
|---|---|---|
| ファイルID | 28140714 | 28166295 |
| バイト数 | 730634 | 731879 |
| MD5 | `b174a38f68f17f329814a79a2bfbaab9` | `3d748da9f7ae0fa67402ac38aa96246d` |
| SHA-256 | `c8b42f38e07f3943897207d01395c9548112300958da49f3821be306815d44b5` | `d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61` |
| GitHub原Excelとの全バイト一致 | いいえ | はい |

## 20列・全行差分監査（政策アウトカム解析ではない）

- 共通日付×都道府県キー：8225組。v1のみ：0組、v2のみ：0組。
- 共通する列：17。片方のみの列：v1=['infec', 'infec_total', 'volantary']、v2=['infections', 'infectons_total', 'stayhome']。
- v1/v2で同名17列における異なる原表セル：0セル、何らかの差異がある原表行：0行。
- **改名された3列の対応値も全8,225行で検証済み**。20の論理対応列で全セル一致＝はい。

### 原著政策・学校の原列10項目のv1/v2差異セル数

| 原表列 | v1/v2が異なる日付×県セル |
|---|---:|
| emerg_start | 0 |
| emerg_end | 0 |
| close_start | 0 |
| close_starta | 0 |
| close_end | 0 |
| emerg_start1 | 0 |
| emerg_start2 | 0 |
| emerg_end1 | 0 |
| emerg_end2 | 0 |
| emerg_end3 | 0 |

### v1からv2で改名された3列（列名が異なるため同名共通17列とは別に照合）

| v1原列 | v2原列 | 共通キーでの値の差異セル数 |
|---|---|---:|
| volantary | stayhome | 0 |
| infec | infections | 0 |
| infec_total | infectons_total | 0 |

### その他の差異がある原列

| 原列 | v1/v2が異なるセル |
|---|---:|

### 京都府の比較（公開原列を修正しない）

| 対象 | v1の初回1 | v2の初回1 |
|---|---|---|
| emerg_end | 2020-05-15 | 2020-05-15 |
| close_end | 2020-06-01 | 2020-06-01 |

- 京都府emerg_endの2020-05-14～22の各日付の両版原値および他県との差異は[全監査JSON](../data/metadata/p02/p02_figshare_version1_vs_version2_cell_provenance_20261202.json)を参照。
- [京都府2020-05-21知事会見](https://www.pref.kyoto.jp/koho/kaiken/200521.html)と原著§4.3.2が示す正式解除日、および版ごとのemerg_endの原値を混同しない。

## 保留・停止条件

- 原著Fig.5は全47県×日付の図であり、日付一覧表や著者のレプリケーションコードは今回の公開情報から**未確定**。全47個別図像の一致宣言禁止。
- 原論文の引用版（v1）と、従来監査の手元ファイル（v2）を別々に記録。どちらかの版の値を無断で置換・補間しない。
- 著者コードブックとv1/v2修正意図の説明がない限り、政策意味論・差分の原因解釈・研究用採否は保留。
- ファイル再配布0、原Excel編集0、P01/P02結合0、統計解析0、因果推定0。

- [機械可読差分全件数と代表30行JSON](../data/metadata/p02/p02_figshare_version1_vs_version2_cell_provenance_20261202.json)
