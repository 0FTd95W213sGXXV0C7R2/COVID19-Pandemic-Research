# 研究データの正本と保全

GitHubのmainを正本とし、作業ブランチの成果はレビュー後に反映する。研究の順序と評価基準は最終研究方針に従う。Driveは一時保管と原本確認、Notionは意思決定の記録に使用する。 [最終研究方針](FINAL_RESEARCH_POLICY.md) · [正本管理方針](GITHUB_FIRST_STORAGE_POLICY_20261129.md)

- [データセット台帳](../data/metadata/consolidation/dataset_registry.csv) · [一次資料台帳](../data/metadata/source_registry.csv) · [データ辞書](../data/metadata/data_dictionary.csv)
- [取得・処理コード](../scripts) · [分析計画・データ要件](FINAL_DATA_REQUIREMENTS.md) · [既存分析・倫理評価成果](analysis/rebuild_2026)
- [品質監査報告書](DATA_QUALITY_REPORT.md) · [未解決事項と次工程](../data/metadata/consolidation/pending_tasks.csv) · [移管例外](../data/metadata/consolidation/exception_registry.csv)

## ローカル監査と移管

Python 3.12、openpyxl 3.1.5を用いる。チェックアウトしたコミットと監査対象をそろえて実行する。

```sh
python -m pip install openpyxl==3.1.5
python -m unittest discover -s tests/research_management -v
python scripts/research_management/audit.py audit --out /tmp/research-audit --check
```

CSVの空欄・行幅、XLSXのCRC・シート構成、SHA-256、Git blob、重複と個別監査結果を出力する。ファイル名一致は重複候補。GitHub Actionsは手動または対象パスに変更のあるPRで実行し、読み取り権限を使用する。

公表条件・機密性・出典を確認してから、次のコマンドで対象を一件ずつ検証する。実行前にdry-runし、同じ引数に `--apply` を追加するとハッシュ照合付きでコピーする。既存ファイルは上書きしない。

```sh
python scripts/research_management/audit.py transfer SOURCE DESTINATION EXPECTED_SHA256
```

## Driveの差分確認

今回のDrive実測には接続済みコネクタを使用した。CLIでDrive v3を使用する場合は、指定フォルダを閲覧できるOAuthの `drive.readonly` 権限で発行したトークンを、秘密管理経由で `RESEARCH_DRIVE_TOKEN` に設定する。チェックポイントと取得先をリポジトリ外に置く。

```sh
python scripts/research_management/drive.py FOLDER_ID /tmp/research-drive.json
```

必要な下位フォルダを個別に指定する。明示的に選んだ範囲を再帰処理する場合は `--recursive`、更新確認は `--refresh` を追加する。ファイル取得は `--download-id FILE_ID --downloads /tmp/research-drive-files`。CLIの認証付き実行は未検証。
