# A03 DPC退院患者調査・疾患別手術別集計の公式原資料監査

記録日時：2026-12-05 11:52 JST

## 1. 研究計画との関係

最上位計画 `docs/RESEARCH_DATA_ACQUISITION_EXPANDED_PLAN_20261129.md` のA03（PCI、脳梗塞、がん、透析、人工関節）に従い、NDBを補完するDPC公開資料の所在を調査した。統計分析は最上位計画に従い停止継続。

DPC退院患者調査は、DPC対象病院等の入院患者データを用いる調査であり、NDBの医科診療行為算定回数と同じ母集団・集計単位ではない。NDB系列と単純合算・接続しない。DPC資料は入院医療の補完的な病院別集計として扱う。

## 2. 重要なMDC分類訂正

厚生労働省のDPC基本構造資料で、MDCコードと名称を確認した。

| MDC | 正式名称 | A03での関連 |
|---|---|---|
| MDC01 | 神経系疾患 | 脳梗塞・脳血管内治療の候補領域 |
| MDC02 | 眼科系疾患 | PCI・脳梗塞の主対象ではない |
| MDC05 | 循環器系疾患 | PCIの候補領域 |

**注意：MDC02は循環器ではなく眼科系疾患。循環器系はMDC05である。** DPC資料を探索・取得する際は、PCIはMDC05、脳梗塞はMDC01を優先する。MDC01/05という領域分類だけでは個別Kコードの収載やPCI・脳梗塞手術の件数を証明しない。

出典：
- DPC基本構造（厚労省）：https://www.mhlw.go.jp/content/12404000/001684575.pdf
- DPC/PDPS傷病名コーディングテキスト：https://www.mhlw.go.jp/content/12404000/001250326.pdf

## 3. 2019～2024年度のDPC退院患者調査ページとMDC05手術表

厚労省の各年度公式ページで「疾患別手術別集計」のMDC05ファイルの掲載を確認し、直接URLを解決した。

| DPC調査年度 | 公式結果ページ | MDC05「疾患別手術別集計」Excel |
|---|---|---|
| 2019 | https://www.mhlw.go.jp/stf/shingi2/0000196043_00004.html | https://www.mhlw.go.jp/content/12404000/001350452.xlsx |
| 2020 | https://www.mhlw.go.jp/stf/shingi2/0000196043_00005.html | https://www.mhlw.go.jp/content/12404000/001349022.xlsx |
| 2021 | https://www.mhlw.go.jp/stf/shingi2/0000196043_00006.html | https://www.mhlw.go.jp/content/12404000/001348868.xlsx |
| 2022 | https://www.mhlw.go.jp/stf/shingi2/newpage_39119.html | https://www.mhlw.go.jp/content/12404000/001237602.xlsx |
| 2023 | https://www.mhlw.go.jp/stf/shingi2/newpage_00137.html | https://www.mhlw.go.jp/content/12404000/001468908.xlsx |
| 2024 | https://www.mhlw.go.jp/stf/shingi2/newpage_00203.html | https://www.mhlw.go.jp/content/12404000/001718116.xlsx |

公開ページ上でファイル名・掲載容量・リンク先を確認した。Excel本体はWeb取得ツールからアクセス不可であり、内容を開いていない。よって、表内にPCI固有の手術項目・Kコード・脳梗塞血栓回収の項目があるとはまだ認定しない。

## 4. 脳血管内治療候補（MDC01）

2019～2024年度の各年度ページには「疾患別手術別集計_MDC01」が掲載されている。MDC01は神経系疾患であり、脳梗塞のDPC補完資料候補として優先取得対象とする。

ただし、MDC01は神経系疾患全体であり、脳梗塞のみを表す分類ではない。個別の脳梗塞DPC分類、手術区分、血栓回収術を表すかは、各年度のMDC01原本とDPC定義表を照合するまでHOLD。

年度別ページ：
- 2019：https://www.mhlw.go.jp/stf/shingi2/0000196043_00004.html
- 2020：https://www.mhlw.go.jp/stf/shingi2/0000196043_00005.html
- 2021：https://www.mhlw.go.jp/stf/shingi2/0000196043_00006.html
- 2022：https://www.mhlw.go.jp/stf/shingi2/newpage_39119.html
- 2023：https://www.mhlw.go.jp/stf/shingi2/newpage_00137.html
- 2024：https://www.mhlw.go.jp/stf/shingi2/newpage_00203.html

## 5. 公開データの利用上の制約

- 退院患者調査はDPC対象病院等の入院データに基づく。NDBの外来を含む診療行為算定回数と同じ母集団ではない。
- 年度別の調査対象施設、集計対象期間、除外条件、集計単位は各年度の「集計条件について」「分析対象データについて」で確認する必要がある。
- 疾患別手術別集計のExcelは病院・疾患・手術分類の集計であり、NDBのKコード別全国算定回数に直結するとは限らない。
- DPCのMDC分類は診断群の大分類。MDC05だからPCI、MDC01だから脳梗塞血栓回収とみなしてはならない。
- DPC表とNDB表は別系列として保存し、相互検証に使う場合も定義・対象施設・期間・分母を明示する。

## 6. 取得・検証状況

| 工程 | 状態 |
|---|---|
| 2019～2024年度DPC結果ページ所在 | PASS |
| 6年度分MDC05手術表の掲載確認 | PASS |
| 6年度分MDC05 Excel直接URL | PASS |
| 6年度分MDC01手術表の掲載確認 | PASS |
| 6年度分MDC01 Excel本体 | NOT DOWNLOADED |
| MDC05内のPCI手術分類確認 | HOLD |
| MDC01内の脳梗塞・血栓回収分類確認 | HOLD |
| 各年度集計条件・分析対象の統一比較 | HOLD |
| Excel形式・シート構造検証 | 未実施 |
| SHA-256 | 未実施 |
| 個別件数の抽出 | 未実施 |
| NDBとの定義比較 | 未実施 |
| 統計分析 | 停止継続 |

## 7. 次工程

1. 2019～2024年度のMDC05 Excelを取得し、形式・シート・表頭・分類を検査する。
2. 同年度のMDC01 Excelも取得し、脳梗塞の診断群・手術分類が存在するかを確認する。
3. 各年度の「集計条件」「分析対象データ」資料から対象期間・施設範囲・除外条件を抽出し、比較可能性を監査する。
4. MDC05のPCI候補、MDC01の脳梗塞候補が実ファイルで確認できた場合のみ、別系列のコードブックを作成する。
5. NDBとの合算は行わず、定義差・対象施設差・年度差を明示した補完資料として保持する。

## 8. 公式出典

- 厚生労働省「令和元年度DPC退院患者調査」：https://www.mhlw.go.jp/stf/shingi2/0000196043_00004.html
- 厚生労働省「令和2年度DPC退院患者調査」：https://www.mhlw.go.jp/stf/shingi2/0000196043_00005.html
- 厚生労働省「令和3年度DPC退院患者調査」：https://www.mhlw.go.jp/stf/shingi2/0000196043_00006.html
- 厚生労働省「令和4年度DPC退院患者調査」：https://www.mhlw.go.jp/stf/shingi2/newpage_39119.html
- 厚生労働省「令和5年度DPC退院患者調査」：https://www.mhlw.go.jp/stf/shingi2/newpage_00137.html
- 厚生労働省「令和6年度DPC退院患者調査」：https://www.mhlw.go.jp/stf/shingi2/newpage_00203.html
- 厚生労働省「DPC基本構造」：https://www.mhlw.go.jp/content/12404000/001684575.pdf
