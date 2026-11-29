# 日次政策パネル実体監査
記録日時（JST）：2026-11-29T10:35:14.595+09:00
通常取得で本文が空になるためBlob直接取得に変更。年度別結果：

```json
[
  {
    "year": 2020,
    "path": "data/policy/staging/panel_v3/policy_daily_2020.csv",
    "sha": "d9a2d0f3a873f88e27ebdcbd061f4cac36e37f27",
    "rows": 17202,
    "duplicates": 0,
    "prefectures": 47,
    "invalid": 0,
    "expected": 17202,
    "counts": {
      "none": 15700,
      "emergency": 1455,
      "emergency_boundary_uncertain": 47
    }
  },
  {
    "year": 2021,
    "path": "data/policy/staging/panel_v3/policy_daily_2021.csv",
    "sha": "73118da935c5490e6aa77054fd8bf3b32b8406a7",
    "rows": 17155,
    "duplicates": 0,
    "prefectures": 47,
    "invalid": 0,
    "expected": 17155,
    "counts": {
      "none": 13656,
      "priority": 1500,
      "emergency": 1999
    }
  },
  {
    "year": 2022,
    "path": "data/policy/staging/panel_v3/policy_daily_2022.csv",
    "sha": "e2742587038b4239c99b31f6f3a8c1609168ea90",
    "rows": 17155,
    "duplicates": 0,
    "prefectures": 47,
    "invalid": 0,
    "expected": 17155,
    "counts": {
      "none": 15444,
      "priority": 1711
    }
  },
  {
    "year": 2023,
    "path": "data/policy/staging/panel_v2/policy_daily_2023.csv",
    "sha": "78b5a3f2e6c2731b09ab058e78c548cc0fa8fed8",
    "rows": 17155,
    "duplicates": 0,
    "prefectures": 47,
    "invalid": 0,
    "expected": 17155,
    "counts": {
      "none": 17155
    }
  },
  {
    "year": 2024,
    "path": "data/policy/staging/panel_v2/policy_daily_2024.csv",
    "sha": "9be012cbd8726bcca9122af6669e79f999dc91d4",
    "rows": 17202,
    "duplicates": 0,
    "prefectures": 47,
    "invalid": 0,
    "expected": 17202,
    "counts": {
      "none": 17202
    }
  }
]
```

2021年公式一覧 https://www.caicm.go.jp/citizen/corona/emergency.html を確認。既存期間の独立全件照合とPython再現実行は未完了。2020開始日の部分日曝露も未検証。正式採用保留。MASTER変更なし。