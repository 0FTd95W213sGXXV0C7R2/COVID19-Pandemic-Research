# C04 公開Excel原本4ファイルの取得・バイナリ構造監査

記録日時（日本時間）：2026-12-01T12:31:15+09:00

政府の掲載ページの<a> href実測で特定したリンクから、対応するXLSX原本を実際に取得した。SHA256・bytes・ZIP CRC・openpyxlのシート名/形状を記録。**統計系列の加工や数値推定は行わない。**

| 原本 | HTTP | bytes | SHA256 | シート数 | 判定 |
|---|---:|---:|---|---:|---|
| [government_monthly_202610](https://www.chusho.meti.go.jp/koukai/chousa/tousan/bankruptcy.xlsx?202610) | 200 | 45606 | 3bdd94e27e0a9c6f00bbc0489bab000f76fa5688242dae700411fc220fc38551 | 4 | OK |
| [whitepaper_2025_bankruptcy_b1_1_60](https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_60.xlsx) | 200 | 18737 | fd3d971d09e57872eb31c1b48fb210e8ca1fe3730dda3fc8de2b7c819c014f7d | 1 | OK |
| [whitepaper_2025_closure_b1_1_62](https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_62.xlsx) | 200 | 18296 | 6a077fca0b986a76d46fcecde123aec5373365b24e286f16d888438708d82182 | 1 | OK |
| [whitepaper_2025_bankruptcy_breakdown_b1_1_61](https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/excel/b1_1_61.xlsx) | 200 | 21951 | c727f8c996149743bb1e600bc35d3b04933e33ce8e89fc2e8cfa54280593f76a | 1 | OK |

**再配布保留**：本GitHubは公開リポジトリ。白書掲載Excelの出所にはTSR/TDBの民間調査が含まれる。第三者権利の所在・具体的な再配布条件が確定するまでは元のXLSXをGitHub mainにコミットしない（Actions実行内で一時取得のみ）。原本の提供URL、取得日時JST、SHA256、表の寸法・冒頭セルによって再現性を確保。明確に許諾が判明した後だけ原本を保管する。

最新の中小企業庁「倒産の状況」月別XLSXと、2025白書の倒産件数・休廃業/解散の年次出典Excelは**異なる刊行物**。暦年・年度を混同せず、企業倒産と休廃業/解散も統合しない。

一次URL・監査JSON：data/metadata/c04/c04_original_official_workbook_structural_audit_20261201.json
行政への照会なし、統計分析なし。
