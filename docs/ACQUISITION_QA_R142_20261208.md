# 研究データ取得品質保証 第142回報告

2026年12月8日（JST）。提出期限は2026年12月15日。

主台帳109行・18列・ID重複0。登録された合格12件は第141回のIDと一致し、97件はHOLD。第142回の新規合格は0件。正式研究採用HOLDと実証分析STOPPEDを継続した。今回の編集対象はA02-1の1行。

[主台帳](../data/metadata/PRIORITY_RESEARCH_ACQUISITION_REGISTER_20261207.csv) · [全109項目の不足条件一覧](../data/audits/REGISTER_GAPS_R142_20261208.json) · [第141回照合](../data/audits/REGISTER_RECONCILIATION_R141_20261208.json)

## 指定7条件と未解決事項

1. 主台帳全列の確定。該当しない場合は明示する。
2. 取得範囲の確定。
3. 粒度の確定。
4. 公式原典URLの確認。
5. 取得日の確認。
6. GitHub証拠リンクの確認。
7. GitHub保存データの読戻し確認。

[既存の条件](../data/audits/P01_SEVEN_CONDITION_QA_20261208.json)を使用した。空欄または「不明」のある行は97件、公式URL欄にHTTPS URLがない行は13件、取得日欄で年を検出できない行は65件。複数の条件に該当する行がある。残りの判定には項目別の根拠が必要。判定JSONの `PRIOR_PASS_RECORDED` は既存の合格記録、`EVIDENCE_REVIEW_REQUIRED` は証拠の確認が必要な条件を表す。12件の原典の再監査は未実施。

## A02-1 外来患者数及び延数

| 年 | 取得経路 | 記録 |
|---|---|---|
| 2017〜2020 | JPSRE v20のe-Statカタログで特定。月別4件をJPSRE所有者アーカイブに保存し、公式配信バイト列とSHA-256を照合 | 月別原本4件、年次照合原本4件 |
| 2021〜2023 | JPSRE v20のe-Stat公式API | 3表117セル、全ページ・メタデータ・注記を保存 |
| 2024 | 既存の取得記録を再利用 | 総数13セル |

全国の病院総数は月次96と年計8。精神科病院・一般病院の内訳182セルを含め、保存系列は286セル。数値の欠損・重複・負値・月次合計と年計の不一致は0件。別の公式表・保存済み年次取得記録との年計照合は16件一致。2018年の広島県1施設の7〜8月、2020年の熊本県1施設の6〜7月には、豪雨による報告の制約が原典に記載されている。

実患者数の定義と原典、2017〜2018年の地域年次、既存2019〜2020年G4監査との統合、別系列による全月次値の独立照合、遡及改訂の全履歴が未解決。A02-1の取得品質保証はHOLD。

[項目別監査](../data/audits/A02_1_MONTHLY_QA_R142_20261208.json) · [全国系列CSV](../data/curated/public_source_transcriptions/A02_1_NATIONAL_OUTPATIENT_VISITS_R142_20261208.csv) · [公式原本一覧](../data/audits/A02_1_R142_SOURCES.json)

## 再実行

リポジトリのルートでPython 3.10以降を使用する。XLSXの構造確認には `openpyxl`、PDFのテキスト抽出には `pdftotext` を使用する。今回のA02-1はCSVと保存済みAPI JSONで再現できる。

```bash
mkdir -p work
python scripts/research_management/acquisition_qa.py --report work/register-gaps.json \
  --sources data/audits/A02_1_R142_SOURCES.json --archive data/raw/estat/a02_1_r142
python scripts/research_management/audit_a02_1_monthly.py \
  --report work/a02-1-qa.json --series work/a02-1-series.csv
```

取得は最大2並列。同一URLをまとめ、チェックポイント・SHA-256・カタログ改訂日が一致する原本を再利用する。`--refresh` で改訂を再確認でき、バイト列が変わった場合は旧原本と来歴を保持する。一時HTTPエラーやタイムアウトは再試行する。長い `Retry-After` が返った場合は該当件をHOLDとする。

今回のJPSREカタログ検索には統計コード `00450023`、語句「外来患者延数」、調査年の単年指定を使用した。API3表の取得結果は保存済み応答から再現する。残る項目には公式表との対応付けと、変数ごとの定義・座標を使う照合の実装が必要。
