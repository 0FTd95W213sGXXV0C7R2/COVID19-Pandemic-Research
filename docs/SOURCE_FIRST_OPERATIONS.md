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
