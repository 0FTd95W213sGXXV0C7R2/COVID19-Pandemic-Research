# A01 原PDF数値15,912セル：別抽出エンジンによる照合

記録日時（日本時間）：2026-12-01T11:50:58+09:00

Poppler pdftotext -bbox-layout で原PDF第1ページの数字を列位置・行位置により独立抽出し、既存PyMuPDF文字層抽出から作成された暫定CSVの6数値列と照合。

対象51週×52消防本部×6数値列＝15,912セル。実際の照合0、一致0、不一致0、PDF構造解析不能51週。

## 解析に失敗した週
- 2024-04-08: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '29'), (123.0591, '174')]
- 2024-04-15: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '34'), (123.0591, '188')]
- 2024-04-22: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '24'), (123.0591, '188')]
- 2024-04-29: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '23'), (123.0591, '225')]
- 2024-05-06: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '17'), (123.0591, '208')]
- 2024-05-13: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '2'), (91.7978, '0'), (107.4284, '23'), (123.0591, '160')]
- 2024-05-20: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '1'), (91.7978, '0'), (107.4284, '30'), (123.0591, '168')]
- 2024-05-27: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '15'), (123.0591, '161')]
- 2024-06-03: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '0'), (91.763, '0'), (107.3936, '12'), (123.0243, '175')]
- 2024-06-10: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '18'), (123.0591, '158')]
- 2024-06-17: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '18'), (123.0591, '174')]
- 2024-06-24: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '15'), (123.0591, '131')]
- 2024-07-01: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '0'), (91.763, '0'), (107.3936, '21'), (123.0243, '154')]
- 2024-07-08: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '1'), (91.7978, '1'), (107.4284, '20'), (123.0591, '202')]
- 2024-07-15: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '39'), (123.0591, '305')]
- 2024-07-22: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '2'), (91.7978, '0'), (107.4284, '41'), (123.0591, '321')]
- 2024-07-29: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '1'), (91.7978, '1'), (107.4284, '35'), (123.0591, '320')]
- 2024-08-05: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '1'), (91.7978, '0'), (107.4284, '47'), (123.0591, '299')]
- 2024-08-12: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '1'), (91.7978, '0'), (107.4284, '23'), (123.0591, '249')]
- 2024-08-19: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '25'), (123.0591, '219')]
- 2024-08-26: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '2'), (91.7978, '0'), (107.4284, '21'), (123.0591, '134')]
- 2024-09-02: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '16'), (123.0591, '159')]
- 2024-09-09: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '10'), (123.0591, '142')]
- 2024-09-16: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '2'), (91.7978, '0'), (107.4284, '25'), (123.0591, '152')]
- 2024-09-23: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '17'), (123.0591, '135')]
- 2024-09-30: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '13'), (123.0591, '119')]
- 2024-10-07: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '11'), (123.0591, '119')]
- 2024-10-14: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '14'), (123.0591, '141')]
- 2024-10-21: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '14'), (123.0591, '136')]
- 2024-10-28: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '11'), (123.0591, '105')]
- 2024-11-04: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '1'), (91.763, '0'), (107.3936, '12'), (123.0243, '96')]
- 2024-11-11: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '1'), (91.7978, '1'), (107.4284, '10'), (123.0591, '120')]
- 2024-11-18: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '1'), (91.7978, '0'), (107.4284, '15'), (123.0591, '100')]
- 2024-11-25: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '15'), (123.0591, '103')]
- 2024-12-02: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '2'), (91.7978, '0'), (107.4284, '17'), (123.0591, '118')]
- 2024-12-09: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '15'), (123.0591, '138')]
- 2024-12-16: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1672, '0'), (91.7978, '0'), (107.4284, '29'), (123.0591, '254')]
- 2024-12-23: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '1'), (91.763, '1'), (107.3936, '49'), (123.0243, '440')]
- 2024-12-30: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '0'), (91.763, '0'), (107.3936, '90'), (123.0243, '599')]
- 2025-01-06: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '3'), (91.763, '0'), (107.3936, '145'), (123.0243, '496')]
- 2025-01-13: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '7'), (91.763, '3'), (107.3936, '114'), (123.0243, '437')]
- 2025-01-20: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '2'), (91.763, '2'), (107.3936, '62'), (123.0243, '283')]
- 2025-01-27: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '0'), (91.763, '0'), (107.3936, '34'), (123.0243, '212')]
- 2025-02-03: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '2'), (91.763, '2'), (107.3936, '48'), (123.0243, '199')]
- 2025-02-10: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '3'), (91.763, '2'), (107.3936, '63'), (123.0243, '227')]
- 2025-02-17: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '1'), (91.763, '1'), (107.3936, '67'), (123.0243, '253')]
- 2025-02-24: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '0'), (91.763, '1'), (107.3936, '28'), (123.0243, '232')]
- 2025-03-03: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '0'), (91.763, '0'), (107.3936, '30'), (123.0243, '211')]
- 2025-03-10: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '1'), (91.763, '0'), (107.3936, '21'), (123.0243, '200')]
- 2025-03-17: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '2'), (91.763, '1'), (107.3936, '18'), (123.0243, '239')]
- 2025-03-24: bbox side=1 center=528: 27 numeric words, expected 26; examples=[(76.1324, '2'), (91.763, '0'), (107.3936, '12'), (123.0243, '172')]

## 解釈
同じPDFの文字層を異なるライブラリで抽出した検証であり、**数字の画像を直接読んだ独立した視覚検査ではない**。一部の文字層自体が誤っている場合は共通の誤りを排除できない。また、速報値の定義・過去の訂正履歴・権利表示・分子分母の整合性は別の検証項目。元PDF/暫定CSVを変更せず、正式採用0件、human_visual_verified=falseを維持する。

詳細：data/metadata/a01/fdma_2024fy_poppler_independent_numeric_audit_20261201.json、fdma_2024fy_poppler_independent_numeric_audit_20261201_issues.csv
