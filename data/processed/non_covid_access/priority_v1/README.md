# NDB・DPC優先指標の第1次検証

検証済み分析用ファイルは現時点でヘッダーのみ。候補は保留台帳を参照する。原表セルの一致は数値転記の確認であり、診療報酬要件・対象母集団・比較可能性の確認とは別工程。疾患・入院・算定・再入院の各系列を分けて参照する。

原本は manifest.json の requested_sources を参照し、公式URLから必要分のみ作業領域に保存する。URL末尾のファイル名を維持し、記録済みのSHA-256を照合する。XLSXとZIP内のXLSXにはopenpyxl、XLSにはxlrdを使用する。

```sh
python scripts/research_management/fetch_priority_phase1_sources.py data/processed/non_covid_access/priority_v1/manifest.json ORIGINAL_WORKBOOKS
python scripts/research_management/validate_priority_phase1.py --cache ORIGINAL_WORKBOOKS --out /tmp/priority-phase1
python -m unittest discover -s tests/research_management -p test_priority_phase1.py -v
```

公費収録版と除外版、DPCとNDB、算定回数と患者数を別に扱う。秘匿・欠測は原表の記号を維持する。件数から治療延期や治療機会喪失の件数は算出できない。[監査報告書](../../../../docs/audits/non_covid_access/PRIORITY_VALIDATION_PHASE1.md)

比較の制約は comparability.csv に記録した。procedure_code_mapping.csv は、当該原表のコード・表示名・座標の対応表。算定要件が改定をまたいで継続したことの証明には使えない。コード探索は指定した既存の手術表と2024年度の医科算定回数ZIP内の手術・医学管理・注射に限定した。
