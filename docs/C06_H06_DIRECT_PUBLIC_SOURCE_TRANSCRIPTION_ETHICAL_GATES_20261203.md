# 一次資料の直接転記・研究補助監査：C06 家庭・社会／H06 その他感染症

記録日時（JST）：2026-12-03T08:30:33+09:00

**研究者による執筆・最終採否を尊重する。これは著者原稿ではなく研究補助者による出典・データ転記・限界確認台帳である。** 取得完遂を宣言せず、ユーザー指示前に統計解析・因果推論を実施しない。最上位計画 `docs/RESEARCH_DATA_ACQUISITION_EXPANDED_PLAN_20261129.md` と研究者主体READMEを優先。

## 新しい成果物

- [C06 年度別DV相談センター公式発表値の転記CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/c06_dv_support_centers_2017_2024_20261203.csv) — 2017–2024年度の8行。相談件数の総数・来所・電話・その他と、別途原頁で確認できた2020/2023/2024年度の実人員・センター数。利用可能な原表を新たに**転記**した成果であり、PDF原バイトの取得ではない。
- [H06 感染症定点調査の年度別公表値転記CSV](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/h06_annual_infectious_disease_sentinel_2017_2024_20261203.csv) — 2017–2024年×インフルエンザ/RSウイルスの16行。公的HTMLに掲載された年間報告数・定点当たり報告数を独立指標として保存。2017年RS定点当たりは公表表に「…」とあるため欠損にした。
- [監査メタデータJSON](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/research_management/c06_h06_official_transcription_gate_20261203.json)。作成日時、欠測、原資料所在、取得不能事項、文献の採録段階を記載。

## 1. C06 相談件数の定義と原資料確認

公式参照先：内閣府男女共同参画局[2024年度報告書](https://www.gender.go.jp/policy/no_violence/e-vaw/data/pdf/2024soudan.pdf) 第1頁・年次グラフ、[2020年度報告書](https://www.gender.go.jp/policy/no_violence/e-vaw/data/pdf/2020soudan.pdf) 第1頁、[2023年度報告書](https://www.gender.go.jp/policy/no_violence/e-vaw/data/pdf/2023soudan.pdf) 第1頁。[原資料一覧](https://www.gender.go.jp/policy/no_violence/e-vaw/data/01.html)。**2017–2019、2021–2022の値は2024年度報告書中の年次推移図から転記しており、各年度の原PDFを独立に全ページ検証したわけではない。**

| 年度 | DV相談センター相談件数 | 内訳整合 | 実人員（確認できた年のみ） | センター数（確認できた年のみ） |
|---:|---:|---|---:|---:|
| 2017 | 106,110 | 来所+電話+その他＝公表総数 | 未確認 | 未確認 |
| 2018 | 114,481 | 来所+電話+その他＝公表総数 | 未確認 | 未確認 |
| 2019 | 119,276 | 来所+電話+その他＝公表総数 | 未確認 | 未確認 |
| 2020 | 129,491 | 来所+電話+その他＝公表総数 | 80,579 | 296 |
| 2021 | 122,478 | 来所+電話+その他＝公表総数 | 未確認 | 未確認 |
| 2022 | 122,211 | 来所+電話+その他＝公表総数 | 未確認 | 未確認 |
| 2023 | 126,743 | 来所+電話+その他＝公表総数 | 74,135 | 313 |
| 2024 | 127,796 | 来所+電話+その他＝公表総数 | 74,640 | 317 |

**禁止解釈：** 相談件数はDVの発生件数、被害実人員、同一人に対する再相談件数の別ではない。2020年開設のDV相談プラスの実績をセンター相談件数と無批判に加算すると、新規相談経路・重複・相談票の作成基準が混在する。センター数・制度・周知方法も期間により変わる。年度は4月～翌3月。

2024年度原PDF第4頁では、障害のある被害者と把握された相談が**14,166件**、同居する未成年の子がいる実人員が**40,253人**と掲載。これらは個別の部分集計であり、全DV発生率ではない。子の項目の「虐待あり」「面前DVのみ」などはさらに定義と重複関係を照合するまで独自合計しない。調査対象は2024年度317センター。2020年度296センター、2023年度313センターであり、単純な増減率を政策影響とみなせない。

## 2. H06 感染症定点調査の原表と定義

公的原表：[国立健康危機管理研究機構・感染症発生動向調査年別一覧（定点把握）2024年版](https://id-info.jihs.go.jp/surveillance/idwr/idwr/2024/year-data/teiten/index.html)。この**公式HTML掲載表そのもの**の年次値を直接転記。データベースからダウンロードしたCSVそのものではない。

| 暦年 | インフルエンザ報告数 | インフルエンザ定点当たり | RSウイルス報告数 | RSウイルス定点当たり |
|---:|---:|---:|---:|---:|
| 2017 | 1,614,999 | 326.66 | 139,557 | 非掲載 |
| 2018 | 1,898,941 | 384.40 | 120,743 | 38.29 |
| 2019 | 1,876,083 | 379.77 | 140,093 | 44.39 |
| 2020 | 563,488 | 114.25 | 18,097 | 5.74 |
| 2021 | 1,065 | 0.22 | 226,952 | 71.98 |
| 2022 | 25,539 | 5.20 | 120,352 | 38.30 |
| 2023 | 2,311,261 | 468.53 | 145,536 | 46.35 |
| 2024 | 1,911,403 | 387.63 | 122,794 | 39.22 |

2017年のRSウイルス定点当たりは**0ではない**。原表の注記に「2018年から表示」とあり、2017年は欠測のまま維持。2017–2024年の間も定点数が年によって異なる。2025年第15週以降は[厚生労働省の説明](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/houkokusuunosuii_00007.html)にあるように定点医療機関の設置基準が変わるため、長期拡張では別途定義を確認。数値の変動は受診、検査、報告、季節、予防行動、免疫などが複合しうるので、感染対策の単独効果としない。

## 3. 学際的な原著候補・反証

1. Seposo, *Comparison of Help-Seeking Consultations for Domestic Violence Before vs During the COVID-19 Pandemic in Japan*, **JAMA Network Open** 2022;5(8):e2229421. [DOI](https://doi.org/10.1001/jamanetworkopen.2022.29421) / [PubMed](https://pubmed.ncbi.nlm.nih.gov/36040745/) / [Consensus原著書誌](https://consensus.app/papers/seposo-comparison-of-helpseeking-consultations-for/w:7ecd3e1c-5c9e-4c22-a739-1104f35784b5/)。国内47都道府県の相談利用指標を扱う研究（原著全図・モデル検証は未完）。
2. Seposo et al., *Child Abuse Consultation Rates Before vs During the COVID-19 Pandemic in Japan*, **JAMA Network Open** 2023. [DOI](https://doi.org/10.1001/jamanetworkopen.2023.1878) / [原著本文](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2802166)。2019–2021年・47都道府県の月次相談率を利用した中断時系列等。原著の全国推定は**-8.32%（95% CI -13.32%～-3.02%）**。これは「虐待そのものが減少した」証拠ではない。原著も相談を虐待実態の代理にする限界を明記。DV相談研究とは対象も制度も異なり、単純な相反とは限らない。
3. Suga, *Response to Domestic Violence During the COVID-19 Outbreak in Japan*, **Violence and Gender** 2021;8:129–132. [Consensus原著書誌](https://consensus.app/papers/suga-response-to-domestic-violence-during-the-covid19/w:0d9f5af4-5694-409e-9d1d-6bdf8175bd48/)。DV相談プラス、民間シェルター、相談体制の拡張等の社会政策を扱う。現段階では抄録確認のみ、DOI・全文は未照合。

**倫理的考察の問い（結論ではない）**：『接触・外出規制に伴う家庭内暴力リスクと、相談経路の拡大・遮断はそれぞれ何を意味するか』『児童虐待の相談減少は危害の減少か、発見機会の減少か』『制約に伴う不利益に対して行政がどのような補償・支援を行うべきだったか』『感染症予防と教育・家庭・地域生活の利益の比例性をいかに比較するか』。回答は研究者との共同検討と追加資料照合を要する。

## 4. 未了・禁止事項

- 行政PDFそのもののバイナリ取得・SHA256付与：未完了。現在の環境では一部公的ホストのファイル直接取得がネットワーク解決失敗、CSVは公式資料の**転記**にとどまる。原本が保存されたと記載しない。
- H04介護、H05母子、C03支援、C07文化、G01統治の追加原本監査は今回の対象外ではなく**未完了のまま維持**。次は各原表を優先する。
- 27領域の元データ採用・HOLD・BLOCK・取得完遂ゲート・最上位計画は一切変更しない。
- 統計解析、推計、回帰、欠測補間、原著報告の因果強度を超える断定、論文本文の代筆は行わない。
