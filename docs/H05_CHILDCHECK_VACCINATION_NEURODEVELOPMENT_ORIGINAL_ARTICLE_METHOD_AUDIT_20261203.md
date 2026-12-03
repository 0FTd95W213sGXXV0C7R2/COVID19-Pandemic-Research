# H05：予防医療・乳幼児発達への感染症流行期影響を扱う原著の全文方法論監査

**日本時間記録：2026-12-03T09:28:38+09:00**。公表論文の方法・結果の原著確認。独自の計算、母集団への外挿、政策因果効果の推定は行わない。

## Aizawa et al., Vaccine 2021 [Aiz21] — Undermind PDF全文確認

- [Changes in childhood vaccination during the coronavirus disease 2019 pandemic in Japan](https://doi.org/10.1016/j.vaccine.2021.05.050)。*Vaccine* 2021, 39:4006–4012。Undermind [Aiz21] PDF pp3–7、Figures 1–3とMethods、Results、Discussionを確認。Sider ScholarでもOpenAlex [W3165214199](https://openalex.org/W3165214199)として書誌・PDFリンクの所在を独立検索。
- **標本：川崎市、府中市、新潟市、長崎市**（任意に全国を代表する無作為４市ではない）。行政予防接種記録の**2016～2019年同月平均と2020年１～９月（川崎の図は８月まで）**を比較する後ろ向き観察研究。
- 計測はB型肝炎・BCG・麻疹風疹・水痘・日本脳炎・ジフテリア破傷風等の**実施接種回数（投与回数）**。**対象児数の完全な分母がなく、接種率を算出できない**。2016年のB型肝炎定期接種導入等によって比較年が不統一となる注記（Methods §2.3 PDF p3）。Hib、PCV13、DTaP-IPV等の一部を除外。
- 著者は2020年**３～４月に接種回数減少**、後にキャッチアップの傾向、年長群での影響を報告（Fig 2 PDF pp5–6）。図中のすべてのセルを数字に起こした原著表はなく、**グラフを無断デジタイズしない**。文中に出る長崎の2020年７月DT−25.2％は局所例であり日本全国の低下率でない。
- COVID-19の流行拡大、緊急事態宣言、受診時の感染懸念等が作用した可能性があっても原因を分離するデザインではない。乳児人口が2016～19年平均から変化していることも図示。欠測・適格人口分母の欠如と４市の限定、政策による減少の因果性が未確定。

## Kyono et al., BMJ Paediatrics Open 2026 [Kyo26] — Undermind PDF全文確認

- [Impact of the COVID-19 pandemic on infant neurodevelopmental outcomes](https://doi.org/10.1136/bmjpo-2025-003832) *BMJ Paediatrics Open* 2026;10:e003832。**2026年２月３日公開**。神戸市の18か月健診データによる後ろ向き出生コホート研究。Undermind [Kyo26] PDF Methods, Fig1, Tables 2–3, Discussionの原著文言を確認。
- 2014年４月１日～2020年10月31日出生71,765人から、18か月健診受診63,949人、**小児科医の発達評価済み63,703人**。主要比較は2014-04～2018-03出生41,521人と2020-04～2020-10出生5,039人。2018-04～2020-03出生17,143人は中間曝露の別系列（Results/Fig1 PDF p3）。
- 健診時の発達所見「正常以外」を異常と分類。**正常以外所見**は非流行出生群4,220/41,521（10.2％）、流行期出生群645/5,039（12.8％）。著者の単純群間OR **1.30（99％CI 1.16–1.46）**（Table 3 PDF p5）。有意味語がない割合4.8％対7.1％、OR1.52（99％CI1.31–1.78）。**調整済みORではない**。著者はサブグループ/健診時年齢層別比較を行うが、表３のORを多変量交絡調整済みと称してはいけない。
- 暴露は出生年月日による流行期**暦年コホート分類**であり、COVID感染、個別のマスク着用・行動制限・乳児健診中止など政策参加量は記録していない。流行中の健診延期を経験しやすく、主要比較の健診月齢は20.5か月対19.4か月。受診・評価を受けなかった児を除外する**選択バイアス**を検証する必要がある。
- 神戸市独自の評価項目の弁別妥当性、周産期交絡の不足、追跡して児の後日の疾病診断へ連結しない点、外的妥当性を著者自身が限界とする。**流行期の乳児発達所見の関連と特定の政策による発達障害の発生を同一視しない**。

## Sider Scholar（独立索引）

Sider Scholar OpenAlexで[Aiz21]書誌を確認。また「Japan infant health checkups COVID-19」で10件を取得し、下記は**メタデータだけ確認し本文結果を未評価**：Ojio et al., [The Association between Types of COVID-19 Information Source and the Avoidance of Child Health Checkups in Japan: Findings from the JACSIS 2021 Study](https://www.mdpi.com/1660-4601/19/15/9720)、Tsuno et al., postpartum depression and restrictions (OpenAlex W4226251162)、Kobayashi et al., virtual prenatal checkups in Japan (OpenAlex W4409697436)。未本文監査の候補には推定値を付与しない。

## Consensus状況

2026-12-03検索時、MCPが **billing-period included usage exhausted** と回答。検索結果・書誌情報を取得できず、**Consensusによる相互確認は未実施**。使用できない結果を確認済みとしない。ユーザー操作で利用枠が回復した後にのみ再実行可能。

## 領域横断の論点（解釈には研究者判断を要する）

行政H05の健診**受診率**、Aiz21の**予防接種実施回数**、Kyo26の**健診受診者における発達所見**は単位・分母・年齢・地理・時点が異なる。いずれも因果的な個別政策の効果ではない。原資料の改善や代替案を扱う場合、３系列を別々のアウトカムとして管理。
