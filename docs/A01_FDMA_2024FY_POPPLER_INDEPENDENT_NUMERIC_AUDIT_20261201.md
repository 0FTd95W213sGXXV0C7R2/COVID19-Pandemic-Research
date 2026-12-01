# A01 原PDF数値15,912セル：別抽出エンジンによる照合

記録日時（日本時間）：2026-12-01T11:51:47+09:00

Poppler pdftotext -bbox-layout で原PDF第1ページの数字を列位置・行位置により独立抽出し、既存PyMuPDF文字層抽出から作成された暫定CSVの6数値列と照合。

対象51週×52消防本部×6数値列＝15,912セル。実際の照合15912、一致15912、不一致0、PDF構造解析不能0週。

## 解析に失敗した週
なし

## 解釈
同じPDFの文字層を異なるライブラリで抽出した検証であり、**数字の画像を直接読んだ独立した視覚検査ではない**。一部の文字層自体が誤っている場合は共通の誤りを排除できない。また、速報値の定義・過去の訂正履歴・権利表示・分子分母の整合性は別の検証項目。元PDF/暫定CSVを変更せず、正式採用0件、human_visual_verified=falseを維持する。

詳細：data/metadata/a01/fdma_2024fy_poppler_independent_numeric_audit_20261201.json、fdma_2024fy_poppler_independent_numeric_audit_20261201_issues.csv
