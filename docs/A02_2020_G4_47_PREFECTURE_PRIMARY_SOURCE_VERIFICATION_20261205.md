# A02 2020 G4 原本回収と47都道府県算術照合（監査確定）

記録日時（日本時間）: 2026-12-05T00:38:07+09:00

## 判定

**2020 G4 ORIGINAL_BYTES_CAPTURED / SHA256_VERIFIED / 47_PREFECTURE_ARITHMETIC_PASS / HOSPITAL_COMPONENTS_PASS**

**2019–2024 LONGITUDINAL_SEMANTIC_COMPARABILITY_HOLD / POLICY_CAUSAL_INFERENCE_NOT_ESTABLISHED**

過去監査 `docs/A02_2020_G4_RETRIEVAL_RETRY_AUDIT_20261205.md` の2020年「原CSV未取得／47都道府県加算未了」は、本監査により解消した。歴史的な失敗記録は削除せず残す。

## 一次原典と原本同一性

- 厚生労働省「令和2年病院報告」都道府県編 第4表 G4「外来患者延数，病院の種類・都道府県－指定都市・特別区・中核市（再掲）別」。
- e-Stat カタログ統計コード `00450023`、データセット `000001291648`、原本 statInfId `000032191427`。
- [e-Stat公式CSV](https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032191427&fileKind=1)。2026-12-05 00:35 JST、GitHub ActionsのPython urllib.requestでHTTP 200として取得。実行 [47366448356](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/47366448356) は success、[artifact 15856971347](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/47366448356/artifacts/15856971347) は保存済み。
- 原本 5,627 bytes、136 CSV行、文字コード CP932。HTTP Content-TypeにUTF-8表記があったが、バイト列はCP932で復号可能、UTF-8復号は失敗した。文字コードはレスポンスヘッダではなく実際の復号結果に基づく。
- SHA-256: `724595f410dd952ef4765e23ef10538d467dc93e282209e22d6d8c3b024389c1`。
- Google Drive [原本CSV](https://drive.google.com/file/d/19Rw0C52gdw-fE8djD78wUvSRic-4Pg7h/view) は5,627 bytes、Google Drive側SHA-256も上記に一致。別途[ZIP原本・検査manifest](https://drive.google.com/file/d/1D-GOf89vEXpd0hzAion37CwihX7u6n7B/view)を保管し、ZIPのDrive SHA-256は `85acdaae2e1ccff00490da32e9b973aa2d9d8857ac06c0394d1dabbdd928bc65`。

## 対象と検証方法

- 見出し5行目：列0 地域、列1 総数、列2 精神科病院、列3 一般病院、列4 地域医療支援病院（再掲）。
- 6行目全国、7–53行目に47都道府県、54行目以降に指定都市・特別区・中核市の再掲。
- 47都道府県のみを一意に認識し、再掲の地域・病院種類の列を加算しない。重複0、欠落0、非数値0。
- 2020全国患者延数 G4原CSV `436,713,058`、47都道府県の合計 `436,713,058`、差0。独立したJPSRE v19/v20経由のe-Stat年次DB Z5 `0004045387` の全国値とも一致。
- 精神科病院：47都道府県合計 `20,385,208`、全国欄 `20,385,208`。一般病院：47都道府県合計 `416,327,850`、全国欄 `416,327,850`。各47地域の総数は「精神科＋一般」と一致。
- 検証プログラム [a02_g4_2020_audit.py](../scripts/a02_g4_2020_audit.py) は47地域の整数合計が完全一致しても「ARITHMETIC_PASS_REQUIRES_SEMANTIC_REVIEW」として意味解釈の検証が別途必要な設計。

## 監査成果物

- [2020年47地域数値とSHAの構造化監査](../data/A02_2020_G4_47_PREFECTURE_VERIFIED_20261205.json)
- [2020年47地域の正規化CSV](../data/A02_2020_G4_47_PREFECTURE_VERIFIED_20261205.csv) ※CP932原本そのものではない
- [2020–2024年47都道府県×5年、235数値のパネルJSON](../data/A02_2020_2024_47_PREFECTURE_OUTPATIENT_PANEL_20261205.json)
- [同パネルCSV](../data/A02_2020_2024_47_PREFECTURE_OUTPATIENT_PANEL_20261205.csv)
- [2019–2024年全国年次台帳](../data/A02_2019_2024_NATIONAL_OUTPATIENT_ANNUAL_SERIES_AUDIT_20261205.json) の2020地域原本状態を検証済みに更新。2019地域原本は未取得のまま。
- 2021–2024年の原本API 524行の既存台帳との合成で、2020–2024年すべての47都道府県合計が各年全国値に一致（5/5）。

## 統計上の注意

- G4原本注1: 月途中で病院の種類が変わった場合、患者数は月末時の種類で集計。
- G4原本注2: 2020年7月豪雨のため熊本県球磨医療圏の病院1施設について2020年6月・7月は報告された患者数だけ集計。
- 算術の完全一致は欠測の存在しないこと、調査対象施設の時系列不変、2020–2024年の同等な定義、パンデミックの政策因果効果を示さない。年次比較や政策効果の主張は保留。
- 2020全国436,713,058→2024全国443,680,839、報告原数値上は6,967,781人（+1.5955%）。人口補正・病院数補正を施していないため外来受診「率」の変化とは記述しない。
- 2019全国483,562,467→2020全国436,713,058は -46,849,409人（約-9.69%）。2019地域別原本はまだ未確定。

## 補助文献

Sider Scholar経由、Machida et al. *Research note changes in the number of outpatient visits in Japan during the COVID-19 pandemic*, BMC Research Notes (2023), [DOI 10.1186/s13104-023-06336-9](https://doi.org/10.1186/s13104-023-06336-9) のPubMed抄録を確認。NDB請求データの人口百万人当たり外来受診数2020年−9.98%は、病院報告の年間外来患者延数とは母集団・単位が異なるため直接の数値検算に使用しない。

## 使用ツール

JPSRE v19 / v20（カタログ・API照合）; JPSRE v21 PDF Experiment（固定PDFで本CSV対象外）; Sider Scholar（関連文献）; GitHub（原CSV取得・検査プログラム・履歴）; Google Drive（原本永久保存と研究資料）; Notion（研究判定台帳）。Web/ローカル単独取得とFirecrawl（クレジット不足）では原本バイトを取れなかったため、GitHub Actionsを代替経路に採用。
