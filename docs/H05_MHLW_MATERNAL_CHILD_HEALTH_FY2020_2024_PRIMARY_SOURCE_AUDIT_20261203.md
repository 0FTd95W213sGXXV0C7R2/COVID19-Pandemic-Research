# H05 母子保健の原資料・先行研究監査（2026年12月3日）

記録日時（日本時間・JST）：2026-12-03T08:41:02+09:00

**権限境界**：論文執筆・研究判断はユーザー本人。研究補助者は一次資料収集、原表の転記と照合、先行研究の検証のみ実施。新規分析・因果推論・論文原稿の代筆なし。最上位計画・27領域・既存HOLDは不変更。

## 1. 正式に目視した原表と転記ファイル

原本：[厚生労働省「令和6（2024）年度地域保健・健康増進事業報告の概況 II 結果の概要」](https://www.mhlw.go.jp/toukei/saikin/hw/c-hoken/24/dl/kekka1.pdf)、印刷ページ2・3／PDFの0-based 0・1。表1～4をPDF抽出テキストと視覚スクリーンショットで独立照合した。元PDFの原バイナリは本リポジトリに保存していない。

公表値転記：[H05 母子保健 原表170セルCSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/h05_mhlw_mch_health_checkups_fy2020_2024_published_table1_4_20261203.csv)、[出典とHOLDの機械可読台帳](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/research_management/h05_mhlw_fy2020_2024_primary_source_gate_20261203.json)。34の原表行と2020～2024年度の5年分で170表示値。すべて当局が既に公表した値の転記。新規統計分析・補間・年差計算ではない。

**測定上の重要な注意点**：受診率は「一般健康診査受診実人員／健康診査対象人員×100」。計数不詳の市区町村を除く当局公表値である。年度と暦年を混同せず、受診実人員と延人員、一般と精密、妊娠届出者と健診受診実人員を合算・相互の分母に使用しない。2020年度は感染拡大前ベースラインではない。

### 厚生労働省原表の一部をそのまま掲示（未推計）

| 公表項目 | 2020年度 | 2021年度 | 2022年度 | 2023年度 | 2024年度 |

|---|---:|---:|---:|---:|---:|

| 妊娠届出総数（人） | 867,510 | 831,824 | 790,417 | 750,992 | 736,562 |

| 妊婦一般健康診査の受診実人員（人） | 1,094,937 | 1,058,415 | 1,001,298 | 956,635 | 916,653 |

| 産婦一般健康診査の受診実人員（人） | 455,705 | 502,874 | 529,819 | 542,095 | 562,997 |

| 乳児3～5か月一般健康診査の受診実人員（人） | 848,634 | 807,451 | 777,472 | 735,706 | 699,258 |

| 乳児3～5か月一般健康診査の当局公表受診率（％） | 94.0 | 95.4 | 96.1 | 96.1 | 95.9 |

| 1歳6か月児一般健康診査の当局公表受診率（％） | 95.2 | 95.2 | 96.3 | 96.9 | 96.8 |

| 3歳児一般健康診査の当局公表受診率（％） | 94.5 | 94.6 | 95.7 | 96.0 | 96.4 |

**比較HOLD**：乳児1～2か月健診は2024年度の受診実人員が2023年度の値と大きく異なる。対象自治体・対象者・制度・公表様式の変更の有無を未検証。母数不明自治体を除いた公表率を全国完全悉皆率と呼ばない。2017～2019年度の同定義資料は未取得。

## 2. 最細粒度の公的原CSVに関する追加調査

- [e-Stat 2024年度市区町村編 表5（都道府県・政令市等）](https://www.e-stat.go.jp/index.php/stat-search/files?cycle=8&iroha=17&layout=datalist&page=1&stat_infid=000040423443&tclass1=000001241336&tclass2=000001241337&tclass3=000001241341&tclass4val=0&toukei=00450025&tstat=000001030884) ID 000040423443

- [e-Stat 2024年度市区町村編 表6（市区町村別）](https://www.e-stat.go.jp/index.php/stat-search/files?cycle=8&iroha=17&layout=datalist&page=1&result_page=1&stat_infid=000040423444&tclass1=000001241336&tclass2=000001241337&tclass3=000001241341&tclass4val=0&toukei=00450025&tstat=000001030884) ID 000040423444

- [e-Stat 2024年度市区町村編 表8-3（1歳6か月・3歳健康診査結果）](https://www.e-stat.go.jp/index.php/stat-search/files?cycle=8&layout=datalist&month=0&stat_infid=000040423451&tclass1=000001241336&tclass2=000001241337&tclass3=000001241341&tclass4val=0&toukei=00450025&tstat=000001030884&year=20241) ID 000040423451

上の3表は公式配布画面で存在・統計主体・2024年度を確認。表5・表6の実人員／延人員、自治体単位の対象区分と、表8-3の法定健診群を混同しない。

e-Statの直接ダウンロード（file-download?fileKind=1&statInfId=000040423443）を試みたがアクセスできず、コンテナからの公的サイトDNS解決も失敗。**自治体別生CSVと原バイナリのSHA-256はまだ未取得**。行政数表の実数が本報告の全国概要で部分取得済みであることと、元の自治体別CSV未取得を分けて記録。

## 3. Consensus原著・学際研究の収集（書誌・方法）

[Consensusの完成レポート原文と全引用マーカー](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/consensus/20261203_H05_CHILD_MATERNAL_ACCESS_PRIMARY_STUDIES_CONSENSUS_VERBATIM.md)、[Consensus元スレッド](https://consensus.app/search/for-japanese-covid-19-empirical-ethics-research-id/8uxZEz3KTAmx1XUrfrzEbw/)。引用文献11本を独立して分類。本文全文取得APIは接続プラン制限でアクセス不可。書誌台帳＝全原著の全文精査済み、ではない。

- Aizawa et al. 2021 [Vaccine, DOI 10.1016/j.vaccine.2021.05.050](https://doi.org/10.1016/j.vaccine.2021.05.050)：2016～2019年と2020年の国内4都市の小児定期接種数に関する観察研究。地域選択と季節・対象年齢の交絡に注意。全国悉皆の母子健診行政統計ではない。

- Ojio et al. 2022 [IJERPH, DOI 10.3390/ijerph19159720](https://doi.org/10.3390/ijerph19159720)：JACSIS 2021のオンライン横断研究、母親が健診を控えたという自己申告と情報源の関連。実際の自治体健診受診率、感染対策の直接因果効果ではない。

- Toyama et al. 2024 [Nursing Reports, DOI 10.3390/nursrep14010039](https://doi.org/10.3390/nursrep14010039)：母子保健サービスへのアクセス困難とストレスの関連。自己申告、選択バイアス、残余交絡、逆因果を要検証。

- Yamaguchi et al. 2023 [JMA Journal, DOI 10.31662/jmaj.2023-0040](https://doi.org/10.31662/jmaj.2023-0040)：日本の健診施設調査だが主に成人の人間ドック。児童母子健診の実証効果と混同しない。

- Kobayashi et al. 2025 [BMC Pregnancy Childbirth, DOI 10.1186/s12884-025-07598-w](https://doi.org/10.1186/s12884-025-07598-w)：妊婦遠隔診療の実行可能性と実地での受診維持効果を区別。残りの海外レビューは日本の個別施策の識別研究としては扱わない。

## 4. 研究倫理の検討に残す未解決事項

政策強度・法令（P01）、自発的な受診控えと人流（P02）、感染の便益（P03/E00）、都市間差・出生数・自治体差（X01）と、本H05原表値の間の因果関係は未同定。高い公式健診受診率は、非受診層の格差や母親のアクセス困難がなかったことを証明しない。一方、人数の縮小だけで感染対策の害と断定しない。

正式分析採用・HOLD解除・統計分析開始・論文本文執筆はいずれも実施していない。現時点のH05状態＝SOURCE_TRANSCRIPTION_QA_WITH_UNRESOLVED_GAPS。
