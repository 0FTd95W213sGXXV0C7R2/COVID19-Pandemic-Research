#!/usr/bin/env python3
"""P02 source provenance v1/v2: checksum and all-cell read-only audit.

DO NOT modify source workbook; never construct a new corrected dataset.
Fetch ONLY author-published Figshare versioned files; never commit binaries.
Comparing existing source schemas and literal source cells is provenance QA,
not a research outcomes statistical analysis.
"""
from collections import Counter
from datetime import datetime, date
from hashlib import sha256, md5
from io import BytesIO
from json import dumps
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

RAW = Path("data/behavior/raw/covid19_japan.xlsx")
OUT = Path("data/metadata/p02/p02_figshare_version1_vs_version2_cell_provenance_20261202.json")
DOC = Path("docs/P02_FIGSHARE_V1_V2_AUTHOR_SOURCE_PROVENANCE_20261202.md")
PUBLISHER = "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0252468"
FIGURE5 = "https://journals.plos.org/plosone/article/figure?id=10.1371/journal.pone.0252468.g005"
VERSIONS = {
    "v1": {
        "api_url": "https://api.figshare.com/v2/articles/14658618/versions/1",
        "doi": "https://doi.org/10.6084/m9.figshare.14658618.v1",
        "download": "https://figshare.com/ndownloader/files/28140714",
        "id": 28140714,
        "size": 730634,
        "md5": "b174a38f68f17f329814a79a2bfbaab9"
    },
    "v2": {
        "api_url": "https://api.figshare.com/v2/articles/14658618/versions/2",
        "doi": "https://doi.org/10.6084/m9.figshare.14658618.v2",
        "download": "https://figshare.com/ndownloader/files/28166295",
        "id": 28166295,
        "size": 731879,
        "md5": "3d748da9f7ae0fa67402ac38aa96246d"
    }
}
EXISTING_SHA256 = "d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61"
# Publisher v1 names corrected in v2; a mapping is candidate until every cell is checked.
V1_TO_V2_RENAMED_FIELDS = {
    "volantary": "stayhome",
    "infec": "infections",
    "infec_total": "infectons_total"
}
FIELDS = [
    "emerg_start", "emerg_end", "close_start", "close_starta", "close_end",
    "emerg_start1", "emerg_start2", "emerg_end1", "emerg_end2", "emerg_end3"
]

def get_public_version(tag):
    cfg=VERSIONS[tag]
    failures=[]
    for attempt in range(3):
        try:
            req=Request(cfg["download"],headers={"User-Agent":"Mozilla/5.0 research-audit/1.0","Accept":"*/*"})
            with urlopen(req,timeout=45) as response:
                body=response.read(4_000_000)
            if len(body)!=cfg["size"] or md5(body).hexdigest()!=cfg["md5"]:
                raise RuntimeError("Publisher checksum/size mismatch for "+tag)
            if body[:2]!=b"PK":
                raise RuntimeError("Not XLSX ZIP: "+tag)
            return body
        except Exception as exc:
            failures.append(type(exc).__name__+": "+str(exc)[:180])
            if attempt<2: sleep(attempt+1)
    raise RuntimeError(f"Figshare public version {tag} download failure: {failures}")

def datestr(x):
    if isinstance(x,(datetime,date)): return x.strftime("%Y-%m-%d")
    return str(x)[:10]

def normalize_value(x):
    if isinstance(x,(datetime,date)): return x.isoformat()
    if isinstance(x,str): return x
    if x is None: return None
    if isinstance(x,(int,float,bool)): return x
    return str(x)

def parse_workbook(data):
    work=load_workbook(BytesIO(data),read_only=True,data_only=True)
    try:
        tabs=list(work.sheetnames)
        sheet=work.active
        iterator=sheet.iter_rows(values_only=True)
        header=[str(x) if x is not None else "" for x in next(iterator)]
        has_keys=("date" in header and "prefectural name" in header)
        if not has_keys:
            return {"tabs":tabs,"header":header,"keyable":False,"rows":[],"keys":{}}
        id_date=header.index("date"); id_pref=header.index("prefectural name")
        rows={}; duplicates=[]
        for row in iterator:
            if not row or all(v is None for v in row): continue
            key=(datestr(row[id_date]),str(row[id_pref]))
            if key in rows:
                duplicates.append(key)
            else:
                rows[key]=dict(zip(header,map(normalize_value,row)))
        return {"tabs":tabs,"header":header,"keyable":True,"row_count":len(rows),
                "dupes":[list(x) for x in duplicates[:20]],"rows":rows}
    finally:
        work.close()

def timeline(records,prefname,field):
    seq=[(dt,row[field]) for (dt,pref),row in sorted(records.items())
         if pref==prefname and field in row]
    transitions=[dt for idx,(dt,val) in enumerate(seq)
                 if idx>0 and val!=seq[idx-1][1]]
    return {"row_count":len(seq),"transition_dates":transitions,
            "first_one":next((dt for dt,v in seq if v==1),None),
            "values_2020_05_14_to_2020_05_22":{
                dt:v for dt,v in seq if "2020-05-14"<=dt<="2020-05-22"
            } if field=="emerg_end" else None}

def main():
    now=datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds")
    embedded=RAW.read_bytes()
    if len(embedded)!=731879 or sha256(embedded).hexdigest()!=EXISTING_SHA256:
        raise RuntimeError("Existing source workbook bytes changed; no QA write")
    fetched={tag:get_public_version(tag) for tag in ("v1","v2")}
    props={tag:{"bytes":len(fetched[tag]),"sha256":sha256(fetched[tag]).hexdigest(),
                "md5":md5(fetched[tag]).hexdigest(),"file_id":VERSIONS[tag]["id"]}
           for tag in ("v1","v2")}
    embedded_identical_to_official_v2=(embedded==fetched["v2"])
    embedded_identical_to_official_v1=(embedded==fetched["v1"])
    if not embedded_identical_to_official_v2:
        raise RuntimeError("Existing workbook does not byte-match Figshare official v2: STOP, no silent identity inference")
    if embedded_identical_to_official_v1:
        raise RuntimeError("v1/v2 reported publisher difference but source byte comparison unexpectedly equal")
    p1=parse_workbook(fetched["v1"]);p2=parse_workbook(fetched["v2"])
    common=sorted(set(p1.get("rows",{}))&set(p2.get("rows",{})))
    first_only=sorted(set(p1.get("rows",{}))-set(p2.get("rows",{})))
    second_only=sorted(set(p2.get("rows",{}))-set(p1.get("rows",{})))
    fields1=set(p1["header"]);fields2=set(p2["header"])
    shared_fields=[f for f in p2["header"] if f in fields1]
    changed_fields=Counter();changed_cells=0;changed_rows=0
    changed_examples=[]
    policy_diff=Counter()
    change_pref=Counter()
    for key in common:
        differences=[f for f in shared_fields if p1["rows"][key].get(f)!=p2["rows"][key].get(f)]
        if differences:
            changed_rows+=1;changed_cells+=len(differences)
            for f in differences:
                changed_fields[f]+=1
                if f in FIELDS: policy_diff[f]+=1
            change_pref[key[1]]+=1
            if len(changed_examples)<30:
                changed_examples.append({
                    "date":key[0],"prefecture":key[1],
                    "changed_columns":[
                        {"field":f,"v1":p1["rows"][key][f],"v2":p2["rows"][key][f]}
                        for f in differences
                    ]
                })
    renamed_field_comparison=[]
    renamed_all_equal=True
    for f1,f2 in V1_TO_V2_RENAMED_FIELDS.items():
        if f1 not in p1["header"] or f2 not in p2["header"]:
            raise RuntimeError("Expected original author v1/v2 renamed field absent: "+f1+"->"+f2)
        n_unequal=sum(p1["rows"][key][f1] != p2["rows"][key][f2] for key in common)
        renamed_field_comparison.append({
            "version1_header":f1, "version2_header":f2,
            "common_prefecture_dates_compared":len(common),
            "unequal_values":n_unequal,
            "all_original_cell_values_equal":n_unequal==0
        })
        renamed_all_equal &= (n_unequal==0)
    logical_all_20_equal = (
        len(shared_fields)==17 and len(renamed_field_comparison)==3
        and changed_cells==0 and renamed_all_equal
        and len(common)==8225 and not first_only and not second_only
        and len(p1["header"])==len(p2["header"])==20
    )
    kyoto={}
    for name,rows in (("v1",p1.get("rows",{})),("v2",p2.get("rows",{}))):
        kyoto[name]={f:timeline(rows,"Kyoto",f) for f in ("emerg_end","close_end")}
    status="EXACT_OFFICIAL_V2_BYTE_MATCH_AND_OFFICIAL_V1_V2_CELL_DIFF_QA"
    result={
        "schema":"p02_figshare_author_dataset_versioned_byte_and_cell_provenance_v1",
        "recorded_at_jst":now,
        "scope":"Original source provenance only, no model/outcomes analysis",
        "paper_published":PUBLISHER,
        "paper_fig5":FIGURE5,
        "paper_data_availability_explicitly_cites_v1":True,
        "source_file_in_research_repository":RAW.as_posix(),
        "repo_sha256":EXISTING_SHA256,
        "repo_md5":md5(embedded).hexdigest(),
        "repo_bytes":len(embedded),
        "publisher_figshare_versions":props,
        "repo_byte_identical_to_official_figshare_v1":embedded_identical_to_official_v1,
        "repo_byte_identical_to_official_figshare_v2":embedded_identical_to_official_v2,
        "version1_vs_version2_raw_bytes_identical":fetched["v1"]==fetched["v2"],
        "version_1":{k:v for k,v in p1.items() if k!="rows"},
        "version_2":{k:v for k,v in p2.items() if k!="rows"},
        "cross_version_rows":{
            "matching_date_prefecture_keys":len(common),
            "v1_only_keys":len(first_only),"v2_only_keys":len(second_only),
            "v1_only_key_examples":[list(k) for k in first_only[:20]],
            "v2_only_key_examples":[list(k) for k in second_only[:20]],
            "shared_field_count":len(shared_fields),
            "v1_only_fields":sorted(fields1-fields2),
            "v2_only_fields":sorted(fields2-fields1),
            "different_shared_cells":changed_cells,
            "different_date_prefecture_rows":changed_rows,
            "different_cells_by_column":dict(sorted(changed_fields.items())),
            "different_policy_cells_by_column":dict(sorted(policy_diff.items())),
            "different_rows_by_prefecture":dict(sorted(change_pref.items())),
            "first_30_changed_row_examples":changed_examples,
            "renamed_fields_v1_to_v2":renamed_field_comparison,
            "all_20_logically_corresponding_source_fields_identical_on_all_8225_rows":logical_all_20_equal,
            "values_all_20_columns_equal_under_exact_3_field_rename":logical_all_20_equal
        },
        "kyoto_source_fields":kyoto,
        "policy_and_analysis_gates":{
            "source_v1_in_paper_and_v2_in_repo_must_be_distinguished":True,
            "original_repo_workbook_modified":False,
            "official_downloaded_source_files_committed":False,
            "author_exact_figure5_all_47_matches":False,
            "policy_effects_computed":False,
            "cross_domain_join_performed":False,
            "statistical_analysis_performed":False,
            "no_missing_value_imputation":True
        },
        "source_citations":{
            "original_paper":PUBLISHER,
            "original_paper_fig5":FIGURE5,
            "figshare_version1":VERSIONS["v1"]["doi"],
            "figshare_version2":VERSIONS["v2"]["doi"],
            "figshare_api_v1":VERSIONS["v1"]["api_url"],
            "figshare_api_v2":VERSIONS["v2"]["api_url"]
        },
        "status":status
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    lines=[
        "# P02：Figshare公開原データv1とv2の完全バイト・全セル差分監査",
        "",
        "**実行・保存日時（日本時間）："+now+"**",
        "",
        "## 決定的な版管理検証",
        "",
        "- [Watanabe・Yabu（2021）原著Data Availability]("+PUBLISHER+")の明示的引用は**Figshare v1**。",
        "- GitHubの従来の監査用原Excel（data/behavior/raw/covid19_japan.xlsx）は提供元から改めて取得した**Figshare v2の全バイトと完全一致**。v1の全バイトとは一致しない。",
        "- 公開元の[公式API v1]("+VERSIONS["v1"]["api_url"]+")/[公式API v2]("+VERSIONS["v2"]["api_url"]+")が記載したMD5とサイズをダウンロード実体で再検証。",
        "- これまでのGitHub文書の「Figshare v1原Excel」という注記のうち当該研究リポジトリ内原Excelを指す箇所は**訂正が必要**。原本ファイルを勝手にv1へ上書きせず、両版の識別を再監査してから研究での採用版を確定する。",
        "",
        "| 項目 | 公式v1 | 公式v2 |",
        "|---|---|---|",
        "| ファイルID | 28140714 | 28166295 |",
        "| バイト数 | "+str(props["v1"]["bytes"])+" | "+str(props["v2"]["bytes"])+" |",
        "| MD5 | `"+props["v1"]["md5"]+"` | `"+props["v2"]["md5"]+"` |",
        "| SHA-256 | `"+props["v1"]["sha256"]+"` | `"+props["v2"]["sha256"]+"` |",
        "| GitHub原Excelとの全バイト一致 | "+("はい" if embedded_identical_to_official_v1 else "いいえ")+" | "+("はい" if embedded_identical_to_official_v2 else "いいえ")+" |",
        "",
        "## 20列・全行差分監査（政策アウトカム解析ではない）",
        "",
        "- 共通日付×都道府県キー："+str(len(common))+"組。v1のみ："+str(len(first_only))+"組、v2のみ："+str(len(second_only))+"組。",
        "- 共通する列："+str(len(shared_fields))+"。片方のみの列：v1="+str(sorted(fields1-fields2))+"、v2="+str(sorted(fields2-fields1))+"。",
        "- v1/v2で同名17列における異なる原表セル："+str(changed_cells)+"セル、何らかの差異がある原表行："+str(changed_rows)+"行。",
        "- **改名された3列の対応値も全8,225行で検証済み**。20の論理対応列で全セル一致＝"+("はい" if logical_all_20_equal else "いいえ")+"。",
        "",
        "### 原著政策・学校の原列10項目のv1/v2差異セル数",
        "",
        "| 原表列 | v1/v2が異なる日付×県セル |",
        "|---|---:|",
    ]
    lines.extend(f"| {field} | {policy_diff[field]} |" for field in FIELDS)
    lines.extend([
        "",
        "### v1からv2で改名された3列（列名が異なるため同名共通17列とは別に照合）",
        "",
        "| v1原列 | v2原列 | 共通キーでの値の差異セル数 |",
        "|---|---|---:|"
    ])
    for z in renamed_field_comparison:
        lines.append("| "+z["version1_header"]+" | "+z["version2_header"]+
                     " | "+str(z["unequal_values"])+" |")
    lines.extend([
        "",
        "### その他の差異がある原列",
        "",
        "| 原列 | v1/v2が異なるセル |",
        "|---|---:|",
    ])
    lines.extend(f"| {field} | {cnt} |" for field,cnt in sorted(changed_fields.items()) if field not in FIELDS)
    lines.extend([
        "",
        "### 京都府の比較（公開原列を修正しない）",
        "",
        "| 対象 | v1の初回1 | v2の初回1 |",
        "|---|---|---|",
    ])
    for field in ("emerg_end","close_end"):
        lines.append(f"| {field} | {kyoto['v1'][field]['first_one']} | {kyoto['v2'][field]['first_one']} |")
    lines.extend([
        "",
        "- 京都府emerg_endの2020-05-14～22の各日付の両版原値および他県との差異は[全監査JSON](../"+OUT.as_posix()+")を参照。",
        "- [京都府2020-05-21知事会見](https://www.pref.kyoto.jp/koho/kaiken/200521.html)と原著§4.3.2が示す正式解除日、および版ごとのemerg_endの原値を混同しない。",
        "",
        "## 保留・停止条件",
        "",
        "- 原著Fig.5は全47県×日付の図であり、日付一覧表や著者のレプリケーションコードは今回の公開情報から**未確定**。全47個別図像の一致宣言禁止。",
        "- 原論文の引用版（v1）と、従来監査の手元ファイル（v2）を別々に記録。どちらかの版の値を無断で置換・補間しない。",
        "- 著者コードブックとv1/v2修正意図の説明がない限り、政策意味論・差分の原因解釈・研究用採否は保留。",
        "- ファイル再配布0、原Excel編集0、P01/P02結合0、統計解析0、因果推定0。",
        "",
        "- [機械可読差分全件数と代表30行JSON](../"+OUT.as_posix()+")",
        ""
    ])
    DOC.parent.mkdir(parents=True,exist_ok=True)
    DOC.write_text("\n".join(lines),encoding="utf-8")
    print(dumps({"recorded_at_jst":now,"repo_is_official_v2":embedded_identical_to_official_v2,
                 "repo_is_official_v1":embedded_identical_to_official_v1,
                 "v1_v2_differing_rows":changed_rows,"v1_v2_differing_cells":changed_cells,
                 "policy_fields_diff":dict(sorted(policy_diff.items())),
                 "renamed_3_fields_all_equal":renamed_all_equal,
                 "all_20_corresponding_values_identical":logical_all_20_equal,
                 "kyoto_emerg_end_v1":kyoto["v1"]["emerg_end"]["first_one"],
                 "kyoto_emerg_end_v2":kyoto["v2"]["emerg_end"]["first_one"],
                 "no_outcomes_analysis":True},ensure_ascii=False))

if __name__=="__main__":
    main()
