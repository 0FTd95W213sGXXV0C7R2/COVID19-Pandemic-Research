# 国の政策指定パネルの最終品質監査

実行日 2026-11-29T10:46:12+09:00。基準コミット `c221af8`。既存MASTER、原データ及び暫定パネルはそのまま保全した。

## 原資料と差分

| 系列 | 期間数 | 復元根拠 |
|---|---:|---|
| 2020年緊急事態宣言 | 47 | 国土交通白書の開始と解除記録 |
| 2021年緊急事態宣言 | 41 | 内閣府『地域の経済2022』付図2-1 |
| 2021年重点措置 | 53 | 同付図52件、厚労省資料1件 |
| 2022年重点措置 | 36 | 同付図と文科省掲載の政府基本的対処方針pp.13–15を別々に転記し一致を検証 |

『地域の経済2022』の付図②は岐阜県の2021年5月9日～6月20日の重点措置を掲載していない。厚労省資料p.2及び内閣府男女共同参画局資料pp.35–36で確認し、独立復元に補った。2021年の県別期間の照合は政府集約資料を中心とし、公示原文全件との個別照合は未実施。指定期間の既存値変更0件、日次区分差0行。[期間照合表](../../data/policy/verified/interval_comparison.csv) · [出典台帳](../../data/policy/verified/sources.csv)

指定された統括庁4 URLはHTTP 404。2022年2月10日及び18日の内容は文科省掲載の政府基本的対処方針で確認した。公示日を確認できたのは2022年の36期間。開始決定日は177件、解除決定日は165件を記録。空欄は不明又は個別に照合未了。[決定日の根拠](../../data/policy/verified/decision_dates.csv)

## 境界と地理

2020年の解除日47行は `emergency_boundary_uncertain`。5月14日39県、21日3府県、25日5都道県。発効日47行も日中の開始時刻未照合として別フラグを付けた。両境界を含める列と除外する列を用意し、時間率は推定しない。2021～2022年は公開期間の暦日を両端含みで扱う。

国の都道府県指定を測る。市町村の時短・営業制限等は別の曝露。例えば岐阜県では5月9日、5月16日、6月5日に対象市町の追加があり、県内一律又は全期間一律には扱えない。[厚労省の区域資料 p.2](https://www.mhlw.go.jp/content/11601000/000810687.pdf)

`none` は対象とする国の二制度の指定なし。2022年3月21日に最終の重点措置が終了し、2023年5月8日に政府対策本部が廃止された。2022年3月22日以降は残存指定なしとして扱う。自治体独自措置や法的指定の終了後の経過措置はこの区分の対象外。[基本的対処方針 p.15](https://www.mext.go.jp/content/20230215-mxt_kouhou01-000007004_1.pdf) · [廃止決定](https://www.cao.go.jp/minister/2210_s_goto/kaiken/20230428kaiken.html)

## 検証と採用

47都道府県×1,827日で85,869行。複合主キーの重複と格子欠落0。別実装のテストで全行の区分と期間参照、境界処理、2022年の公示グループ、再生成のバイト一致を検査した。国の都道府県別指定の**日次分類は条件付き採用可**。2020年は境界の感度分析を併記する。公示日・解除決定日・日内曝露・市町村別措置の完全な分析系列は保留。残作業は官報原文による公示日と時刻の照合、自治体別実施資料の構造化。[品質結果](../../data/policy/verified/quality.json) · [データ辞書](../../data/policy/verified/data_dictionary.csv)

## 再現

出典台帳の該当URLから `chr22_4-1.pdf`、`nt102000.html`、`000810687.pdf` を作業領域に保存し、SHA-256を台帳と照合する。転記の再現にはPyMuPDFとPopplerの `pdftotext` を使用する。日次生成と政策テストにはPython標準ライブラリを使用する。

```sh
python scripts/research_management/extract_government_policy_chronology.py SOURCE_DIR /tmp/government_chronology.csv
cmp /tmp/government_chronology.csv data/policy/verified/government_chronology.csv
python scripts/research_management/build_verified_policy_panel.py --out /tmp/policy-panel
python -m unittest discover -s tests/research_management -p 'test_policy_panel.py' -v
```
