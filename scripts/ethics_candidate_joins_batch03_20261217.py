
import csv, io, json, hashlib, subprocess, os, datetime, collections
from pathlib import Path
from decimal import Decimal
SOURCE="f361d5ec6b67b2c1ba0310e5b154d8ca11419ca9"
BRANCH="research/acquisition-qa-r142"
PATHS=json.loads("{\"A03-14\":\"data/analysis_unified/rh10/collection_v1/A03-14.csv\",\"A02-14\":\"data/analysis_unified/rh10/collection_v1/A02-14.csv\",\"C04-9\":\"data/analysis_unified/rh10/collection_v1/C04-9.csv\",\"C03-1\":\"data/analysis_unified/rh10/collection_v1/C03-1.csv\",\"H03-7\":\"data/analysis_unified/rh10/collection_v1/H03-7.csv\",\"C07-9\":\"data/analysis_unified/rh10/collection_v1/C07-9.csv\",\"C01-9\":\"data/analysis_unified/rh10/collection_v1/C01-9.csv\",\"H03-1\":\"data/analysis_unified/rh10/collection_v1/H03-1.csv\",\"H03-16\":\"data/analysis_unified/rh10/collection_v1/H03-16.csv\",\"C01-1\":\"data/analysis_unified/rh10/collection_v1/C01-1.csv\",\"C01-12\":\"data/analysis_unified/rh10/collection_v1/C01-12.csv\",\"C01-16\":\"data/analysis_unified/rh10/collection_v1/C01-16.csv\",\"B02-9\":\"data/analysis_unified/rh10/collection_v1/B02-9.csv\",\"B02-1\":\"data/analysis_unified/rh10/collection_v1/B02-1.csv\",\"B02-11\":\"data/analysis_unified/rh10/collection_v1/B02-11.csv\",\"P01-18\":\"data/analysis_unified/rh10/collection_v1/P01-18.csv\",\"B02-6\":\"data/analysis_unified/rh10/collection_v1/B02-6.csv\",\"B03-9\":\"data/analysis_unified/rh10/collection_v1/B03-9.csv\",\"B03-1\":\"data/analysis_unified/rh10/collection_v1/B03-1.csv\",\"B03-10\":\"data/analysis_unified/rh10/collection_v1/B03-10.csv\",\"B01-7\":\"data/analysis_unified/rh10/collection_v1/B01-7.csv\",\"B01-5\":\"data/analysis_unified/rh10/collection_v1/B01-5.csv\",\"B02-4\":\"data/analysis_unified/rh10/collection_v1/B02-4.csv\",\"B02-12\":\"data/analysis_unified/rh10/collection_v1/B02-12.csv\",\"B01-11\":\"data/analysis_unified/rh10/collection_v1/B01-11.csv\",\"P01-23\":\"data/analysis_unified/rh10/collection_v1/P01-23.csv\",\"H01-11\":\"data/analysis_unified/rh10/collection_v1/H01-11.csv\",\"H02-3\":\"data/analysis_unified/rh10/collection_v1/H02-3.csv\",\"H02-11\":\"data/analysis_unified/rh10/collection_v1/H02-11.csv\",\"C05-8\":\"data/analysis_unified/rh10/collection_v1/C05-8.csv\",\"prior04\":\"data/analysis_ready/H04_POLICY_REAL_CONSUMPTION_GDP_YEAR_JOIN_20261217.csv\",\"prior05\":\"data/analysis_ready/H05_GDP_EMPLOYMENT_WAGE_INCOME_POVERTY_YEAR_JOIN_20261217.csv\",\"prior02\":\"data/analysis_ready/H02_GMIS_FDMA_PREFECTURE_SNAPSHOT_WEEK_JOIN_20261217.csv\",\"cons\":\"data/analysis_items/ethics_redesign_stage3_20261217/real_consumption_yearly_33.csv\",\"P\":\"data/analysis_unified/rh10/collection_v1/P01-2.csv\"}")
REASONS=json.loads("{\"H02-P006\":[[\"prior02\",\"A02-14\",\"A03-14\"],\"42日G-MIS/選定消防本部の既存結合を再利用。診療機会喪失はオンライン標本・診断遅延は単施設の82/75人、県・週・施設共通キーなし。\"],\"H02-P011\":[[\"A02-14\",\"A03-14\"],\"受診機会喪失オンライン調査と単施設診断遅延は別標本・期間未構造化。受診者・施設・地域期間の共通キーなし。\"],\"H03-P009\":[[\"prior05\",\"C05-8\",\"H02-11\",\"H02-3\"],\"全国所得年と全国暦年の新基準相対的貧困率・警察庁自殺死亡数を限定結合。自殺は精神疾患有症率ではない。秋田大学PHQ-9は別標本。\"],\"H04-P002\":[[\"prior04\",\"C04-9\"],\"全国完全暦年政策指数・公表実質消費前年比に飲食店公表年次名目売上を接続。業種限定、企業個票・遵守・利益ではない。\"],\"H04-P010\":[[\"C03-1\",\"C04-9\"],\"支給決定累計の終期不明。会議日を売上暦年に置換しない。支給決定は実受給ではない。\"],\"H07-P002\":[[\"C01-9\",\"H03-7\",\"C07-9\",\"H03-1\",\"H03-16\"],\"休校は2020年4–6月の設置者集計。歩数は成人等暦年、視力は小学校年度、発達は神戸出生コホート。学校・児童・観測区間共通キーなし。\"],\"H07-P003\":[[\"C01-9\",\"H03-7\",\"C07-9\",\"C01-1\",\"C01-12\",\"C01-16\"],\"休校設置者集計・生活指標・2019/2021学力及び2024不登校・SES層は同一学校・児童・観測期間なし。\"],\"H07-P006\":[[\"H03-7\",\"C07-9\",\"H03-1\",\"H03-16\"],\"歩数の暦年・成人と小学生裸眼視力年度、神戸18か月児出生コホートは年齢・観測期間不一致。参加率を児童交流とみなさない。\"],\"H07-P009\":[[\"prior05\",\"H03-7\",\"C07-9\",\"H03-1\",\"H03-16\"],\"全国所得暦年と児童健康・発達の年度/出生コホートに共通世帯・年齢・生活環境の共同観測なし。\"],\"H07-P010\":[[\"prior05\",\"H03-7\",\"C07-9\",\"C01-1\",\"C01-12\",\"C01-16\"],\"全国世帯平均所得と学力SES階層・学校年度は別集計、生活指標との共同観測なし。SESを所得額へ換算しない。\"],\"H08-P023\":[[\"B02-9\",\"B01-7\",\"H02-3\",\"A02-14\",\"B02-6\",\"B03-9\"],\"JNA差別と不安は同一調査の別周辺集計で個人クロス表なし。他の健康・権利指標は異なる標本。同じ差別指標を結果に再利用しない。\"],\"H09-P002\":[[\"B02-1\",\"B02-11\",\"P01-18\",\"C07-9\",\"B02-6\",\"B03-9\"],\"全国感染日次と面会施設・一般成人参加・単施設説明/感染規模四分位ORの観測単位不一致。\"],\"H09-P003\":[[\"prior02\",\"B03-1\",\"B03-10\",\"B02-6\",\"B03-9\"],\"既存逼迫結合にECMO配分の回顧施設調査・単施設説明・受診回避ORを接続する施設時点/患者キーなし。\"],\"H09-P004\":[[\"prior02\",\"B01-7\"],\"県/週の逼迫とJNA回答者・JAAM施設・JILPT標本の不安/負担は共同キーなし。\"],\"H09-P005\":[[\"B02-1\",\"B02-11\",\"P01-18\",\"C07-9\"],\"面会隔離は施設・制度単位、文化/スポーツ参加は一般人口。他集団の参加率を患者面会率にしない。\"],\"H09-P006\":[[\"B02-1\",\"B02-11\",\"P01-18\",\"C07-9\",\"B02-6\",\"B03-9\"],\"面会施設・一般参加・患者説明/受診回避ORの標本・区間不一致。\"],\"H09-P007\":[[\"prior02\",\"B03-1\",\"B03-10\",\"B02-6\",\"B03-9\"],\"県週逼迫・配分ガイドライン/回顧施設・患者権利の施設患者識別子なし。\"],\"H09-P008\":[[\"prior02\",\"B01-7\"],\"県週逼迫と医療者の回答標本に県週・施設・回答者結合キーなし。\"],\"H09-P009\":[[\"P01-23\",\"B02-4\",\"B02-12\",\"B01-11\",\"C07-9\"],\"東京都例外は定性的、終末期例外は施設（B02-4/12同一数値）・PPEはICU回答者。一般参加率との共同キーなし。\"],\"H09-P010\":[[\"P01-23\",\"B02-12\",\"B01-11\",\"C07-9\",\"B02-6\",\"B03-9\"],\"例外制度/施設と一般参加・患者説明/受診回避ORの共通集団・時間なし。\"],\"H09-P011\":[[\"P01-23\",\"B02-4\",\"B02-12\",\"B01-11\",\"B02-6\",\"B03-9\"],\"終末期例外集計と説明調査は別研究・施設不明。B02-4/12の重複値を独立指標にしない。\"],\"H09-P012\":[[\"P01-23\",\"B02-12\",\"B01-11\",\"B01-7\"],\"ICU PPE460回答者とJNA/JAAM/JILPT健康標本は別調査、共通回答者・施設キーなし。\"],\"H09-P014\":[[\"B03-1\",\"B03-10\",\"B02-6\",\"B03-9\"],\"配分ガイドライン/施設回顧と患者説明/受診回避ORの共通施設・患者キーなし。倫理相談は権利結果ではない。\"],\"SUP-3\":[[\"H01-11\"],\"後遺症は2024年度八尾・札幌調査の感染後3/12/24月割合。感染時期・対象感染者の分母と全国日次感染規模の共通キーなし。\"],\"SUP-6\":[[\"C03-1\"],\"同一議事録の支給決定件数と決定額は既存2値。実受給人数・実支出でなく累計終期も不明。重複成果を作らない。\"],\"SUP-8\":[[\"prior02\",\"B01-5\",\"B01-7\"],\"県週逼迫、医師時間外労働年間換算P90、JNA/JAAM等の異標本健康指標に施設時点共通キーなし。\"],\"H09-J01\":[[\"P01-23\",\"B02-1\",\"B02-11\",\"P01-18\",\"B02-12\",\"C07-9\",\"B02-6\",\"B03-9\"],\"感染・制限・例外・参加・権利の同一施設/患者観測なし。定性的例外や一般参加率を数値代替しない。\"],\"CROSS-1\":[[\"prior04\",\"prior05\",\"C04-9\",\"H02-11\"],\"全国暦年の8概念代理指標を接続。新基準貧困率収録年のみ完全、自己申告/個人因果なし。\"]}")
now=lambda:datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat()
def git(*a): return subprocess.check_output(['git',*a])
def read(p): return git('show',SOURCE+':'+p)
def csvread(p): return list(csv.DictReader(io.StringIO(read(p).decode('utf-8-sig'))))
def sha(p): return git('rev-parse',SOURCE+':'+p).decode().strip()
def writej(p,j): Path(p).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def loadj(p): return json.loads(read(p))
def num(v):
    try: return Decimal(v).is_finite()
    except: return False
def index(rows,key):
    res={}
    for row in rows:
        k=key(row)
        assert k not in res, k
        res[k]=row
    return res
stamp=now()
M='management/ETHICS_HYPOTHESIS_MEASUREMENT_EVIDENCE_20261217.json'
CP='management/ETHICS_PROGRESS_CHECKPOINT_20261217.json'
CAT='management/MASTER_DATA_CATALOG.csv'
HAND='docs/ETHICS_RESEARCH_EXECUTION_HANDOFF.md'
REPORT='management/ETHICS_CANDIDATE_STRUCTURAL_JOIN_BATCH03_20261217.json'
data=loadj(M); candidates={c['id']:c for c in data['candidates'] if c['readiness_screen']['level']=='L1'}
assert set(candidates)==set(REASONS)
profiles={}
for id in sorted(set(i for ids,_ in REASONS.values() for i in ids)):
    p=PATHS[id]; rows=csvread(p)
    profiles[id]={'path':p,'blob_sha':sha(p),'sha256':hashlib.sha256(read(p)).hexdigest(),'rows':len(rows),'columns':len(rows[0]),'value_numeric':sum(num(x.get('value','')) for x in rows) if 'value' in rows[0] else None,'time_grains':sorted(set(x.get('time_grain','') for x in rows)),'region_levels':sorted(set(x.get('region_level','') for x in rows)),'period_start_min':min((x['period_start'] for x in rows if x.get('period_start')),default=''),'period_start_max':max((x['period_start'] for x in rows if x.get('period_start')),default='')}
outputs={}
def save(name, rows, keys):
    p='data/analysis_ready/'+name+'_20261217.csv'
    assert not Path(p).exists() and rows
    assert len(index(rows,lambda r:tuple(r[k] for k in keys)))==len(rows)
    with open(p,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    b=Path(p).read_bytes()
    assert list(csv.DictReader(io.StringIO(b.decode())))==rows
    outputs[name]={'path':p,'rows':len(rows),'columns':len(rows[0]),'sha256':hashlib.sha256(b).hexdigest(),'blob_sha':git('hash-object',p).decode().strip(),'keys':keys}
    return p
sales=index([x for x in csvread(PATHS['C04-9']) if x['time_grain']=='year' and x['calendar_basis']=='calendar' and x['region_code']=='00000' and x['indicator']=='76飲食店_売上高' and num(x['value'])],lambda x:x['period_start'][:4])
pol=index(csvread(PATHS['prior04']),lambda x:x['calendar_year'])
econ=index(csvread(PATHS['prior05']),lambda x:x['income_calendar_year'])
suicide=index([x for x in csvread(PATHS['H02-11']) if x['time_grain']=='year' and x['calendar_basis']=='calendar' and x['region_code']=='00000' and x['sex']=='total' and x['category_code']=='total' and num(x['value'])],lambda x:x['period_start'][:4])
h04=[]
for y in sorted(pol.keys() & sales.keys()):
    a,b=pol[y],sales[y]
    assert b['period_start']==y+'-01-01' and b['period_end']==y+'-12-31' and b['unit']=='百万円' and a['region_code']=='00000'
    h04.append(dict(calendar_year=y,region_code='00000',policy_stringency_daily_mean=a['policy_stringency_daily_mean'],policy_observed_days=a['policy_observed_days'],consumption_published_real_yoy_pct=a['consumption_published_real_yoy_pct'],consumption_household_type=a['consumption_household_type'],restaurant_sales_published_annual_million_JPY=b['value'],sales_source=b['source_url'],sales_locator=b['source_locator'],prior_join_path=PATHS['prior04'],prior_join_blob=sha(PATHS['prior04']),scope='national calendar year; published annual restaurant sales as reported (not sum, profit or all companies); real consumption growth, nominal sales; policy index not compliance',quality='HOLD',analysis_permission='NOT_AUTHORIZED',recorded_jst=stamp))
p04=save('H04_POLICY_CONSUMPTION_RESTAURANT_SALES_YEAR_JOIN',h04,['calendar_year','region_code'])
h03=[]
for y in sorted(econ.keys() & suicide.keys()):
    a,b=econ[y],suicide[y]
    if not num(a['relative_poverty_new_pct']): continue
    assert b['period_start']==y+'-01-01' and b['period_end']==y+'-12-31' and b['unit']=='人' and a['region_code']=='00000'
    h03.append(dict(income_calendar_year=y,region_code='00000',relative_poverty_new_pct=a['relative_poverty_new_pct'],relative_poverty_old_pct=a['relative_poverty_old_pct'],poverty_old_missing_reason=a['poverty_old_missing_reason'],poverty_new_locator=a['poverty_new_locator'],poverty_old_locator=a['poverty_old_locator'],suicide_deaths_NPA_total=b['value'],suicide_source=b['source_url'],suicide_locator=b['source_locator'],prior_join_path=PATHS['prior05'],prior_join_blob=sha(PATHS['prior05']),scope='national income/calendar year aggregate; NPA suicide deaths not depression prevalence or linked individuals',quality='HOLD',analysis_permission='NOT_AUTHORIZED',recorded_jst=stamp))
p03=save('H03_POVERTY_SUICIDE_INCOME_CALENDAR_YEAR_JOIN',h03,['income_calendar_year','region_code'])
cross=[]
for a in h04:
    y=a['calendar_year']
    if y not in econ or y not in suicide: continue
    b,c=econ[y],suicide[y]
    assert pol[y]['real_gdp_growth_pct']==b['real_gdp_growth_pct']
    row={k:a[k] for k in ['calendar_year','region_code','policy_stringency_daily_mean','consumption_published_real_yoy_pct','restaurant_sales_published_annual_million_JPY','sales_source','sales_locator']}
    row.update({k:b[k] for k in ['real_gdp_growth_pct','unemployment_rate_pct','nonregular_employees_10k','household_mean_nominal_income_10k_yen','income_missing_reason','relative_poverty_new_pct','relative_poverty_old_pct','poverty_missing_reason','poverty_old_missing_reason','poverty_new_locator','income_source_locator','unemployment_source_locator','real_gdp_source_url']})
    row.update(suicide_deaths_NPA_total=c['value'],suicide_source=c['source_url'],suicide_locator=c['source_locator'],h04_parent=p04,h05_parent=PATHS['prior05'],h05_blob=sha(PATHS['prior05']),scope='national calendar/income year aggregate proxies; no household or individual linkage; observed poverty only',quality='HOLD',analysis_permission='NOT_AUTHORIZED',recorded_jst=stamp)
    row['all_eight_concepts_numeric']='yes' if all(num(row[k]) for k in ['policy_stringency_daily_mean','consumption_published_real_yoy_pct','restaurant_sales_published_annual_million_JPY','real_gdp_growth_pct','unemployment_rate_pct','household_mean_nominal_income_10k_yen','relative_poverty_new_pct','suicide_deaths_NPA_total']) else 'no'
    cross.append(row)
pc=save('CROSS1_POLICY_CONSUMPTION_SALES_GDP_EMPLOYMENT_INCOME_POVERTY_SUICIDE_YEAR_JOIN',cross,['calendar_year','region_code'])
complete=[x['calendar_year'] for x in cross if x['all_eight_concepts_numeric']=='yes']
assert complete and len(h03)==2 and len(h04)==3
# one complete CROSS row: structural joint observation only, not method eligibility
joined={'H04-P002':(p04,len(h04)),'H03-P009':(p03,len(h03)),'CROSS-1':(pc,len(complete))}
results=[]
for cid,c in candidates.items():
    ids,reason=REASONS[cid]
    j=joined.get(cid)
    rec={'candidate_id':cid,'status':'L2_LIMITED_STRUCTURAL_PROXY' if j else 'L1_NO_COMPATIBLE_FULL_JOIN','reason':reason,'input_paths':[PATHS[i] for i in ids],'output':j[0] if j else None,'complete_numeric_keys':j[1] if j else 0,'recorded_jst':stamp,'analysis_permission':'NOT_GRANTED'}
    c['batch03_join_evidence']=rec
    if j:
        c['join_status']='STRUCTURAL_PROXY_JOIN_ONLY'
        c['readiness_screen'].update(level='L2',recorded_jst=stamp,basis=reason,status='VERIFIED_LOWER_BOUND_NOT_FINAL')
    results.append(rec)
counts=dict(collections.Counter(c['readiness_screen']['level'] for c in data['candidates']))
for level in ['L0','L1','L2','L3','L4','L5']: counts.setdefault(level,0)
data['readiness_screen'].update(recorded_jst=stamp,counts=counts)
data['recorded_jst']=stamp
report=dict(recorded_jst=stamp,source_commit=SOURCE,workflow_run_id=os.environ['GITHUB_RUN_ID'],reviewed_candidates=len(results),new_L2_candidates=list(joined),readiness_counts=counts,outputs=list(outputs.values()),candidate_results=results,source_profiles=profiles,complete_cross_years=complete,poverty_income_years=[x['income_calendar_year'] for x in h03],H04_years=[x['calendar_year'] for x in h04],analysis_permission='NOT_GRANTED',week_convention='HOLD_WEEK_CONVENTION_UNVERIFIED unchanged',note='No imputation, no statistical analysis, no new qualification; CROSS-1 only one complete key. Existing batch02 results reused. No independent observation inferred from marginal tables.')
writej(REPORT,report); writej(M,data)
cp=loadj(CP); cp['recorded_jst']=stamp; cp['candidate_structural_join_batch03']={k:report[k] for k in ['recorded_jst','source_commit','workflow_run_id','reviewed_candidates','new_L2_candidates','readiness_counts','complete_cross_years','poverty_income_years','H04_years','analysis_permission','week_convention']}; cp['candidate_structural_join_batch03']['report']=REPORT
writej(CP,cp)
with open(HAND,'a',encoding='utf-8') as f:
    f.write('\n## 候補別実数値結合 第3バッチ\n\n'+stamp+' JST：残L1 28件を判定、L2限定追加 '+str(list(joined))+'、到達段階 '+str(counts)+'。H04 '+str(len(h04))+'年、H03 '+str(len(h03))+'所得年、CROSS '+str(len(cross))+'年・完全キー '+str(complete)+'。25件は共通キー不成立等のためL1維持。H05の貧困率は既存2所得年以外を補完しない。'+REPORT+'。欠測補完・重複作成・本分析なし。HOLD/NOT_AUTHORIZED維持。\n')
cat=csvread(CAT); header=list(cat[0]); relevant={'P01-2','C04-9','C05-8','H02-11','X01-19','C02-2','C02-6','C05-4'}
for row in cat:
    if row['項目ID'] in relevant:
        row['備考']=(row['備考'] or '')+'; '+stamp+' JST 第3バッチ構造結合・適格性未承認 '+REPORT
        row['最終更新日時JST']=stamp
with open(CAT,'w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=header,quoting=csv.QUOTE_ALL,lineterminator='\n');w.writeheader();w.writerows(cat)
assert len(cat)==110
files=[x['path'] for x in outputs.values()]+[REPORT,M,CP,CAT,HAND]
git('add',*files); git('commit','-m','Save batch03 structural joins and candidate-specific blockers')
git('push','origin','HEAD:'+BRANCH); git('fetch','origin',BRANCH)
assert git('rev-parse','FETCH_HEAD')==git('rev-parse','HEAD')
for p in files:
    assert git('show','FETCH_HEAD:'+p)==Path(p).read_bytes(),p
    print('READBACK_PASS',p,git('rev-parse','FETCH_HEAD:'+p).decode().strip(),hashlib.sha256(Path(p).read_bytes()).hexdigest(),flush=True)
print(json.dumps({'readiness_counts':counts,'outputs':outputs,'complete_cross_years':complete},ensure_ascii=False),flush=True)
