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


### 2026-12-14T18:32:58+09:00／リスク比例型QA最終改訂（ユーザー承認）
[現行QA規程第8節](QA_STANDARD_20261214.md#8-リスク比例型qaへの最終改訂ユーザー承認)を適用。主要変数1%/95%、補助5%/95%、背景10%/95%の検出設計、有限母集団補正、直接引用の限定確認、既存証拠共有、重複取得・監査省略。誤り許容率ではなく、系統誤り・重大不一致は重点検査と必要な追加監査を行う。109項目・研究範囲・分析許可・旧判定履歴は維持。新規項目PASS認定は本改訂のみでは行わない。


### 2026-12-14T18:40:16+09:00／新QA基準に基づく109項目再検査
- [109項目の新S/C/I/A全件判定・個別根拠](../data/audits/CHATGPT_QA_V2_FULL_109_REVIEW_20261214.json)を保存し、[正式109項目台帳](../data/audits/CODEX_ISSUE20_QA_ADOPTION_109.json)内すべての行へ`qa_v2`を反映。SOURCE PASS24/HOLD85、C COMPLETE19/LIMITED5/PARTIAL74/HOLD_UNVERIFIED11。旧七条件項目PASS20/HOLD89は維持。新方式のSOURCE PASSは研究全項目最終PASSと同義ではない。実施JSTはこの節の見出し。
