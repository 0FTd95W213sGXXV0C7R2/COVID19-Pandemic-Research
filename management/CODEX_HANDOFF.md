# Codex 開発引き継ぎ・修正依頼台帳

記録日時: 2026-12-15T08:48:19.324+09:00

## 担当分離
ユーザー指示により、以後のJPSREコード修正・テスト・配備はCodexへ引き継ぐ。ChatGPTは研究管理基準に従ったHOLD項目の解消、既存原本の独立照合、証拠保存に専念する。開発障害は本台帳に追記し、研究作業を止めない。Codexへの実行依頼自体は別途行う。

## 優先修正 X01-5 / Issue #61 / Draft PR #62
- [Issue #61](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/61)
- [PR #62](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/pull/62)
- PR head: cef566b984d260db40d74ba9962af3f2fd64168bb6c8acc0bcb766195dbdad0b
- [研究監査記録](../data/audits/CHATGPT_X01_5_JPSRE_READONLY_ORIGINAL_SEPARATION_20261215.json)
- 既存ジョブの原本メタデータ・チャンク読戻しを取得機能から分離済み。Node 22.24.0で35/35合格、QA Preview dpl_7VrfW4vctbKJEEeceTk8zqWzBDRv READY。ただし模擬OAuth・ストレージ試験のみ。
- Previewには所有者ジョブ設定および原本転送フラグがない。安全な分離環境で実OAuth、所有者分離、原本転送、取得禁止を検証する。秘密情報を表示・複製せず、本番データをPreviewへ無断移動しない。
- 最新ベースとの差分・回帰を確認し、既存ジョブの保存済みFetch応答本文を所有者認証付きで読み戻せるようにする。欠損・改変・他所有者・不正認証はfail closed。再取得による歴史原本の代替禁止。
- 対象ジョブ: 4279dcccc578ac982d61c0d02d1b065f8ae1074fc5d8eb048dedd4325ab609f8、page 1、期待SHA-256: 0b6bc7ea7f92875ed5dba145327821c42b0df815f042b2d0d43bdb02c1b66798。
- 取得当時の日時、資格情報を除いたURL、バイト長、SHA、ジョブ・ページ対応を確認。歴史的証拠がない場合はUNKNOWNとする。新規取得時の来歴保存も検討。
- 受入条件: 最終コミットのテスト、実認証の検証、原本全チャンクの独立SHA、公開ツールスキーマ確認、既存機能の回帰、配備IDとJSTの記録。研究S-PASSは開発成功だけで付与しない。
- 本番変更前に既存の配備・並行作業を確認し、安全な切替とロールバックを確保する。

## 完了報告
Codexは変更ファイル、コミット、試験結果、配備ID、残課題、記録日時(JST)を本台帳に追記する。未確認事項をPASSとしない。


### 2026-12-15 08:57:42 JST／研究原本取得経路の障害（Codex検討用）
- NCCHD公式PDF、SAGE、PMCはJPSRE許可ホスト外。監査： [NCCHD](../data/audits/CHATGPT_H02_3_NCCHD_REPORT_VERSION_HOST_GATE_20261215.json)、[SAGE/PMC](../data/audits/CHATGPT_A03_14_TABLE2_ALL_PATIENTS_ORIGINAL_GATE_20261215.json)。安全な公式原本取得・所有者認証読戻し経路の検討を依頼候補とする。無条件の許可リスト解除は禁止。実装・配備・Codex実行依頼は未実施。

### 2026-12-15 09:00:47 JST／X01-5 原本読戻しの分離と実機検証状況

- [Draft PR #62](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/pull/62) の head は `776679f20b1164c5720ee380e84b96ac0371cfbb5203f6e2d37477b4605be82f`。ベースは `d6a9e428fb70efc9c12c1ee7ecda42ed0e2705df6f25939ec89bb445ff415508`。今回の変更は `api/mcp-v20.mjs` と `test/v20-stat-oauth.test.mjs`。
- `JPSRE_V20_STAT_ORIGINAL_ONLY=1` で、所有者認証付き原本メタデータとチャンクの2ツールに公開と呼び出しを制限。統計ジョブの起動と汎用e-Stat取得を遮断する。原本転送フラグがなければ読戻しも拒否する。
- Node 22.24.0で対象回帰36/36合格。署名済みテスト用OAuthと分離ストレージで、他所有者・未認証の拒否、公開スキーマ、取得なし、チャンクと復元全文の独立SHA-256を確認。実OAuthの原本検証とは別の結果。GitHub Actionsの当該実行はステップ開始前に終了。
- 全体回帰（Node 22.24.0、CP932マップ生成済み）は最終コミットで 757 件中 725 件合格、26 件失敗、6 件スキップ。ベースは 751 件中 719 件合格、26 件失敗、6 件スキップ。失敗したテスト名はベースと全件一致。
- 最終コミットのPreview `dpl_2JJJG2o7sPrWZ5TpGRFhiapEaRVE` は2026-12-15 08:57:25 JSTにREADY。未認証のアクセスはVercelで401。本番は既存配備 `dpl_FjoLTMZtxh82TV51Gc3LLbvSe2MQ`。
- 本番の所有者認証付き既存ジョブ照会は `COMPLETE`、rev. 2、1ページ、47行（対象47/47）。page 1の報告SHA-256は引き継ぎ記載値と一致。保存原本のバイト長、独立SHA-256、取得時点のURLと日時はUNKNOWN。e-Stat再取得は0件。
- 実OAuthでのリリース判定は保留。公開済み本番コネクタに原本読戻しツールがなく、Previewには所有者ジョブ用ストレージおよび原本転送の設定がない。分離環境で実認証、取得禁止、保存原本全チャンクの照合が必要。X01-5の研究判定はHOLD。

### 2026-12-15T09:03:35.673+09:00／JPSRE Issue #63：保存・復旧台帳障害（重複実行なし）
- [Issue #63](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/63) と [PROBLEMS.md](PROBLEMS.md) の既報 `RECOVERY_LEDGER_UNAVAILABLE → ORIGINAL_MISSING` を参照。HTTP成功は原本保存成功ではない。復旧試行は既に1回で非再試行。担当の実装・実行開始は未確認。
- Codex側の受入候補：同一の保存障害を隔離環境で検証し、所有者認証済み・実バイトが残る場合のみ修復。欠落・他所有者・ストレージ一時障害を区別し、SHAや再取得から歴史原本を作り直さない。現件は本番再取得せず、配備・権限変更なし。研究作業は影響のない原典監査を継続。


### 2026-12-15T09:11:46.769+09:00／H01-2 2020年公式CSV CP932解析の本番制限（Codex確認候補・研究QAは迂回解消）
- JPSRE v20 `download_official_file` でe-Statの2020年保管統計表・死亡第8表 `statInfId=000032119489` を所有者原本領域へ保存・SHA/来歴読み戻し済み（2026-12-15T09:00:05.497+09:00、307,199B、SHA-256 `3088e828ee8162e5ae399a2f09b3e911e2cb54c55a51f7396e7615bb59f813b1`）。`inspect_official_file` は `cp932`・8,213行・14列と診断。
- `parse_official_csv({originalSha256:"3088e828ee8162e5ae399a2f09b3e911e2cb54c55a51f7396e7615bb59f813b1",encoding:"utf-8",delimiter:","})` は `PARTITION_PARSER_REJECTED/INVALID_ENCODING`（正常な拒否）。同じ原本を`encoding:"cp932"`とした解析は`ARCHIVE_DEADLINE_EXCEEDED`で拒否（原因未確認、タイムアウト/制限か不具合かは未分類）。復旧・再取得の繰り返しはしていない。
- 研究側は保存済みオリジナルを認証チャンク2件で組み立てGitHubへ移し、Python stdlib `csv.reader(... encoding="cp932")`で独立検証した。原本SHA一致、[611原文セル](../data/audits/CHATGPT_H01_2_2020_OFFICIAL_CSV_611_CELL_ORIGINAL_QA_20261215.json)＋[39原文セル・13地域集計](../data/audits/CHATGPT_H01_2_2020_OFFICIAL_CSV_39_NONPREF_MONTHLY_GEO_QA_20261215.json)が合格。**研究上の取得・独立照合は完了しているため、同一原本の再取得は不要**。
- 実装修正はCodex担当。隔離テストで正常なCP932 307KB/8213レコードで完遂するか、時間上限の適切な分割/再開/失敗分類を確認し、所有者分離・原本バイトSHA・無料枠と回帰を維持する。本番配備・JPSRE修正・正式109項目認定は今回実施していない。


### 2026-12-15 09:27 JST A05-13 独立照合残件
[監査](../data/audits/CHATGPT_A05_13_EXISTING_DEBUG_CELL_CROSSCHECK_20261215.json)：20/20重点一致、無作為標本0/178。Codex作業候補：既存XLSXをopenpyxl data_onlyで読み、F/G/L/M/R/S×9:55を直接XML抽出JSONと全282照合、ふりがな除外、取得JST確認。再取得不要。S判定は限定範囲のみ、研究要求の人員勤務時間不足を保持。実行未依頼・未確認。

### 2026-12-15 09:31:07 JST／A05-13 全セル独立照合
- 既存XLSXをopenpyxlの `data_only=True` で読み、2024-03-27時点の47都道府県の即応・確保病床数282/282セルが直接XML抽出と一致（数値108、原文記号174）。原本SHA一致。ヘッダーと地域表示からふりがなを除外。[照合証拠](../data/audits/CODEX_A05_13_OPENPYXL_ALL_282_CELL_QA_20261215.json)
- 取得バッチ記録は2026-11-19 15:13:29 JST。ファイル単体の取得時刻はUNKNOWN。病床数の照合はPASS。人員・勤務時間を含む研究要求はHOLD。

### 2026-12-15 09:34:17 JST／Issue #63・H01-2・公式原本経路の検証
- [Draft PR #64](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/pull/64) の head は `35c9358d9c3520cb7df6ae257428c01813b9f4ea1d3b4bbab07b8f45049f2534`。変更は `lib/v20-acquisition-recovery.mjs`、`api/mcp-v20.mjs`、回帰テスト2本。対象18/18合格（回帰17、署名付きテストOAuth 1）。
- **Issue #63** は台帳確認不能を隔離環境で再現。所有者の既存バイトを長さ・SHA-256で確認してから台帳を補修する。欠落は `ORIGINAL_MISSING`、読み取り一時障害は `OBJECT_READ_FAILED`。他所有者の署名済み認証でも修復は拒否。既報PDFの本番再取得・再修復は0件で、研究原本はHOLD。
- **H01-2** は既存307,199B、SHA-256 `3088e828ee8162e5ae399a2f09b3e911e2cb54c55a51f7396e7615bb59f813b1` を隔離環境の所有者アーカイブでCP932解析。8,213レコード、114,982セル、17パーティション。生成3回・検証3回で完遂し、直接解析と分割解析のマニフェストSHA-256が一致（`890c55065af5d5a0bd6e508ace7404ac35258da5ce122b24b9d3a011b76479d6`）。UTF-8指定は拒否、他所有者は読取不可、再取得0件。25秒の予算を維持し、超過段階と、利用可能な場合は既存の再開可能な `submit_batch_job` を診断に表示する。過去の本番超過段階は未確認。
- 修正コミットのPreview `dpl_G4vKNQgky1yEA39YsbRRB4xUC7ZB` は2026-12-15 09:33:52 JSTにREADY。未認証アクセスはVercelで401。保存障害の実OAuthによるPreview再現には独立した保存先と認証設定が必要。本番配備・権限と研究認定数に変更なし。
- **NCCHD** は既報URLの公式PDFを直接応答で確認（33ページ、10,339,822B、SHA-256 `d09ad6a746578164ecbe28a62641a3bf19b9ff1759a327e85462d13e66716a6b`）。JPSREレジストリ上は事前相談が必要。承認時に既登録の単一URLだけを有効にし、所有者アーカイブの保存・読戻しで受け入れる構成を確認した。現行の許可設定と研究判定を維持。
- **SAGE／PMC** はPDF URLを確認。SAGEはHTTP 403のHTML、PMCは同一ホストの確定PDFパスへリダイレクト後にHTTP 200のダウンロード待機HTML。PDF実バイトは未確認。双方のホストは現行の許可設定を維持し、A03-14はHOLD。

### 2026-12-15T10:31:43.496+09:00／JPSRE #66：所有者アーカイブの転送拒否（既存取得物のみを受入対象とする）
- [Issue #66](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/issues/66)：2020年12月人口動態速報関連の既存43,595 B XLSXは所有者による原本検証・解析を終えた後、セル読出しと原本転送が `ARCHIVE_EGRESS_DENIED`。8,391 Bの別CSVでは保存段で別途同じ拒否が既報。両者を同一根因と断定しない。再取得・再修復は行わない。
- Codex側の保護済み受入：既存XLSXの同一IDのみを使い、認証・所有者分離を維持して許可された小分けの原本転送と独立SHAを検証。拒否時は解析成功と原本取得成功を分離。原因・枠・権限・ロールバックを確認するまで本番変更なし。研究HOLDに変更なし。
