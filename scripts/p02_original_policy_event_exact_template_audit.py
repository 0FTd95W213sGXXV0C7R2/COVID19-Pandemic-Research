#!/usr/bin/env python3
"""P02: read-only exact-value audit of author workbook policy event columns.

This script is a metadata/source-definition QA, NOT an outcomes analysis.
It never edits raw Excel data, does not join P01/P02, and never infers causality.
"""
import hashlib
import json
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

RAW = Path("data/behavior/raw/covid19_japan.xlsx")
PRIOR = Path("data/metadata/research_management/p01_p02_2020_official_declaration_dummy_gate_20261202.json")
OUT = Path("data/metadata/p02/p02_original_policy_event_exact_template_audit_20261202.json")
DOC = Path("docs/P02_ORIGINAL_POLICY_EVENT_EXACT_TEMPLATE_QA_20261202.md")
EXPECTED_SHA256 = "d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61"
POLICY_COLUMNS = [
    "emerg_start", "emerg_end", "close_start", "close_starta", "close_end",
    "emerg_start1", "emerg_start2", "emerg_end1", "emerg_end2", "emerg_end3",
]
ENGLISH_PREFECTURES = [
    "Hokkaido", "Aomori", "Iwate", "Miyagi", "Akita", "Yamagata", "Fukushima",
    "Ibaraki", "Tochigi", "Gunma", "Saitama", "Chiba", "Tokyo", "Kanagawa",
    "Niigata", "Toyama", "Ishikawa", "Fukui", "Yamanashi", "Nagano", "Gifu",
    "Shizuoka", "Aichi", "Mie", "Shiga", "Kyoto", "Osaka", "Hyogo", "Nara",
    "Wakayama", "Tottori", "Shimane", "Okayama", "Hiroshima", "Yamaguchi",
    "Tokushima", "Kagawa", "Ehime", "Kochi", "Fukuoka", "Saga", "Nagasaki",
    "Kumamoto", "Oita", "Miyazaki", "Kagoshima", "Okinawa",
]
TEMPLATES = [
    ("emergency_legal_active_notice_date", "Official 2020 decree snapshots, change on notice date"),
    ("emergency_legal_active_next_day", "Sensitivity template only: shift every notice change one day"),
    ("emergency_announcement_start_2020_04_07_next_day", "Watanabe-Yabu §4.3.2 / §5.1"),
    ("emergency_announcement_start_2020_04_16_next_day", "Watanabe-Yabu §4.3.2 / §5.1"),
    ("emergency_announcement_end_2020_05_14_next_day", "Watanabe-Yabu §4.3.2 / §5.1"),
    ("emergency_announcement_end_2020_05_21_next_day", "Watanabe-Yabu §4.3.2 / §5.1"),
    ("emergency_announcement_end_2020_05_25_next_day", "Watanabe-Yabu §4.3.2 / §5.1"),
    ("school_announcement_2020_02_27_next_day_except_hokkaido", "Watanabe-Yabu §4.3.1; sensitivity only, original raw mapping unresolved"),
    ("emergency_prefecture_first_start_cumulative_next_day", "2020 official government initial coverage of 7 then 47; shifted one day (row-level candidate)"),
    ("emergency_prefecture_first_release_cumulative_next_day", "2020 official government 39+3+5 releases; shifted one day (row-level candidate)"),
    ("school_prefecture_start_hokkaido_feb27_other_mar2", "Watanabe-Yabu §4.3.1; Hokkaido starts Feb 27, other prefectures Mar 2"),
    ("school_announcement_hokkaido_feb27_other_feb28", "Watanabe-Yabu §4.3.1; Hokkaido announced Feb 26, national announced Feb 27"),
]
ENGLISH_TO_JAPANESE = dict(zip(ENGLISH_PREFECTURES, [
    "北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県",
    "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県", "東京都", "神奈川県",
    "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県",
    "静岡県", "愛知県", "三重県", "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県",
    "和歌山県", "鳥取県", "島根県", "岡山県", "広島県", "山口県",
    "徳島県", "香川県", "愛媛県", "高知県", "福岡県", "佐賀県", "長崎県",
    "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県",
]))
assert len(ENGLISH_TO_JAPANESE) == 47

def canonical_prefecture(raw):
    name = unicodedata.normalize("NFKD", str(raw))
    name = "".join(c for c in name if not unicodedata.combining(c))
    name = name.lower().replace("prefecture", "").replace("metropolis", "")
    name = "".join(c for c in name if c.isalpha())
    return next((jp for en, jp in ENGLISH_TO_JAPANESE.items() if en.lower() == name), None)

def to_date(raw):
    if isinstance(raw, datetime):
        return raw.date()
    if isinstance(raw, date):
        return raw
    return date.fromisoformat(str(raw)[:10])

def verify_and_load():
    b = RAW.read_bytes()
    digest = hashlib.sha256(b).hexdigest()
    if len(b) != 731879 or digest != EXPECTED_SHA256:
        raise ValueError(f"Source archive changed: bytes={len(b)}, sha256={digest}")
    w = load_workbook(RAW, read_only=True, data_only=True)
    try:
        if w.sheetnames != ["covid19_japan"]:
            raise ValueError(f"Unexpected source workbook tabs: {w.sheetnames}")
        sh = w.active
        rows = sh.iter_rows(values_only=True)
        header = list(next(rows))
        if len(header) != 20 or len(header) != len(set(header)):
            raise ValueError(f"Original schema not intact: {header}")
        missing = set(POLICY_COLUMNS) - set(header)
        if missing:
            raise ValueError(f"Missing original policy fields: {sorted(missing)}")
        ix_date = header.index("date")
        ix_pref = header.index("prefectural name")
        ix_fields = {name: header.index(name) for name in POLICY_COLUMNS}
        records = []
        unknown = set()
        keys = set()
        dates = set()
        prefs = set()
        for original in rows:
            if not original or all(x is None for x in original):
                continue
            dt = to_date(original[ix_date])
            name = str(original[ix_pref])
            pref = canonical_prefecture(name)
            if pref is None:
                unknown.add(name)
            key = (dt.isoformat(), name)
            if key in keys:
                raise ValueError(f"Duplicate prefecture-day source key: {key}")
            keys.add(key)
            dates.add(dt)
            prefs.add(name)
            vals = {name: original[idx] for name, idx in ix_fields.items()}
            records.append((dt, name, pref, vals))
        if len(records) != 8225 or len(prefs) != 47 or len(dates) != 175:
            raise ValueError(f"Original coverage drift: n={len(records)}, pref={len(prefs)}, days={len(dates)}")
        if min(dates) != date(2020, 1, 6) or max(dates) != date(2020, 6, 28):
            raise ValueError("Unexpected original date span")
        if unknown:
            raise ValueError(f"English-prefecture mapping not source-verified: {sorted(unknown)}")
        return records, digest
    finally:
        w.close()

def build_templates(records):
    gov = json.loads(PRIOR.read_text(encoding="utf-8"))
    snapshots = gov["official_2020_state_snapshots"]
    if len(snapshots) != 6:
        raise ValueError("Source government notice snapshots changed")
    source_dates = [date.fromisoformat(z["announcement_date"]) for z in snapshots]
    source_sets = [set(z["active_prefectures_ordered"]) for z in snapshots]
    if [len(z) for z in source_sets] != [7, 47, 47, 8, 5, 0]:
        raise ValueError("Source region sizes inconsistent")
    templates = {name: [] for name, _ in TEMPLATES}
    first_started = {}
    first_released = {}
    before = set()
    for announcement_day, current in zip(source_dates, source_sets):
        for pref in current - before:
            first_started.setdefault(pref, announcement_day + timedelta(days=1))
        for pref in before - current:
            first_released.setdefault(pref, announcement_day + timedelta(days=1))
        before = current
    if len(first_started) != 47 or len(first_released) != 47:
        raise ValueError("Official starting/ending prefecture sets fail coverage")
    starts_ends = [
        ("emergency_announcement_start_2020_04_07_next_day", date(2020, 4, 8)),
        ("emergency_announcement_start_2020_04_16_next_day", date(2020, 4, 17)),
        ("emergency_announcement_end_2020_05_14_next_day", date(2020, 5, 15)),
        ("emergency_announcement_end_2020_05_21_next_day", date(2020, 5, 22)),
        ("emergency_announcement_end_2020_05_25_next_day", date(2020, 5, 26)),
    ]
    for dt, _english, jp, _original in records:
        k = bisect_right(source_dates, dt) - 1
        kn = bisect_right([x + timedelta(days=1) for x in source_dates], dt) - 1
        templates["emergency_legal_active_notice_date"].append(
            int(k >= 0 and jp in source_sets[k])
        )
        templates["emergency_legal_active_next_day"].append(
            int(kn >= 0 and jp in source_sets[kn])
        )
        for name, first_day in starts_ends:
            templates[name].append(int(dt >= first_day))
        templates["school_announcement_2020_02_27_next_day_except_hokkaido"].append(
            int(dt >= date(2020, 2, 28) and jp != "北海道")
        )
        templates["emergency_prefecture_first_start_cumulative_next_day"].append(
            int(dt >= first_started[jp])
        )
        templates["emergency_prefecture_first_release_cumulative_next_day"].append(
            int(dt >= first_released[jp])
        )
        templates["school_prefecture_start_hokkaido_feb27_other_mar2"].append(
            int(dt >= (date(2020, 2, 27) if jp == "北海道" else date(2020, 3, 2)))
        )
        templates["school_announcement_hokkaido_feb27_other_feb28"].append(
            int(dt >= (date(2020, 2, 27) if jp == "北海道" else date(2020, 2, 28)))
        )
    return templates

def main():
    at = datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
    records, source_sha = verify_and_load()
    templates = build_templates(records)
    actuals = {col: [z[3][col] for z in records] for col in POLICY_COLUMNS}
    d = defaultdict(list)
    for j, (day, _, _, _) in enumerate(records):
        d[day].append(j)
    observed_dates = sorted(d)
    inspected_dates = [
        "2020-02-27", "2020-02-28", "2020-03-02", "2020-04-07", "2020-04-08",
        "2020-04-16", "2020-04-17", "2020-05-04", "2020-05-05",
        "2020-05-14", "2020-05-15", "2020-05-21", "2020-05-22",
        "2020-05-25", "2020-05-26", "2020-06-28",
    ]
    assessments = []
    for col in POLICY_COLUMNS:
        vals = actuals[col]
        observed_unique = Counter(str(x) for x in vals)
        binary_valid = all(type(x) is int and x in (0, 1) for x in vals)
        mismatches = {
            key: sum(1 for i, target in enumerate(t) if vals[i] != target)
            for key, t in templates.items()
        } if binary_valid else {}
        exact = sorted([name for name, n in mismatches.items() if n == 0])
        counts = {day.isoformat(): sum(vals[i] == 1 for i in inds)
                  for day, inds in sorted(d.items())}
        change_dates = [
            day for j, (day, count) in enumerate(counts.items())
            if j > 0 and count != list(counts.values())[j - 1]
        ]
        source_mismatch_by_pref = {}
        source_event_comparison = []
        focus_template = {
            "emerg_start": "emergency_prefecture_first_start_cumulative_next_day",
            "emerg_end": "emergency_prefecture_first_release_cumulative_next_day",
            "close_start": "school_prefecture_start_hokkaido_feb27_other_mar2",
            "close_starta": "school_announcement_hokkaido_feb27_other_feb28",
        }.get(col)
        if focus_template:
            disagreements = defaultdict(list)
            for index, (dt, _english, jp, _row) in enumerate(records):
                if vals[index] != templates[focus_template][index]:
                    disagreements[jp].append(dt.isoformat())
            source_mismatch_by_pref = {
                name: {"disagreeing_source_rows": len(ds), "first_date": ds[0], "last_date": ds[-1]}
                for name, ds in sorted(disagreements.items())
            }
            source_event_comparison.append({
                "source_template": focus_template,
                "total_disagreements": sum(len(ds) for ds in disagreements.values()),
                "prefectures_with_disagreements": len(disagreements),
                "disagreeing_prefectures": source_mismatch_by_pref,
            })
        qa = {
            "source_event_comparison_by_prefecture": source_event_comparison,
            "raw_field": col,
            "original_values": dict(sorted(observed_unique.items())),
            "all_cells_binary_0_1": binary_valid,
            "first_16_policy_dates_one_counts": {day: counts.get(day) for day in inspected_dates},
            "dates_of_change_in_daily_prefecture_count": change_dates,
            "daily_ones_count_min": min(counts.values()),
            "daily_ones_count_max": max(counts.values()),
            "template_cell_disagreements": mismatches,
            "templates_matching_all_8225_original_rows": exact,
            "result_gate": (
                "EXACT_VALUE_EQUALITY_WITH_SOURCED_TEMPLATE_ONLY_NOT_AUTHOR_SEMANTIC_PROOF"
                if len(exact) == 1 else
                "AMBIGUOUS_MULTIPLE_EXACT_TEMPLATES" if len(exact) > 1
                else "HOLD_NO_EXACT_TEMPLATE_MATCH_OR_NOT_BINARY"
            ),
            "literal_author_codebook_or_replication_code_confirmation": False,
            "analysis_adoption_authorized": False,
        }
        assessments.append(qa)
    n_exact = sum(bool(x["templates_matching_all_8225_original_rows"]) for x in assessments)
    issues = [x["raw_field"] for x in assessments if not x["templates_matching_all_8225_original_rows"]]
    report = {
        "schema": "p02_original_event_dummy_exact_value_sourced_template_qa_v1",
        "recorded_at_jst": at,
        "source": "https://doi.org/10.6084/m9.figshare.14658618.v2",
        "paper_explicitly_cited_source": "https://doi.org/10.6084/m9.figshare.14658618.v1",
        "version_provenance_audit": "data/metadata/p02/p02_figshare_version1_vs_version2_cell_provenance_20261202.json",
        "source_sha256": source_sha,
        "original_source_path": str(RAW),
        "official_notice_source": "https://www.caicm.go.jp/citizen/corona/emergency.html",
        "government_snapshot_register": str(PRIOR),
        "original_paper": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/",
        "additional_official_hokkaido_school_announcement": "https://www.pref.hokkaido.lg.jp/ss/tkk/hodo/pressconference/r1/r20226gpc.html",
        "additional_official_japanese_national_school_announcement": "https://japan.kantei.go.jp/98_abe/actions/202002/_00042.html",
        "schema_rows": len(records),
        "prefectures": 47,
        "dates": 175,
        "tested_original_raw_columns": POLICY_COLUMNS,
        "template_definitions": [{"name": a, "source_basis": b} for a, b in TEMPLATES],
        "audit_semantics": "Exact row-wise equality checks against externally anchored calendar templates only; does not establish actual workbook-variable authorship or causal interpretation. No source changes, no research outcome statistical analysis.",
        "columns": assessments,
        "quality_control": {
            "original_sha_verified": True,
            "47_x_175_panel_verified": True,
            "columns_checked": len(POLICY_COLUMNS),
            "columns_with_one_or_more_exact_calendar_template_match": n_exact,
            "no_exact_template": issues,
            "source_original_edited": False,
            "policy_p01_p02_join_performed": False,
            "statistical_analysis_performed": False,
            "causal_inference_performed": False,
            "author_literal_semantic_confirmation": "HOLD_FOR_ALL_10",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# P02：原Excel政策10列と原著・政府イベントのセル一致検証",
        "",
        f"**実行・記録時刻（日本時間）：{at}**",
        "",
        "## 目的と非実施事項",
        "",
        "- GitHub保管原ExcelはFigshare公式v2と全バイト一致（原論文のData Availabilityで明記された版はv1）。[両版の全セル照合](../docs/P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md)で同名17列の差異0、改名3列も別途検証。v2のSHA-256を照合し、全47県×175日×政策10列を読み取り専用で走査。",
        "- 政府の[2020年発出原文](https://www.caicm.go.jp/citizen/corona/emergency.html)と[Watanabe・Yabu (2021)原著](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)の記述から独立して構成した**暦上の0/1テンプレート**と、原Excelセルとの完全一致だけを検査。",
        "- 政策の介入効果・情報効果・個人の政策遵守・行政施行の厳密な開始時刻を因果推定したものではない。",
        "- 10列の意味が原著のプログラムによって確定したとみなさない。複数テンプレート一致は曖昧とする。",
        "- 元Excel・P01原表を変更せず、統計解析・P01/P02結合・欠測補間・因果推定を実施していない。",
        "",
        "## テンプレート一致の監査結果",
        "",
        "| 原Excel列 | 値の種類 | 8,225セル完全一致テンプレート | 判定 |",
        "|---|---|---|---|",
    ]
    for z in assessments:
        matches = "、".join(z["templates_matching_all_8225_original_rows"]) or "なし"
        types = ", ".join(f"{k}:{v}" for k, v in z["original_values"].items())
        lines.append(f"| {z['raw_field']} | {types} | {matches} | {z['result_gate']} |")
    lines.extend([
        "",
        f"**暦上のテンプレートに完全一致する列（1つ以上）：{n_exact}/10。完全一致のない列：{len(issues)}/10。**",
        "",
        "**注意：完全一致は必要なセル一致確認の一段階であり、著者がその列に与えた定義の直接証明にはならない。**",
        "",
        f"検査結果と日別1セル数の変化日は[機械可読JSON](../{OUT.as_posix()})に記録。",
        "",
        "## 原公示・原著の県別割当てと、原表で異なる行",
        "",
        "単なる全国共通ステップだけでなく、県別緊急事態適用開始、解除、および北海道が先行する学校休校の2種類の県別テンプレートを追加した。"
        "原著の定義：[PLOS ONE §4.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8191912/)、"
        "北海道の学校休業：[北海道庁2020年2月26日知事会見](https://www.pref.hokkaido.lg.jp/ss/tkk/hodo/pressconference/r1/r20226gpc.html)、"
        "全国休業要請：[首相官邸2020年2月27日](https://japan.kantei.go.jp/98_abe/actions/202002/_00042.html)。",
        "",
        "| 原列 | 原著・政府の対象県/日付との不一致セル | 不一致がある都道府県 |",
        "|---|---:|---|",
        *[
            f"| {q['raw_field']} | {item['total_disagreements']} | {', '.join(item['disagreeing_prefectures']) or 'なし'} |"
            for q in assessments
            for item in q['source_event_comparison_by_prefecture']
        ],
        "",
        "**一致が確認されても意味の原典が確定したと認定しない。** 特に原著では政策施行と発表による情報効果の基準日が異なり、県別の発出翌日という操作的定義と公示当日の法的効力を同一視しない。",
        "",
        "## 次工程の停止条件",
        "",
        "著者コード／明示的コードブックが出ない限り、列名だけから独自にラベルを確定せず、手元で再構築した政策イベント系列を元Excelと取り違えない。政府宣言の公表日と法的適用、県独自の要請、学校休校の実施期間は区別する。2021年以降の宣言は本検証範囲外。",
        "",
        "調査対象原著：[PLOS ONE](https://doi.org/10.1371/journal.pone.0252468)／論文が明記する公開元データ：[Figshare v1](https://doi.org/10.6084/m9.figshare.14658618.v1)／**本検証に用いたGitHub原Excelとバイト一致する公開版**：[Figshare v2](https://doi.org/10.6084/m9.figshare.14658618.v2)。詳細は[版管理差分監査](P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md)を参照。",
        "",
    ])
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"at_jst": at, "checked": 10, "rows": len(records),
                      "exact_calendar_template_columns": n_exact,
                      "no_exact_template_columns": issues,
                      "raw_untouched": True, "analysis": False}, ensure_ascii=False))

if __name__ == "__main__":
    main()
