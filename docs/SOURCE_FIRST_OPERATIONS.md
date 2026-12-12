# 分析前の統合処理

対象ブランチは `research/acquisition-qa-r142`。Actions の
「Source-first integrated pre-analysis pipeline」を使用する。
Actions に手動起動が表示される場合は対象ブランチを指定し、通常実行では
`inject_failure` を無効にする。対象ブランチの最新の作業ツリーから、
`data/requests/run_r340.txt` を更新してプッシュする方法でも起動できる。

```bash
git switch research/acquisition-qa-r142
git pull --ff-only origin research/acquisition-qa-r142
TZ=Asia/Tokyo date -Iseconds > data/requests/run_r340.txt
git add data/requests/run_r340.txt
git commit -m 'Run integrated pre-analysis checks'
git push origin HEAD:research/acquisition-qa-r142
```

起動時に最新コミットを取得する。原本と取得証跡が存在し、その完全性が一致すれば
保存済み原本を使う。設定済み資料の取得・独立照合・候補抽出を実行し、
原本と監査成果物を先にプッシュする。取得・抽出のチェックポイントを検証した後、
証拠の比較、主台帳の行SHA照合、QA条件台帳、正式採用ゲートを実行する。
リモート側の更新でプッシュできない場合はエラーとし、Actionsの復旧用アーティファクトを参照する。
その場合は最新HEADから再起動する。強制プッシュは行わない。

- [稼働記録](../management/SOURCE_FIRST_STATUS.md)
- [取得・抽出のバッチ記録](../data/audits/source_first/batch.json)
- [109項目・763条件の証拠確認](../data/audits/source_first/r366_condition_matrix.json)
- [未確定出典候補](../data/audits/source_first/r368_acquisition_candidates.json)
- [正式採用ゲート](../data/audits/source_first/adoption_gate.json)

技術判定は各アダプタの検証範囲に限定する。HTMLは用語・リンク、PDFはページ数と
指定語句、スキャン相当のOCR試験は同一OCRエンジンの二解像度で指定語句を比較する。
XLSの独立読取は非空の型付き値が対象。APIの既存ラッパーは原HTTPバイトの照合と区別する。
保存バイトが一致していても、研究範囲・粒度・定義・訂正の根拠が不足する場合はHOLDを維持する。

JPSREの認証済み取得証跡・分割転送の検証は実行できる。Actionsからのライブ認証・取得は
接続権限と実機実証が残る。出典候補からの自動確定、改訂の意味の評価、承認者の真正性確認は
保留中。正式採用や研究分析へ進む処理は起動対象外。

## R381のQAと再開

研究QAの更新候補は取得チェックポイントの固定版を読み、原本と出力のSHA-256を検証する。
全範囲の照合を審査した根拠を登録する場合、`data/requests/source_first_full_reviews.json` で
ジョブIDから審査記録の固定GitHub URLとSHA-256へ対応付ける。審査記録は取得チェックポイントの
祖先コミットに保存し、項目ID・ジョブID・要求範囲SHA・原本SHA・出力SHAを結び付ける。
期間、地域、対象集団、分類、単位、定義、版の要求値と検証値、および要求座標と検証座標の
完全一致を確認する。公式URL、取得時刻、独立照合、台帳未確定欄も検査する。
この登録は審査を行う作業の代替ではない。正式採用は別の承認ゲートで扱う。

取得途中の原本は一時ファイルに分離する。原本SHAと取得証跡の書き込み後に正式パスへ移し、
この間に終了した場合は次回起動で検証済みの一時ファイルを再利用する。
TCP応答が途中で切れた場合は部分バイトを原本にせず再試行する。
回帰試験では隔離したディレクトリとローカルTCPサーバーを使用する。
`--inject-failure` は取得チェックポイントのGitHub読み戻し直後に終了する追加試験。

`orchestration.json` の `final_readback` には、先に検証した最終成果物のコミットと件数を記録する。
結果を含む受領記録は続くコミットで保存・読み戻す。外部依存の保留は `semantic_holds` に記録する。

## R383の全範囲照合と別ランナー再開

C05-4の所得対象年と指標数は研究台帳から読み、独立の仕様書で指標分類と原表見出しを対応付ける。
公式カタログ、e-Stat詳細ページ、公開機関、原本配布リンク、取得証跡を照合する。
原本・抽出出力・既存正規化データのSHAと、座標別の一致・不一致・欠落・余剰・判定不能を保存する。
算定方法をまたぐ比較条件が未確定のため、数値と原典記号の照合結果は項目QAと区別する。

別ランナー試験は data/requests/run_r340.txt に r383-runner-loss を指定して起動する。
取得ワーカーはリモートチェックポイントを読み戻した後、強制終了する。後続ジョブは同じ実行IDの
別の ubuntu-latest ランナーを使い、GitHubから同じファイル群を検証して判定工程を再開する。
試験では先行ジョブの失敗が意図された結果となる。通常の起動操作では試験モードを有効にしない。
