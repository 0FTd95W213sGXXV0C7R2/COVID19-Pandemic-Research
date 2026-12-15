# P群分析用CSV共通仕様 v1
記録日時（JST）: 2026-12-15T17:29:47.082+09:00

既存21ファイルを保持し、共通化版は data/analysis_ready/normalized/P群ID.csv に分離する。他領域を変更しない。
共通列: item_id, record_type, time_start, time_end, time_grain, geography, geography_code, geography_grain, metric, value, unit, lower, upper, interval_type, source_url, source_path, source_locator, quality, adoption, research_note, original_record_json, normalized_jst.
record_type: observation, policy_interval, policy_condition, population_proxy, published_estimate, model_context, missing_evidence.
日付不明は空欄、期間の原表現は original_record_json に保持。数値の丸め・補間なし。政策区間の終端定義は原列を参照。研究推定値を観測値に混ぜない。全件正式採用 NOT_AUTHORIZED。品質不明は NOT_ASSESSED。
接続: P01-2/8/12 は全国日次、P02-1 は都道府県日次（2020-01-06～06-28）、全国値を都道府県別独立観測として複製しない。P01-6/7 は指定期間、終端定義確認後のみ日次化。P01-20 は年次人口代理、重複人口合算不可。P01-10/22/23 は東京都限定。P01-18 は制度・対象者別、開始日不明の旧制度を遡及適用しない。P02-13/P03群は研究単位、推定量・モデル・アウトカムを区別。P03-3/4/9 は直接値なし。P03-5 はシナリオ対応未確認。P03-6 は反実仮想予測。
