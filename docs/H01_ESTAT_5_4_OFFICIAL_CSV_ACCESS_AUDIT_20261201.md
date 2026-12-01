# H01 e-Stat死亡上巻5-4表：公式ファイルの直取得検査

記録日時（日本時間）：2026-12-01T12:48:20+09:00

公式DB表：https://www.e-stat.go.jp/dbview?sid=0003411651
公式ファイル配布ID：000040502537  https://www.e-stat.go.jp/stat-search/files?kikan=00450&layout=dataset&stat_infid=000040502537

## 取得試験
- csv_primary: HTTP 200、bytes 6090、CSV形式確認 True、SHA256 282c778f438725ade2170ff290584b5f53365ee3ad02d5bc0fbfabfc26c44d40、error None、URL https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040502537&fileKind=1

原CSVバイト保存：data/raw/mortality/h01/h01_estat_5_4_000040502537_csv_primary.csv
SHA256：282c778f438725ade2170ff290584b5f53365ee3ad02d5bc0fbfabfc26c44d40
表番号とデータ対象年はまだ照合していない。

e-Stat APIでのDB表取得は原則appIdが必要。API ID不要の公式公開ファイルと、API認証が必要なDBを区別する。
2026-11-19の訂正対象は2024年『死亡 上巻5-3表』であり、本件5-4表の訂正と混同しない。
2017年の報告漏れに関する過年度再集計は別途版確認が必要。
2017～2024の月次死亡件数96セル、年計8セルを検証完了とは断定しない。
行政機関への照会なし、統計分析なし、原数値の正式採用保留。
