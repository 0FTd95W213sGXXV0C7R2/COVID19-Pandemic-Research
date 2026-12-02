# C07・H04・H05 原資料追加調査・比較可能性監査

記録日時（日本時間・JST）：2026-12-03T08:34:48+09:00

**研究位置づけ**：ユーザーが論文を執筆し、研究上の最終判断を行う。研究補助者は原資料発見、転記、出典照合、研究候補提示を実施。既存の最上位計画、27領域、HOLD、統計分析停止を変更せず、ユーザーの明示的な指示なしに分析・結論の代筆を行わない。

## 1. 新規の機械可読な転記データ

- [C07 文化庁世論調査：直接鑑賞経験の年度別回答割合（6観測年）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/c07_culture_direct_attendance_2019_2024_20261203.csv)
- [H04 介護給付費等実態統計：年度別実受給者数・単月受給者数（8指標行）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/curated/public_source_transcriptions/h04_care_beneficiaries_2021_2024_20261203.csv)
- [出典メタデータ（原本ダウンロード可否と未了の区別）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/data/metadata/research_management/c07_h04_h05_public_source_gate_20261203.json)
- [Consensus原文保存（19文献・全引用マーカー維持）](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/consensus/20261203_C07_H04_H05_multidisciplinary_consensus_verbatim.md)、[原研究スレッド](https://consensus.app/search/japan-covid-19-cultural-participation-arts-social-/3P7VKkIuSbK1RGA4BZvSKA/)

本成果物のCSVは官公庁の表示値の**転記**。公的サイトのPDF/CSVの原バイナリを取得したという意味ではない。個別の転記元URL・抽出方法・未解決の選択肢改定を行単位で残した。

## 2. C07 文化・地域生活

文化庁原資料：令和元～3年度表が収録された[文化庁政策審議資料（PDF）](https://www.bunka.go.jp/seisaku/bunkashingikai/seisaku/20/08/pdf/93863102_05.pdf)、令和2～6年度の[世論調査の推移（文化庁・PDF、p.3）](https://www.bunka.go.jp/seisaku/bunkashingikai/seisaku/23/01/pdf/94236901_13.pdf)。後者はスクリーンショットで数値・脚注を独立確認。2019年値は前者の検索可能な表テキスト・文化庁[政策解説](https://www.bunka.go.jp/prmagazine/rensai/news/news_009.html)で確認したが、前者PDFスクリーンショット取得失敗のため独立視覚確認は未完。

| 調査年度 | 直接鑑賞した成人（％） | しなかった成人（％） | 分からない（％） | 公表標本 n |
|---:|---:|---:|---:|---:|
| 2019 | 67.3 | 29.8 | 2.9 | この資料では未確定 |
| 2020 | 41.8 | 55.2 | 3.0 | 3,000 |
| 2021 | 39.7 | 60.3 | 設定なし／不明 | 20,006 |
| 2022 | 52.2 | 47.8 | 設定なし／不明 | 3,000 |
| 2023 | 45.3 | 54.7 | 設定なし／不明 | 24,996 |
| 2024 | 43.1 | 56.9 | 設定なし／不明 | 25,000 |

**定義上の重要な断絶**：文化庁自身が、令和3年度（2021年度）調査以降、回答選択肢から「分からない」を削除したと注記。2020年度n=3,000、2021年度n=20,006、2022年度n=3,000、2023年度n=24,996、2024年度n=25,000で調査設計・回答者数が変化。単純な年次差は選択肢・調査設計差を含み得る。変化率の統計分析は実施しない。

同じ文化庁PDFでは、**直接鑑賞していない人だけ**に質問したCOVID関連「公演・展覧会中止又は外出控え」の割合は、2020年度56.8%、2021年度37.6%、2022年度29.0%、2023年度9.1%、2024年度3.8%。**これらは全国成人全体を分母とする割合でも、政策による中止率でもない。** 重複回答可の設問なので理由ごとの比率を足し算しない。

文化庁[令和2年度世論調査の公表ページ](https://www.bunka.go.jp/koho_hodo_oshirase/hodohappyo/93041901.html)：調査対象全国18歳以上の日本国籍を有する者3,000人、調査日2021-01-29～2021-02-01、ウェブパネル調査。非回答バイアス・想起バイアス・日本国籍限定を確認するまで一般化を控える。

文化庁[文化芸術活動の担い手に対する調査](https://www.bunka.go.jp/koho_hodo_oshirase/hodohappyo/92738101.html)：2020-09-30～2020-10-13、有効回答17,196件、文化団体を通じた周知とLINE/公式フォームの自発回答。芸術家、舞台・制作・技術スタッフ等を対象とし、全国の職業人口を代表する確率標本ではない。

文化庁[文化的鑑賞機会と生活実感についての政策解説](https://www.bunka.go.jp/prmagazine/rensai/news/news_010.html)：鑑賞機会と楽しみ・幸福感・支出・交流の自己申告上の関係、および家計調査からの関連支出項目を紹介。自己申告の変化を臨床的健康効果と同一視しない。文化的活動の権利、公平な代替機会へのアクセス、政策の比例性は研究者と共に検討する倫理的問いであって、ここでは結論を確定しない。

## 3. H04 高齢者・障害者・介護サービス利用

厚労省[2024年度介護給付費等実態統計（PDF、pp.1–3）](https://www.mhlw.go.jp/toukei/saikin/hw/kaigo/kyufu/24/dl/11.pdf)：原PDF本文とスクリーンショットで用語・数値を照合。対象は**介護保険の請求・審査データ**であり、高齢者の人口全体、フレイル人数、施設への面会を測るものではない。「年間累計受給者数」と「年間実受給者数」は異なる。

**表1 年間実受給者数（全国・全体、単位：千人）**

| 2021年度 | 2022年度 | 2023年度 | 2024年度 |
|---:|---:|---:|---:|
| 6,381.7 | 6,524.4 | 6,632.0 | 6,754.0 |

同資料の脚注によれば、年間実受給者数は4月～翌3月に1回以上受給した者の人数であり、同一人の複数利用は原則1人として計上する一方、**期間中に被保険者番号が変わった場合は別受給者として計上**。年間累計受給者数は審査月別受給者数の単純合計であり、実受給者数の代わりに使ってはならない。また2024年度の審査対象月は2024年5月～2025年4月となる。

厚労省[2024年12月審査分月報（PDF、p.1）](https://www.mhlw.go.jp/toukei/saikin/hw/kaigo/kyufu/2024/dl/202412_gaiyou.pdf)：介護予防サービス受給者数963.0千人（2023年12月910.4千人）、介護サービス受給者数4,795.0千人（同4,709.0千人）。**審査月はサービス実施月と一致すると限らず、介護予防と介護サービスには月途中の区分変更があるため安易に合算不可**。月報を年度実人数と同一系列に結合してはならない。

2018年5月審査分からの統計対象・介護保険総合DBへの移行も[e-Stat当局解説](https://www.e-stat.go.jp/stat-search?kikan=00450&page=1&toukei=00450049)に明記。2017年値との時系列接合をする場合は旧統計と新統計の差を別監査。制度利用数の推移を感染政策の効果と認定しない。H04は介護利用だけでなく、身体活動・フレイル・孤立・障害者への配慮を含むため、**本データだけでH04を完遂したとはしない**。

## 4. H05 母子保健・予防：公式ダウンロード先の同定（数値は未取得）

[e-Stat「地域保健・健康増進事業報告」2024年度・地域保健編・保健所編・母子保健3](https://www.e-stat.go.jp/index.php/stat-search/files?cycle=8&iroha=17&layout=datalist&page=1&result_page=1&stat_infid=000040423344&tclass1=000001241336&tclass2=000001241337&tclass3=000001241340&tclass4val=0&toukei=00450025&tstat=000001030884)。政府統計コード **00450025**、厚生労働省、公開日時**2026-03-17 14:00**、対象年度2024年度、保健所が実施した妊産婦及び乳幼児の健康診査受診**実人員と延人員を別列**に掲載、委託分も区別。現時点ではページの存在・対象・公開日時のみ直接確認し、CSVファイル本体・数表の値の取得は**未実施**。受診延人員は複数回健診を含むため実人員と合計・置換不可。自治体・委託・対象年齢階級の定義も照合要。

地域保健の妊産婦健診、母子健康手帳、乳幼児健診、予防接種、公的調査の網羅性はまだ未監査であり、政策と実受診減少の因果関係は未定。

## 5. Consensusで確認した原著候補

[学際レビューの全文・19本の書誌](https://github.com/0FTd95W213sGXXV0C7R2/COVID19-Pandemic-Research/blob/main/docs/consensus/20261203_C07_H04_H05_multidisciplinary_consensus_verbatim.md)。Consensusレビューは2026-12-03 JSTに受信。**19本が全てパンデミック効果を直接検証した研究ではない**。特に2016–2019年のJAGES/ELSA、高リスク妊産婦の基礎研究、COVID外のNIPT研究などは背景資料として区別。

優先して原著全文で再照合する候補：
- Yamaoka et al. (2021). *Association between Children’s Engagement in Community Cultural Activities and Their Mental Health during the COVID-19 Pandemic*. DOI [10.3390/ijerph182413404](https://doi.org/10.3390/ijerph182413404)。C07/H03、足立区小学6年生、横断研究。交絡・自己申告・標本選択を確認。
- Toyama et al. (2024). *Associations between Difficulty in Accessing Maternal and Child Health Services and Stress Responses among Mothers Raising Young Children during the COVID-19 Pandemic in Japan*. DOI [10.3390/nursrep14010039](https://doi.org/10.3390/nursrep14010039)。H05/H02、医療アクセスと母親ストレスの関連。横断・逆因果の懸念。
- Ojio et al. (2022). *The Association between Types of COVID-19 Information Source and the Avoidance of Child Health Checkups in Japan*. DOI [10.3390/ijerph19159720](https://doi.org/10.3390/ijerph19159720)。H05/B02、受診回避と情報経路。観察研究で情報接触の因果性は不確定。
- Sasaki et al. (2021). *Associations between Socioeconomic Status, Social Participation, and Physical Activity in Older People during the COVID-19 Pandemic*. DOI [10.3390/ijerph18041477](https://doi.org/10.3390/ijerph18041477)。H04/X01、地域偏りあり。
- Watanabe et al. (2024). *Effects of Changes in Frequency of Going Out during the COVID-19 Pandemic on ikigai and Mental Health in Middle-Aged and Older Adults in Japan*. DOI [10.1007/s10823-024-09504-x](https://doi.org/10.1007/s10823-024-09504-x)。H04/H02、回答者の健康状態と外出頻度の逆因果を注意。

**倫理的論点（議論待ち）**：感染症抑制に資した措置の必要性・比例性を評価する際、鑑賞機会の喪失、家族・ケアラーの負担、保健サービスへのアクセス、子どもの文化・社会参加、代替手段の有無や公平性を考慮すること。個々の政策が各損失を何人に引き起こしたかは、現資料では判定できない。

## 6. HOLDと次の取得確認ゲート

- C07：2020→2021年度の回答選択肢変更と標本サイズの違い、2019年PDFのスクリーンショット未回収を**HOLD**。本論で推移を図示する前に原調査票を監査。
- H04：年間実受給者と年間累計受給者、審査月とサービス月、年度と暦年、2018年調査制度改訂を混同しない。介護利用はフレイル・孤立の直接代理ではない。
- H05：e-Statの表IDは確認したが2024年度生数表未取得。2017–2024比較には年齢、対象自治体、受診実・延、委託、登録・報告法の監査が先。未取得データを採録済みとしない。
- Consensus：完成した論文名・DOIの候補台帳であり19本を全て原著全文確認済みとしない。先行研究の効果量は本研究の独自分析結果ではない。
- 最上位27領域収集・元HOLD・新規統計解析停止は**不変更**。論文の本文、要旨、結論は執筆しない。
