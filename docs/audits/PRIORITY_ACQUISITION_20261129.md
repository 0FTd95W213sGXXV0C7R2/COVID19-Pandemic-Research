# 優先取得の初回記録

記録日時（JST）：2026-11-29T10:03:16.931+09:00

## EPI-TOYO
公式ページ https://toyokeizai.net/sp/visual/tko/covid19/ を確認。最終CSV https://toyokeizai.net/sp/visual/tko/covid19/csv/effective_reproduction_number.csv は直接取得失敗（octet-stream非対応、別経路も失敗）。
旧公開リポジトリ https://github.com/kaz-ogiwara/covid19/blob/master/data/effective_reproduction_number.csv から336日（2020-03-01～2021-01-30）を取得し data/raw/toyokeizai/legacy/effective_reproduction_number_20210130.csv に登録。重複・日次欠損・非数値なし。登録後の内容一致、Git blob SHA e0b80e7aa6c0272508c1a8ae41dde86520363cac 一致。最終版とはみなさず分析採用保留。著作権表示：東洋経済オンライン「新型コロナウイルス 国内感染の状況」制作：荻原和樹。MIT条件参照 https://github.com/kaz-ogiwara/covid19/blob/master/LICENSE 。公式ページでは2022-01-01から世代時間5日→2日、報告間隔7日、2023-05-10更新停止告知。

## POLICY-TIMING
政府の基本的対処方針 https://www.cas.go.jp/jp/seisakukaigi/novel_coronavirus/th_siryou/kihon_r_030928.pdf を特定。2021年の発出・適用・変更履歴を含む。原文照合と全期間抽出は未完了。MASTER変更なし。
