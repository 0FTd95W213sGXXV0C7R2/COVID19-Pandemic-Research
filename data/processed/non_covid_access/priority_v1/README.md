# NDB・DPC優先指標の第1次検証

第1次検証時点の検証済み分析用ファイルはヘッダーのみ。現行判定は下記を参照する。原表セルの一致は数値転記の確認であり、診療報酬要件・対象母集団・比較可能性の確認とは別工程。疾患・入院・算定・再入院の各系列を分けて参照する。

原本は manifest.json の requested_sources を参照し、公式URLから必要分のみ作業領域に保存する。URL末尾のファイル名を維持し、記録済みのSHA-256を照合する。XLSXとZIP内のXLSXにはopenpyxl、XLSにはxlrdを使用する。

```sh
python scripts/research_management/fetch_priority_phase1_sources.py data/processed/non_covid_access/priority_v1/manifest.json ORIGINAL_WORKBOOKS
python scripts/research_management/validate_priority_phase1.py --cache ORIGINAL_WORKBOOKS --out /tmp/priority-phase1
python -m unittest discover -s tests/research_management -p test_priority_phase1.py -v
```

公費収録版と除外版、DPCとNDB、算定回数と患者数を別に扱う。秘匿・欠測は原表の記号を維持する。件数から治療延期や治療機会喪失の件数は算出できない。[監査報告書](../../../../docs/audits/non_covid_access/PRIORITY_VALIDATION_PHASE1.md)

比較の制約は comparability.csv に記録した。procedure_code_mapping.csv は、当該原表のコード・表示名・座標の対応表。算定要件が改定をまたいで継続したことの証明には使えない。コード探索は指定した既存の手術表と2024年度の医科算定回数ZIP内の手術・医学管理・注射に限定した。

## 意味的検証の現行判定

第11回NDBの公費単独レセプト除外版から、医科入院の7コード・70月次行を条件付き採用。期間は2024年6月～2025年3月。比較できる範囲・禁止される解釈は comparability_intervals.csv を参照。出典は「第11回NDBオープンデータ」（厚生労働省）の診療月別算定回数を加工して作成した統計である。

source_cell_verification.csv.gz と旧 held_observations.csv.gz は第1次検証時点の記録。現行判定は semantic_manifest.json、conditional_observations.csv.gz、semantic_held_index.csv.gz、excluded_observations.csv.gz、semantic_validated_observations.csv.gz を参照する。candidate_id は原表照合CSVのヘッダーを除いた1基準のデータ行番号。保留・除外の現行台帳には候補値を再掲していない。原表照合の再実行を省く場合は以下を実行する。

```sh
python scripts/research_management/apply_priority_semantics.py data/processed/non_covid_access/priority_v1 /tmp/priority-semantic
python -m unittest discover -s tests/research_management -p test_priority_semantics.py -v
```

[出典と加工元](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000177221_00017.html) · [利用規約](https://www.mhlw.go.jp/chosakuken/index.html)
