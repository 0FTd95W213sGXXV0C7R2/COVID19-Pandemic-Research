# 研究状況共通管理ページ

更新日時（JST）：2026-12-08T22:11:29.200+09:00

対象ブランチ：`research/acquisition-qa-r142`。研究計画の最上位規程は[ルートREADME](../README.md)。

| No. | 管理領域 | 正式ページ |
|---|---|---|
| 1 | 研究運用規程 | [POLICY.md](POLICY.md) |
| 2 | Dotとの問題共有・修正報告 | [PROBLEMS.md](PROBLEMS.md) |
| 3 | 全体進捗管理 | [PROGRESS.md](PROGRESS.md) |
| 4 | リポジトリ内リンク集 | [LINKS.md](LINKS.md) |
| 5 | 引き継ぎ日誌 | [HANDOFF.md](HANDOFF.md) |
| 6 | その他・予備 | [MISC.md](MISC.md) |
| 7 | Dot独立品質監査・逐次報告 | [DOT_AUDIT.md](DOT_AUDIT.md) |

開始時は最新HEADと1・2・3・5・7を確認する。研究チャットは問題を2へ登録し、Dotは同じIDへ修正・検証報告を記録する。研究側が解消を確認する。終了時は該当ページと5を更新し、保存後読み戻す。詳細は1を参照。旧管理ページは[移行前の記録](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/89da9f5b4f3715006c7deb455dba87a0f8724e59/management/README.md)に保存されている。

## 新規研究チャットへの引き継ぎ

[共通引き継ぎ指示書（送信用）](HANDOFF_TEMPLATE.md)を新しい研究チャットに送信する。最新の作業記録は[引き継ぎ日誌](HANDOFF.md)を参照する。


### 109項目別次回実行台帳（2026-12-13T00:34:38.823+09:00）
[全109項目の次回作業・未通過条件](NEXT_ACTIONS_109.md) を作成。PASS18は再取得不要、HOLD91は項目別の実作業と共通七条件を順次実施。優先順は条件2のみ残るC05-8、H05-5、既存証拠で閉じる項目、追加取得・直接研究不足。新規QA昇格なし。


### Codex一括依頼・担当分担（2026-12-13T00:41:07.081+09:00）
[固定版一括仕様書](CODEX_BATCH_REQUEST_20261213.md)・[Issue #21](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/issues/21)。HOLD91をCodex49、ChatGPT42に排他的に割当、PASS18維持。障害時代替、全件受入条件、専用ブランチとPR、JST記録を指定。Issue作成済み、Codex実行開始は未確認。分析未実施。


## 現行QA判定基準（2026-12-14改訂）

**[四段階QAの正式運用規程・判定例・109項目移行手順](QA_STANDARD_20261214.md)**（ユーザー指示による改訂）。

原本QA（S）／範囲・定義QA（C）／統合QA（I）／分析QA（A）を別々に判定。旧109項目の七条件PASS/HOLDと新方式の各段階PASSを混算しない。原本が全検証済みでも、未実施の分母結合だけを理由にSをHOLDにしない。研究要求のうち公式に除外された範囲はCで不足として残す。分析開始許可は別途必要。最上位研究計画と109項目は変更しない。制定日時（JST）：2026-12-14T18:25:48+09:00。
