# H01：人口動態統計の全国月別確定死亡数96セル原表照合

記録日時（日本時間）：2026-12-01T12:50:27+09:00

公式原本：https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040502537&fileKind=1
統計表：https://www.e-stat.go.jp/dbview?sid=0003411651
配布年次：2025年版。2017～2024暦年を同一原本から抽出。SHA256：282c778f438725ade2170ff290584b5f53365ee3ad02d5bc0fbfabfc26c44d40

死亡数行の月別12セル×8年＝96件。重複年月0、欠けた月0、各年の12月合計と同じ表の年計8/8一致。
後続の人口千対死亡率は抽出しない。死亡月と受理月を同一視しない。
2017年は政府が掲示する都道府県報告漏れの再集計済み2025年版を利用。
2026-11-19訂正は死亡上巻5-3表の告知であり、本5-4表の訂正とはしない。

原CSV：data/raw/mortality/h01/h01_estat_5_4_000040502537_csv_primary.csv
転記：data/metadata/h01/h01_estat_confirmed_allcause_2017_2024_monthly_20261201.csv
監査：data/metadata/h01/h01_estat_confirmed_allcause_2017_2024_monthly_20261201.json

この検査は原資料のセル転記と同表内の整合性確認であり、別の独立ソースの数値確認・超過死亡推定・疫学分析は実施していない。
正式研究分析は保留。行政機関への照会なし。
