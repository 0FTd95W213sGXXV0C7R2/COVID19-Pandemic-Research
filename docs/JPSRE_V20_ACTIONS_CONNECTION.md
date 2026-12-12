# JPSRE v20: GitHub Actions 正式接続仕様・受入手順
記録日時（JST）：2026-12-12T19:35:33.199+09:00

**状態：実装候補・オフライン受入のみ。本番の機械認証は未有効、ライブ接続未検証。** 研究QA・正式採用・分析は変更しない。

## 既存本番で確認した契約
- 本番 dpl_5UU7vNYtShwBez5gwR4dsQebMtXZ。正式リソースは [保護リソースメタデータ](https://jpsre-v20-chatgpt.vercel.app/.well-known/oauth-protected-resource/api/mcp-v20) の resource と一致する https://jpsre-v20-chatgpt.vercel.app/api/mcp-v20 。メタデータHTTP 200、匿名POST initialize はHTTP 401＋OAuth challenge。古いActions固定URLは同じ保護リソースではない。配備固有ホストの401はVercelの保護で、MCPの401と区別。
- 現行OAuthはClerk署名のRS256 access JWT、公開メタデータのissuer・MCP URLのaud、client_idと許可対象user_主語、statistics:readを検証。Clerkユーザーの資格情報・更新トークンをCIに渡さない。Clerk M2MやGitHub OIDCは既存OAuthにそのまま代入不可。
- JPSRE_V20_API_KEYは内部ホスト側の固定Bearerで、ユーザーOAuth・所有者限定権限とは別。公開本番リソース用の最小権限キーではない。旧Actionsの環境変数注入から内向け共用キーとVercel保護バイパスを外す。バイパス設定は作成・変更しない。

## 採用候補：GitHub OIDC短命トークン
- [サーバー候補](https://github.com/0FTd95W213sGXXV0C7R2/japan-public-statistics-engine/tree/d3ea1e30469ddd4233e68907df27d62a64257d255deb66492c243104969f1c78) は保存済み本番配備ソースのハッシュに一致する 7500455dded529e5465c504bf6194b61c7d9cca15da11b5846e26a87037502f1 を基点とする。既存OAuth・内部キーを置換しない。既定OFF。操作用資格情報、利用者ジョブ、所有者原本にはアクセスなし。
- [再利用ワークフロー](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/14b8d202fb6e14d3df0bf7c4138cbb771d6ce272/.github/workflows/jpsre-v20-oidc-probe.yml) は完全SHA 14b8d202fb6e14d3df0bf7c4138cbb771d6ce272 に固定。入力・外部Action・checkoutなし。トークンを出力、成果物、ログ、Gitコミットに保存しない。到達先は固定HTTPS、リダイレクト拒否、サイズとタイムアウトに上限。親のジョブは id-token: write のみ、既存処理ジョブへは渡さない。
- issuer https://token.actions.githubusercontent.com、専用aud https://jpsre-v20-chatgpt.vercel.app/api/mcp-v20#covid-research-catalog。サーバーで署名、有効期間、正確なaud、リポジトリ／所有者数値ID、研究ブランチ、呼出元ファイル、再利用ファイルのSHA、イベント、GitHub-hosted runner を照合。GitHub ActionsのOIDC IDトークンであり、Clerkユーザーではない。根拠：[GitHub OIDC claims](https://docs.github.com/en/actions/reference/security/oidc)、[Clerk machine authentication](https://clerk.com/docs/guides/development/machine-auth/overview)。
- 初回の権限は initialize / tools/list と、search_official_files の statsCode=00450061、surveyYears=2025、limit=1 の固定1要求のみ。データ保存・回収・他の統計表・ジョブ登録／再開・読み戻しは拒否。カタログが通っても全自動取得は合格ではない。

## Codex用受入手順
1. 候補SHA・現行本番との差分・同時開発PR #43を突合。対象トピックは認証のみ。既存の配備枠・保護・戻し条件を確認。no-op rollback はサーバーの機械認証と呼出元スイッチをOFF。既存OAuthのトークン／アクセス設定は変更しない。
2. 候補で Node 22 の関連回帰を実行。今回、保存済み配備ソースのローカル Node 24 では合成鍵による19テスト合格。固定カタログだけが既存ハンドラーを経由してフィクスチャを読むこと、匿名は拒否、既存キーで既存一覧維持を確認。実トークン・実回帰・本番受入は未実施。
3. 既存の配備手順・認証保護を維持して隔離試験を通す。固定のhost/aud条件を変えるプレビューにはそのプレビュー専用aud・同一の分離条件を別途検証し、主運用資格情報を使わない。その後、配備承認条件を満たす場合にのみサーバーの JPSRE_RESEARCH_ACTIONS_WORKFLOW_SHA に上記呼出先SHA（秘密ではない）を設定し、JPSRE_RESEARCH_ACTIONS_ENABLED を1にする。Actions側は JPSRE_CATALOG_OIDC_ENABLED を1にするまで実行されない。呼出先SHA差替え時は両側一致を確認。
4. 条件確認後、既存研究ブランチの通常起動で1回だけ試験。期待結果は AUTHENTICATED_CATALOG_READ。401は発行者・aud・workflow pin・Vercel境界を区別する。リダイレクト／拒否／制限は即停止。ログは固定ステータスのみ。失敗時は両側スイッチOFF、再試行を連打しない。匿名、余分なツール・異なる引数、他リポジトリ／プルリクエストを拒否し、既存ChatGPT取得は影響なしと検証する。
5. 本取得は別ゲート：方法ごとの厳密な実行範囲、隔離された専用機械所有者、承認済み表と取得上限、冪等キー、保持と原バイト独立SHA、所有者・研究採否分離を先に確定。既存ユーザーのアーカイブ・管理権限を機械に引き継がない。実機で認証、永続化、再開、重複防止を通すまでHOLD。

この方式でカタログ用のActions Secretは不要。ユーザーにパスワードやトークンを送ってもらう必要はない。

## 追加回帰（2026-12-12T19:36:33.437+09:00 JST）
Node 24の隔離環境で、公開本番配備ソースと候補を同一条件で比較。基準30件中26 PASS・2 FAIL・2 SKIP、候補49件中45 PASS・2 FAIL・2 SKIP。失敗2件は両版同じテスト・同じ期待値差（XLS/原本経路の DOWNLOADED と PARSED の差、OAuth追加ツール48件と既存期待47件）。新規OIDC受入19件は全件合格。全体合格とみなさず、実環境試験・本番配備は見送り。


## クライアントの追加試験（2026-12-12T20:00:59.578+09:00）
[試験コード](../scripts/test_jpsre_actions_probe_offline.py)、[証拠](../data/audits/DOT_JPSRE_ACTIONS_PROBE_OFFLINE_20261212.json)。固定SHAのプローブYAMLを対象に `python3 scripts/test_jpsre_actions_probe_offline.py PATH_TO_PINNED_WORKFLOW.yml`。11件合格。既存実行の本体success、プローブskippedをActionsで確認済み。実トークンによる接続は未試験。

## Node 22比較・保護プレビューの受入条件（2026-12-12T20:33:22+09:00 JST）

- [比較試験証拠](../data/audits/DOT_JPSRE_ACTIONS_NODE22_PREVIEW_GATE_20261212.json)（SHA-256 `e904f91ec65733f7ed7ca3d5448478963228ab7581944f75c54bd9d1656b6266`）。配備アーカイブが指定する Node 22.x で基準26 PASS / 2 FAIL / 2 SKIP、候補45 PASS / 2 FAIL / 2 SKIP。OIDC固有19/19。既存失敗の一つは隔離パーサーが動かない環境での `PARSER_ISOLATION_UNAVAILABLE`。隔離を緩めず再試験する。もう一つは一覧件数47対48。別コピーで件数だけ調整した診断では同テストの残りの検証は通過したが、正式試験は失敗のまま。プロジェクト設定の既定26.xと配備アーカイブの22.xは別で、本番の実行バージョンは未確認。
- [Vercel公式 Trusted Sources](https://vercel.com/docs/deployment-protection/methods-to-bypass-deployment-protection/trusted-sources) は GitHub Actions の短命 OIDC をエッジで検証する正式機能。ただし承認は環境単位で、更新時は既存の設定マップを置換する。接続先の設定応答には既存ルールが含まれず、有無は未確認。今回の接続整備では設定変更・配備・Actions起動なし。
- 次回の実環境受入は、既存の保護と許可範囲を確認した上で、固定したプレビューのホスト、専用の `aud`、数値リポジトリ／所有者ID、呼出元・SHA固定再利用ワークフロー・refで照合する。エッジ認証とアプリ認証は別に判定する。接続後も既存OAuth、他ホスト／別ワークフローの拒否、読取以外の拒否、ロールバックを検証する。実行済みのR382ではプローブがSKIPのため、実トークンの受入・取得権限は未確認。既存の保護・費用・研究HOLDは変更しない。

## 認証不成立を成功にしない（2026-12-12T21:00:20+09:00 JST）

- [再現・回帰試験](../data/audits/DOT_JPSRE_OIDC_PROBE_FAIL_CLOSED_20261212.json)（SHA-256 `e52c2d6849af22e69b7e6d3577c59a7309b4f88e64a8d3852db36ab2cd79c406`）。旧プローブはHOLD文字列を出しても終了コード0だった。新プローブは `AUTHENTICATED_CATALOG_READ` のみ0、HOLDはステータスを保存して1。GitHub Actionsの通常処理・回復系はこのプローブに依存させず、既定OFFを維持。
- 実環境では、同一実行の **プローブジョブの成功と `AUTHENTICATED_CATALOG_READ` の両方** を確認する。親ワークフローの成功、プローブSKIP、HOLDは受入不可。新しい固定SHAを使用し、JPSRE側に古いSHAを設定しない。16件の合成試験は実トークン・原本権限・研究PASSの証明ではない。

2026-12-12T22:00:15+09:00 JST追記：試験証拠のSHA-256欄3件を訂正。固定したGitバイトと模擬16件再実行で検証した。旧版は固定コミットに保存し、[得られた試験出力の原バイト](../data/audits/DOT_JPSRE_OIDC_PROBE_MOCK_SUMMARY_20261212.json)を追加。接続・配備・研究HOLDの判定は不変。
