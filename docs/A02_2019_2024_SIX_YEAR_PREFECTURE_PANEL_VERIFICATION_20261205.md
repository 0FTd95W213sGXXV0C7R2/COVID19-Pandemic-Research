# A02 2019–2024年 病院外来患者延数：6年・47都道府県原資料照合監査

記録日時（日本時間）: 2026-12-05T00:41:38+09:00

## 総合判定

**SIX_YEAR_PREFECTURE_ARITHMETIC_PASS: 6/6年、47都道府県×6年=282原数値、全年度の47地域の合計が全国値と一致。**

**ORIGINAL_BYTES_VERIFIED: 2019 G4、2020 G4の公式CSVをバイト単位で取得し、Google Drive SHA-256と照合。**

**LONGITUDINAL_SEMANTIC_COMPARABILITY_HOLD / REPORTING_COMPLETENESS_HOLD / POLICY_CAUSAL_EFFECT_NOT_TESTED。**

2019・2020年原CSV未取得／都道府県加算未了と記録された過去監査は、今回のGitHub Actions経由の公式原本回収と算術再集計により、**原本および算術照合に限定して解除**。過去の失敗試行・アクセス制限の記録は維持。

## 2019年の原本と照合

- 厚生労働省「令和元年病院報告」、都道府県編 第4表 G4、政府統計コード `00450023`、統計データセット `000001254868`、原本 `statInfId=000031978364`。
- [e-Stat公式CSV](https://www.e-stat.go.jp/stat-search/file-download?statInfId=000031978364&fileKind=1)；JPSRE v19、v20 の公式カタログで表題とURLを独立に確認、各14/14データセット取得完了。
- [GitHub Actions Run 47367174331](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/47367174331) 成功。[原本artifact 15858190411](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/47367174331/artifacts/15858190411) を回収。
- CSV 5,414バイト・133行・CP932。SHA-256: `68612096a0018a6e7d8e5c1a902af2d3ea805c005663061df7bd824fe3a3e3a2`。
- Google Driveに[原本CSV](https://drive.google.com/file/d/1sqzAK1B4c8ayAj9H2xX16fCAwJuiz0u_/view)及び[原本＋検査manifest ZIP](https://drive.google.com/file/d/1lNTG_G03TGzIM9CV5ARwy1fUfy73wJDs/view)を保存。Driveが算出した原本SHA-256も完全一致。
- 第4行が列見出し、5行目が全国、6–52行目が47都道府県、53行目以降が指定都市等の再掲。
- 全国・47都道府県合計：483,562,467人、差0。精神科病院 21,317,976人、一般病院 462,244,491人でそれぞれ全国値に一致。全47地域で総数＝精神科病院＋一般病院。
- [2019年47都道府県データ（原本SHA付きJSON）](../data/A02_2019_G4_47_PREFECTURE_VERIFIED_20261205.json)、[読みやすいUTF-8 CSV](../data/A02_2019_G4_47_PREFECTURE_VERIFIED_20261205.csv)。UTF-8正規化CSVは公式CP932バイト原本と区別。

## 2020年の原本と照合

- [令和2年病院報告G4原CSV](https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032191427&fileKind=1) `statInfId=000032191427`。
- [GitHub Actions Run 47366448356](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/actions/runs/47366448356) 成功。原本 5,627バイト、136行、CP932、SHA-256 `724595f410dd952ef4765e23ef10538d467dc93e282209e22d6d8c3b024389c1`。
- [原本CSV](https://drive.google.com/file/d/19Rw0C52gdw-fE8djD78wUvSRic-4Pg7h/view)、[ZIP](https://drive.google.com/file/d/1D-GOf89vEXpd0hzAion37CwihX7u6n7B/view)をDriveに保存。全国436,713,058人、47地域合計436,713,058人、差0。
- 内訳は精神科20,385,208人、一般416,327,850人。47地域で合計および種別内訳が一致。
- [詳細2020原本監査](A02_2020_G4_47_PREFECTURE_PRIMARY_SOURCE_VERIFICATION_20261205.md)。

## 2019〜2024年全国・地域算術チェック

| 年 | 全国・47都道府県合計（人） | 差（人） | 原典 |
| --- | ---: | ---: | --- |
| 2019 | 483,562,467 | 0 | 2019公式G4 CSV原本 |
| 2020 | 436,713,058 | 0 | 2020公式G4 CSV原本 |
| 2021 | 453,695,018 | 0 | e-Stat API G4 `0004019978` |
| 2022 | 459,008,572 | 0 | e-Stat API G4 `0004024166` |
| 2023 | 450,301,521 | 0 | e-Stat API G4 `0004029026` |
| 2024 | 443,680,839 | 0 | e-Stat API T4 `0004045407` |

- 2021–2024年API原セル524行の既存 [地域別原資料](../data/A02_2021_2024_G4T4_524_RAW_API_ROWS_20261205.csv) を用い、全国と47都道府県のみ抽出し、再掲都市・区部の83行/年を二重加算しない。
- 2019年G4と2020年G4の地域の順番は同一、列見出しも「総数・精神科病院・一般病院・地域医療支援病院（再掲）」で一致。
- [6年×47都道府県パネル（JSON）](../data/A02_2019_2024_47_PREFECTURE_OUTPATIENT_PANEL_20261205.json) / [同CSV](../data/A02_2019_2024_47_PREFECTURE_OUTPATIENT_PANEL_20261205.csv) を作成、欠落値なし、算術検証6年完全一致。
- 全国の2019→2020年は −46,849,409人（−9.688388%）、2019→2024年は −39,881,628人（約−8.2475%）。
- 2019→2020年の都道府県原数値は47/47地域で前年比マイナス。最大減少率：東京−14.095364%、沖縄−12.400772%、神奈川−11.828083%、埼玉−10.661341%、福岡−10.614602%、大阪−10.518815%。これは人当たり受診率ではなく外来患者延数の変化。

## 原資料の注記・解釈制限

- 2019・2020 G4とも「月途中で病院の種類が変更された場合、患者数は月末時の病院の種類で計上」という注記。
- 2020 G4には、2020年7月豪雨による熊本県球磨医療圏1病院施設の2020年6・7月の報告患者数のみ集計した旨の注記あり。この数値は全国合計に既に含まれるが、都道府県別・年次比較では欠測や影響の可能性を吟味する必要がある。
- 2021–2024年の病院・報告定義の変更、施設母集団、地域人口・年齢構成、診療行動、調査改訂については未補正・未検証。単純前年比を政策・感染流行の因果効果と解釈しない。
- 原CSVのHTTP Content-TypeにUTF-8とあっても実バイトはCP932であり、エンコーディング判定を固定文字列で決めない。

## 関連論文（別指標）

Sider Scholar経由で確認した Machida et al. (2023), BMC Research Notes, [DOI:10.1186/s13104-023-06336-9](https://doi.org/10.1186/s13104-023-06336-9) はNDB医療請求の人口100万人当たり受診数が2020年に9.98%減と報告している。対象母集団・単位・集計方法が異なり病院報告の原数値検算に用いない。

## 各ツールの役割

JPSRE v19、v20：原CSVカタログの2020/2019年照合、既存APIの全国・2021–2024地域原セル検証。JPSRE v21 PDF Experiment：固定別資料のPDF準備のみ、G4 CSV解析に使用しない。Sider Scholar：方法を区別した関連文献。GitHub：原本取得Action、hash付き検査、構造化監査とパネル保存。Google Drive：2年の原CSVそのものとZIP原本の保存、Drive SHA-256再照合。Notion：研究進行・判定を更新。

以上は「統計が公開した値の内部算術」を検証したもので、診療へのアクセスや格差の改善・悪化という因果主張は別研究課題として残す。
