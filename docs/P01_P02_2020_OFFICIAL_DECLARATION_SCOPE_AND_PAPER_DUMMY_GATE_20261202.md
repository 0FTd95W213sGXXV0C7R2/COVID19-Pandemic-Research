# P01・P02：2020年緊急事態宣言の県別適用と原著ダミーの分離監査

**照合・記録時刻（日本時間）：2026-12-02T15:23:33+09:00**

対象はP02原Excelがカバーする**2020-01-06～2020-06-28**に重なる政策イベントのみ。厚生労働省等の一般解説を優先せず、[内閣感染症危機管理統括庁の旧政策・宣言の原文リスト](https://www.caicm.go.jp/citizen/corona/emergency.html)と[内閣府公式白書](https://www8.cao.go.jp/shougai/whitepaper/r03hakusho/zenbun/h2_01_02.html)、[消防庁白書](https://www.fdma.go.jp/publication/hakusho/r2/topics2/56714.html)、[Watanabe・Yabu (2021)論文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)を照合。**日本全国の政策強度（P01）と県別の法的適用（本台帳）は別概念。**

## 1. 2020年4～5月の政府原文ベースの宣言区域スナップショット

| 政府発出日 | 変更内容 | 発出後の対象地域 | 対象数 | 当該回の追加／解除 |
|---|---|---|---:|---|
| 2020-04-07 | 新規宣言・7都府県 | 埼玉県、千葉県、東京都、神奈川県、大阪府、兵庫県、福岡県 | 7 | 追加7／解除0 |
| 2020-04-16 | 全国47都道府県へ拡大 | 全国47都道府県 | 47 | 追加40／解除0 |
| 2020-05-04 | 対象区域変更なし・期限5月31日へ延長 | 全国47都道府県 | 47 | 追加0／解除0 |
| 2020-05-14 | 39県解除・8都道府県が残存 | 北海道、埼玉県、千葉県、東京都、神奈川県、京都府、大阪府、兵庫県 | 8 | 追加0／解除39 |
| 2020-05-21 | 3府県解除・5都道県が残存 | 北海道、埼玉県、千葉県、東京都、神奈川県 | 5 | 追加0／解除3 |
| 2020-05-25 | 全国解除 | なし | 0 | 追加0／解除5 |

それぞれの**原公表文（政府公開一覧のリンク）**：
- 2020-04-07：[declaration](https://www.caicm.go.jp/news/pdf/kinkyujitai_sengen_0407.pdf)
- 2020-04-16：[expansion](https://www.caicm.go.jp/news/pdf/kinkyujitaisengen_gaiyou0416.pdf)
- 2020-05-04：[deadline_extension](https://www.caicm.go.jp/news/pdf/kinkyujitaisengen_gaiyou0504.pdf)
- 2020-05-14：[partial_release](https://www.caicm.go.jp/news/pdf/kinkyujitaisengen_gaiyou0514.pdf)
- 2020-05-21：[partial_release](https://www.caicm.go.jp/news/pdf/kinkyujitaisengen_gaiyou0521.pdf)
- 2020-05-25：[complete_release](https://www.caicm.go.jp/news/pdf/kinkyujitaisengen_gaiyou0525.pdf)

2020-05-04は**期間延長**であり、この時点の都道府県対象数は変化しない。2020-05-14に解除された39県、5/21の3府県、5/25の5都道県は、各段階の残存区域の集合差から再現可能。ただしこれは**公的文書上の発出日ごとの区域**であって、各県の店別要請／罰則／人流・行動を示す日次系列ではない。

## 2. P02原著が定義するイベント変数族（列名との紐付けは別ゲート）

| 原著§ | 概念 | 定義が確認できた部分 | 依然として未確定 |
|---|---|---|---|
| §4.3.2 | *State of Emergency* | 緊急事態宣言が該当都道府県に適用されている日の県別ダミー | 原Excelのどの列に厳密に対応するか |
| §4.3.2, §5.1 | *State of Emergency Announcement*（開始） | 4/7、4/16発表の各翌日4/8、4/17以降、全県共通で1になる段階ダミー2系列 | `emerg_start1/2` 等の番号との一意対応 |
| §4.3.2, §5.1 | *State of Emergency Announcement*（解除） | 5/14、5/21、5/25発表の各翌日5/15、5/22、5/26以降、全県共通で1になる段階ダミー3系列 | `emerg_end1/2/3` 等の番号との一意対応 |
| §4.3.1 | *School Closure* | 各県で休校が実施されている期間。3/2からは北海道を除く県で実施（再開日は県により異なる） | 県別開始・再開日、`close_start`・`close_end`の対応 |
| §4.3.1 | *School Closure Announcement* | 2/27政府要請の翌日2/28から北海道を除く県で1となる情報ダミー | `close_starta`等の列への厳密対応 |

**原Excelの政策関連原列10本**：`emerg_start`, `emerg_end`, `close_start`, `close_starta`, `close_end`, `emerg_start1`, `emerg_start2`, `emerg_end1`, `emerg_end2`, `emerg_end3`。

論文がイベント変数を定義していても、上記の**Excel原列それぞれの数値転換・発効日・番号付けを実測したわけではない**。列名から推定して「定義済み」に昇格させない。例外・都道府県独自の学校休校政策も未検証。

原著の§5.1で説明される4/7発表に対する全国共通の説明変数の例は、**4/8以降に1**であり、「7都府県の法的適用開始日が4/7」という別の変数とは異なる。2020-05-04の「5月31日までの延長」は政府史料には存在するが、原著が説明する「開始2本・解除3本」の発表ダミーに6本目として追加しない。

## 3. 既存原表の構造検証と公開コード探索の判定

- 前段のFigshare v1の原Excelは **47県×175日＝8,225行、20列**、原列名の既存台帳照合は20/20一致、原ファイルハッシュ `d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61`（既存監査記録）。
- 著者公開の[Figshare v1の掲載ファイル](https://figshare.com/articles/dataset/Japan_s_Voluntary_Lockdown/14658618)、[論文のData Availability Statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/#sec031)ではExcel原表の存在を確認。Firecrawlで著者名・研究名・`emerg_start1`・Excel名・replication code等の組合せを複数検索したが、今回調べた公開資料では当該原Excel列名と番号を**直接裏付ける公開スクリプトは発見できなかった**。これは「コードは存在しない」との証明ではない。
- **研究上の代替**：実証不能な元Excel列の再命名・補完をせず、内閣府・内閣感染症危機管理統括庁の原資料から独立した「公示・法的対象区域スナップショット」と原著が明記する「発表の翌日からの情報ダミーの概念」を分けて利用する。両者を自動連結しない。

## 4. QA / 採用ゲート

| 検証 | 結果 |
|---|---|
| 47都道府県の重複 | 0 |
| 2020政策イベント | **6件（うち5件区域変更、1件期間延長）** |
| 発出後の対象区域数 | **7→47→47→8→5→0** |
| 段階ごとの追加対象数 | **7、40、0、0、0、0** |
| 段階ごとの解除対象数 | **0、0、0、39、3、5** |
| 原著の緊急事態宣言の発表ダミー | **開始2・解除3の概念確認** |
| 原Excel各列のダミー対応 | **10列ともHOLD** |
| 原データ変更 | **0件** |
| 統計解析／変数結合／因果推定 | **未実施・未許可** |

機械可読の監査JSON：[data/metadata/research_management/p01_p02_2020_official_declaration_dummy_gate_20261202.json](../data/metadata/research_management/p01_p02_2020_official_declaration_dummy_gate_20261202.json)。既存P01・P02総合クロスウォーク：[p01_p02_source_column_definition_gate_20261202.json](../data/metadata/research_management/p01_p02_source_column_definition_gate_20261202.json)。2021年以降の全国・県別適用系列や都道府県ごとの具体的な要請は**別資料の照合が必要**。
