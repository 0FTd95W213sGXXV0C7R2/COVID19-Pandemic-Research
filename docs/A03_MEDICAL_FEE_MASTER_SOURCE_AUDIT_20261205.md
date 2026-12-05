# A03 医科診療行為マスター（レセプト電算処理用）取得監査

記録日時：2026-12-05 11:51:56 JST

## 1. 目的と研究計画上の位置付け

最上位正本 `docs/RESEARCH_DATA_ACQUISITION_EXPANDED_PLAN_20261129.md` と権限文書 `docs/RESEARCH_PLAN_AUTHORITY.md` に従い、A03-01 PCIおよびA03-02脳血管内治療の診療報酬区分（Kコード）とレセプト電算処理システム用医科診療行為コードを年度別に対応付けるため、公式マスターの配布履歴を調査した。

K546等の診療報酬点数表コードと、医科診療行為マスターのレセプト電算処理用コードは別の識別子である。両者を同一コードとして扱わない。NDB表に記載されたコードと医科診療行為マスターの有効期間・名称・診療行為コードを照合してから対応表を作成する。

## 2. 公式配布元の確認

医療情報基盤・診療報酬審査支払機構（DX審査支払機構）の「基本マスター」ページは、レセプト電算処理システム用の基本マスターを提供し、全件ファイルは厚生労働省の診療報酬情報提供サービスと同一ファイルであると説明している。

公式配布案内：
https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/index.html

厚生労働省・診療報酬情報提供サービス：
https://shinryohoshu.mhlw.go.jp/shinryohoshu/

## 3. 年度別アーカイブの所在・配布情報

| マスター区分 | 最終更新日（掲載ページ） | 全件件数 | 公式ZIP URL | ページ上の状態 |
|---|---:|---:|---|---|
| 平成30年 | 2019-09-06 | 7,547 | https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/h30/kihonmasta_01.files/s_ALL20190906.zip | 所在確認 |
| 令和元年 | 2020-03-06 | 7,557 | https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r01/kihonmasta_01.files/s_ALL20200306.zip | 所在確認 |
| 令和2年 | 2022-02-18 | 8,735 | https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r02/kihonmasta_01.files/s_ALL20220218.zip | 所在確認 |
| 令和4年 | 2024-05-17 | 8,971 | https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r04/kihonmasta_01.files/s_ALL20240517.zip | 所在確認 |
| 令和6年 | 2026-05-01 | 10,192 | https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r06/kihonmasta_01.files/s_ALL20260501.zip | 所在確認 |

注意：
- これは各アーカイブページの「全件マスター」掲載情報であり、診療年度ごとのNDB対象期間と自動的に一致することを意味しない。
- 各ZIPの全件件数はマスター全体の件数であり、対象Kコードの件数ではない。
- 令和6年ページは2024年度改定系列のアーカイブで、最終更新日が2026年である。2024年当初のスナップショットとして使う場合は、更新履歴と改定分を再構成する必要がある。
- 令和2年ページも2020年当初の静的スナップショットではなく、2022-02-18までの改定を含む掲載版である。2019～2024年のNDB診療期間に対応する有効日を別途確認する。

## 4. 公式ページから確認した重要な仕様

- 基本マスターの仕様説明書（令和8年版）とファイルレイアウトが別途公開されている。
- 医科診療行為マスターには全件ファイルと改定分ファイルがある。
- 改定分は日付ごとにCSVと変更内容PDFが掲載される。
- 全件ファイルは診療報酬情報提供サービスと同一ファイルと説明されている。
- したがって、年度別比較では全件ファイルだけでなく、対象診療日に有効な改定分の履歴を追跡する必要がある。

仕様・アーカイブ案内：
https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/index.html

## 5. 原本取得・解析の実行状況

| 工程 | 状態 | 根拠 |
|---|---|---|
| 公式配布元の特定 | PASS | DX審査支払機構および厚労省サービス |
| 平成30年～令和6年のアーカイブページ確認 | PASS | 年別公式ページ |
| 全件ZIPの直接URL特定 | PASS | 各公式ページのリンク |
| ZIP本体のダウンロード | FAIL / 未取得 | Web取得ツールでZIP URLアクセス不可、実行環境のダウンロードも失敗 |
| ZIP形式・内部ファイル名の検証 | 未実施 | バイト列未取得 |
| SHA-256 | 未実施 | 原本未取得 |
| CSV列レイアウト確認 | 未実施 | 原本未取得 |
| K546～K549の医科診療行為コード抽出 | 未実施 | 原本未取得 |
| K550・K550-2のコード抽出 | 未実施 | 原本未取得 |
| K178・K178-4のコード抽出 | 未実施 | 原本未取得 |
| 有効期間・改定履歴の再構成 | 未実施 | 改定CSVと全件原本の解析が必要 |
| NDB個票・集計表との照合 | 未実施 | マスター抽出後に実施 |

## 6. コード対応表の作成仕様（次工程）

対象ごとに以下の列を持つ監査台帳を作成する。
1. 診療報酬点数表コード（例：K546）
2. レセプト電算処理用医科診療行為コード
3. マスター上の診療行為名称
4. 入院／入院外等の区分
5. 点数・算定単位（必要な場合）
6. 有効開始日・有効終了日
7. 収載マスター名・版・掲載更新日
8. 変更CSV・通知の根拠
9. NDB原表の年度・表名・掲載コード
10. 照合結果（PASS / PARTIAL / HOLD）と理由

診療報酬点数表コードは親区分・枝番・年度途中の改定を保持し、同一名称であることだけを根拠にコードを統合しない。K178とK178-4も別区分として扱う。

## 7. 現時点の判定

**公式配布経路・年度別アーカイブの所在確認：PASS。医科診療行為コードの実抽出・年度対応確定：HOLD。**

現時点で対象レセプト電算コードを確定していない。検索結果や民間サイトのコード表示を公式マスター抽出の代替にしない。原本取得、SHA-256、CSV抽出、変更履歴確認が終わるまでA03のコード対応表および統計分析は確定しない。

## 8. 公式出典

- DX審査支払機構「基本マスター」：https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/index.html
- 平成30年 医科診療行為マスター：https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/h30/kihonmasta_01.html
- 令和元年 医科診療行為マスター：https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r01/kihonmasta_01.html
- 令和2年 医科診療行為マスター：https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r02/kihonmasta_01.html
- 令和4年 医科診療行為マスター：https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r04/kihonmasta_01.html
- 令和6年 医科診療行為マスター：https://www.hpdx.or.jp/seikyushiharai/tensuhyo/kihonmasta/r06/kihonmasta_01.html
- 厚労省 診療報酬情報提供サービス：https://shinryohoshu.mhlw.go.jp/shinryohoshu/
