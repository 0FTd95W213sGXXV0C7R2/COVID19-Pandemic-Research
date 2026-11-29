# 都道府県別年次病院報告のデータ辞書

- observations.csv.gz はUTF-8のCSV。原表のデータセル1個につき1行。主キーは source_path、source_row、source_column。行・列は1基準のCSVレコード座標。
- year は暦年、table は都道府県編の表番号、indicator は指標ID、unit は単位。period_kind は calendar_year（暦年集計）または june_end_snapshot（6月末時点）。
- geography_level は全国、都道府県、指定都市・特別区、または中核市。prefecture_code は全国00と都道府県01～47に付与。geography_label は表記整形後、raw_geography は整形前の名称。
- geography_relisted=1 は市・区の再掲。都道府県集計への入力は geography_level=prefecture のみ。classification_relisted=1 は病床・病院分類の見出し上の再掲。介護療養病床は療養病床と加算しない。総数・内訳・重複集計軸も併算しない。
- column_path は多段見出しの階層。data_dictionary.csv は年・表・列ごとの単位、指標、見出しの原文、および分類再掲を収録する。
- value は数値セル。raw_value は原表セル。非数値の value は空欄で、missing_reason は計数なし、非該当、不明・表章不適切などを区別する。
- quality_flag は災害注記または介護療養病床廃止の文脈。廃止フラグ付き数値は公表値を保持する。
- source_registry.csv は取得元、Git blob、SHA-256、容量、元単位、原表注記と見出しの構造識別子。
- national_comparison.csv は比較種別ごとの値と判定。比率・平均は都道府県の単純合計を対象外とする。6月末時点は全国月次の6月値と比較する。
