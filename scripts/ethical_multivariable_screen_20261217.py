#!/usr/bin/env python3
"""Reproducible exploratory join/eligibility screen; no inferential fit or authorization change.
Run from checked-out repository root: python scripts/ethical_multivariable_screen_20261217.py
Optional --compact-inputs uses a local directory with identical selected CSV fields.
"""
import argparse, datetime as dt, hashlib, json, pathlib
import numpy as np
import pandas as pd
P=argparse.ArgumentParser()
P.add_argument('--root',default='.')
P.add_argument('--compact-inputs',default=None)
P.add_argument('--profile',default=None)
P.add_argument('--output',default='data/analysis_results/ethical_multivariable_screen_20261217')
a=P.parse_args()
root=pathlib.Path(a.root); out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=True)
base='data/analysis_unified/rh10/collection_v1/'
sources={}
metadata=json.load(open(pathlib.Path(a.compact_inputs)/'metadata.json')) if a.compact_inputs else {}
def path(p):
    return pathlib.Path(a.compact_inputs)/p.replace('/','__') if a.compact_inputs else root/p
def record(p):
    file=path(p)
    if p not in sources:
        b=file.read_bytes()
        if a.compact_inputs:
            sources[p]={'git_blob_sha':metadata[p]['source_sha'],'local_projection_sha256':hashlib.sha256(b).hexdigest(),'representation':'selected field projection or complete small file'}
        else:
            sources[p]={'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'sha256':hashlib.sha256(b).hexdigest(),'representation':'repository full file'}
    return file
def csv(p):return pd.read_csv(record(p),dtype=str,keep_default_na=False)
def jsonfile(p):return json.load(open(record(p),encoding='utf8'))
def uni(id):return csv(base+id+'.csv')
def numeric(s):return pd.to_numeric(s,errors='coerce').replace([np.inf,-np.inf],np.nan)
def series(df, name):
    assert df.region_level.eq('national').all()
    assert not df.duplicated(['period_start','period_end']).any(),name
    d=pd.DataFrame({name:numeric(df.value).values},index=pd.to_datetime(df.period_start))
    assert not d.index.duplicated().any(),name
    return d[name].dropna().sort_index()
def exact_agg(s,freq,op):
    # Complete intervals only: every expected day/month present; no partial periods or zero-filling.
    if freq=='month':
        g=s.groupby(s.index.to_period('M'))
        return pd.Series({k: (v.mean() if op=='mean' else v.sum()) for k,v in g if len(v)==k.days_in_month},dtype=float)
    if freq=='week':
        g=s.groupby(s.index.to_period('W-SUN'))
        return pd.Series({k:(v.mean() if op=='mean' else v.sum()) for k,v in g if len(v)==7},dtype=float)
    if freq=='fiscal-day':
        g=s.groupby(s.index.to_period('Y-MAR'))
        return pd.Series({k:(v.mean() if op=='mean' else v.sum()) for k,v in g if len(v)==(k.end_time.normalize()-k.start_time.normalize()).days+1},dtype=float)
    if freq=='fiscal-month':
        g=s.groupby(s.index.to_period('Y-MAR'))
        return pd.Series({k:v.mean() for k,v in g if len(v)==12},dtype=float)
def native(s,freq): return pd.Series(s.values,index=s.index.to_period(freq),name=s.name)
def join(*s):return pd.concat(s,axis=1,join='inner').dropna().sort_index()
def annual_pop(periods,pop):
    return pd.Series([pop[k.start_time.year] for k in periods],index=periods)
def summarize(df): 
    return {c:{'min':float(df[c].min()),'max':float(df[c].max()),'mean':float(df[c].mean()),'distinct':int(df[c].nunique())} for c in df.select_dtypes(include='number') if len(df)}
def design(df,xs,y,grain):
    # Diagnostics of predictor matrix only; no fit of outcome, no p values.
    if len(df)<4:return {'status':'insufficient_rows'}
    x=df[xs].astype(float)
    if (x.std(ddof=0)==0).any() or df[y].nunique()<2:return {'status':'constant_predictor_or_outcome'}
    z=(x-x.mean())/x.std(ddof=0);mat=np.column_stack([np.ones(len(z)),z])
    rank=int(np.linalg.matrix_rank(mat))
    r=float(z.iloc[:,0].corr(z.iloc[:,1]))
    vif=None if abs(r)>=1-1e-12 else 1/(1-r*r)
    result={'status':'matrix_diagnostic_only','predictor_rank':rank,'predictor_columns_including_intercept':int(mat.shape[1]),'predictor_pair_r':r,'two_predictor_vif':vif}
    if grain in ('week','month'):
        # Sensitivity specification: linear trend + calendar month effects; month or week-start month.
        season=pd.get_dummies(pd.Index([p.start_time.month for p in df.index]),drop_first=True,dtype=float).to_numpy()
        adj=np.column_stack([mat,np.arange(len(z)),season]);result.update(adjusted_rank=int(np.linalg.matrix_rank(adj)),adjusted_columns=int(adj.shape[1]),adjusted_residual_df=int(len(z)-np.linalg.matrix_rank(adj)))
    return result
results=[]
def lagged_infection(d,s,grain):
    # Pre-specified diagnostic sensitivity: prior complete week/month, not same-period mediator.
    freq='week' if grain=='week' else 'month'
    z=exact_agg(s,freq,'sum')
    z=z.rename('prior_cases_sum')
    z.index=z.index+1
    d=join(*[d[c] for c in d.columns],z)
    # Denominator year refers to source period of the lag (not the outcome period).
    d['prior_cases_per100k_proxy']=d.prior_cases_sum/pd.Series([pop[(v-1).start_time.year] for v in d.index],index=d.index)*100000
    return d
def adjusted_rank_three(d,x,y,z):
    if len(d)<5:return {'status':'insufficient_rows'}
    v=d[[*x,z]].astype(float)
    if (v.std(ddof=0)==0).any():return {'status':'constant_predictor'}
    t=((v-v.mean())/v.std(ddof=0)).to_numpy()
    mat=np.column_stack([np.ones(len(v)),t]);r=np.linalg.matrix_rank(mat)
    season=pd.get_dummies(pd.Index([p.start_time.month for p in d.index]),drop_first=True,dtype=float).to_numpy()
    adj=np.column_stack([mat,np.arange(len(v)),season])
    adj_rank=int(np.linalg.matrix_rank(adj))
    return {'status':'matrix_diagnostic_only','n':len(d),'predictor_rank':int(r),'predictor_columns':4,'adjusted_rank':adj_rank,'adjusted_columns':int(adj.shape[1]),'adjusted_residual_df':int(len(v)-adj_rank),'note':'Prior infection is a candidate pre-period confounder; contemporaneous intermediate not treated as a confounder. No causal or inferential result.'}
def save_lag(num,base,case_series,x,y,grain):
    data=lagged_infection(base,case_series,grain)
    r=save(num,'prior_infection_sensitivity',data,x,y,grain,'Supplemental pre-reporting-change prior-period case adjustment candidate; lag must be same complete reporting regime; observed periods only. Prior cases may themselves reflect earlier policy; no causal interpretation.',kind='sensitivity_exact_period')
    r['three_predictor_design']=adjusted_rank_three(data,x,y,'prior_cases_per100k_proxy')
def save(num,variant,df,xs,y,grain,reason,kind='exact_period',diagnostics=True):
    assert not df.index.duplicated().any()
    assert df.notna().all().all()
    f=f'path_{num:02}_{variant}.csv'
    d=df.copy()
    if isinstance(d.index,pd.PeriodIndex):
        d.insert(0,'period_start',[str(p.start_time.date()) for p in d.index])
        d.insert(1,'period_end',[str(p.end_time.date()) for p in d.index])
    else:
        d.insert(0,'observation_key',d.index.astype(str))
    d['status']='HOLD_NOT_AUTHORIZED'
    d.to_csv(out/f,index=False,float_format='%.12g')
    res={'candidate':num,'variant':variant,'file':f,'kind':kind,'n':len(df),'grain':grain,'interval_start':str(df.index.min()) if len(df) else None,'interval_end':str(df.index.max()) if len(df) else None,'x':xs,'y':y,'reason':reason,'M01':summarize(df),'M06_M07_design':design(df,xs,y,grain) if diagnostics else {'status':'not_applicable_mixed_grid'},'authorization':'NOT_AUTHORIZED','inference':'NOT_RUN'}
    if grain=='mixed_snapshot_week':
        res.update(interval_start=str(df.week_start.min()),interval_end=str(df.week_end.max()),snapshots=int(df.snapshot_date.nunique()),prefectures=int(df.region_code.nunique()),fire_headquarters=int(df.fire_department.nunique()),unique_prefecture_snapshot_keys=int(df[['region_code','snapshot_date']].drop_duplicates().shape[0]))
    if grain=='fiscal_year':
        res.update(interval_start=str(df.index.min().start_time.date()),interval_end=str(df.index.max().end_time.date()))
    results.append(res)
    return res
def block(num,why):
    results.append({'candidate':num,'variant':'blocked','kind':'no_valid_exact_join','n':0,'reason':why,'authorization':'NOT_AUTHORIZED','inference':'NOT_RUN'})
p=uni('P01-2');si=series(p[p.time_grain=='day'],'stringency_mean')
e=uni('E00-1');sev=uni('E00-7');severe=series(sev[sev.category_code=='重症者報告数'],'severe_mean')
popfile='data/processed/demography/national_population_2017_2024.csv'
popd=csv(popfile);pop={int(x.year):float(x.population_thousands)*1000 for x in popd.itertuples()}
for suffix in ['pre20220926','post20220926']:
    cases=series(e[e.definition_version.str.endswith(':'+suffix)],'cases_sum')
    d=join(exact_agg(si,'week','mean').rename('stringency_mean'),exact_agg(cases,'week','sum').rename('cases_sum'),exact_agg(severe,'week','mean').rename('severe_mean'))
    d['population_oct1_proxy']=annual_pop(d.index,pop); d['severe_per100k_proxy']=d.severe_mean/d.population_oct1_proxy*100000
    d['cases_per100k_proxy']=d.cases_sum/d.population_oct1_proxy*100000
    save(1,suffix,d,['stringency_mean','cases_per100k_proxy'],'severe_per100k_proxy','week','Full Monday-Sunday weeks, separate case-reporting regimes; severe stock weekly mean; annual Oct 1 denominator proxy (week start year); same-week infection may be mediator or reverse causality, not pre-policy confounder.')
    if suffix=='pre20220926':
        pre_cases=cases
        save_lag(1,d,pre_cases,['stringency_mean','cases_per100k_proxy'],'severe_per100k_proxy','week')
vax=uni('E00-13');deaths=uni('E00-8')
block(2,'E00-13 vaccination rates: national snapshot 2024-03-31; prefecture counts 2024-09-24. E00-7/8 end 2023-05-08; no overlap, no historical exposure rate.')
results[-1]['source_evidence']={'E00-13':{'national_dates':sorted(vax.loc[vax.region_level=='national','period_start'].unique()),'prefecture_dates':sorted(vax.loc[vax.region_level=='prefecture','period_start'].unique()),'native_grains':sorted(vax.time_grain.unique())},'E00-7_last':str(sev.period_end.max()),'E00-8_last':str(deaths.period_end.max())}
# 3: auxiliary mixed-time sample, no transport denominator, never use as complete prefecture incidence.
fdp='data/analysis_confirmed/d_group_fdma_policy_weekly_20261216.csv'
fd=csv(fdp);fd['transport_difficulty_total']=numeric(fd.transport_difficulty_total)
fd=fd[fd.transport_difficulty_total.notna() & fd.weekly_original_total_reconciles.eq('PASS') & fd.source_cell_status.eq('NUMERIC')].copy()
fd['priority_days_lower']=numeric(fd.priority_days_lower);fd['priority_days_upper']=numeric(fd.priority_days_upper)
fd=fd[fd.priority_days_lower.eq(fd.priority_days_upper) & pd.to_datetime(fd.week_start).between('2021-03-29','2022-03-21')]
pc=csv('data/processed/demography/prefecture_population_2021_2024.csv')
pc=pc[pc.year=='2021'];assert pc.prefecture_name.nunique()==47 and pc.prefecture_code.nunique()==47
mapping={r.prefecture_name:f'{int(r.prefecture_code):02d}000' for r in pc.itertuples()}
fd['region_code']=fd.prefecture.map(mapping);assert fd.region_code.notna().all()
g=csv('data/analysis_unified/rh10/derived/DERIVED-BED-OCCUPANCY.csv');g['occupancy_pct']=numeric(g.value)
g['snapshot_date']=g.period_start;g['week_start']=(pd.to_datetime(g.period_start)-pd.to_timedelta(pd.to_datetime(g.period_start).dt.weekday,unit='D')).dt.strftime('%Y-%m-%d')
assert not g.duplicated(['region_code','week_start']).any()
mix=fd.merge(g[['region_code','week_start','snapshot_date','occupancy_pct','numerator','denominator']],on=['region_code','week_start'],validate='many_to_one').dropna(subset=['occupancy_pct'])
mix=mix[['region_code','prefecture','fire_department','week_start','week_end','snapshot_date','priority_days_lower','occupancy_pct','numerator','denominator','transport_difficulty_total']].rename(columns={'priority_days_lower':'priority_days','numerator':'reported_inpatients','denominator':'reported_ready_beds'})
mix=mix.set_index(mix.region_code+'|'+mix.fire_department+'|'+mix.week_start).sort_index()
save(3,'snapshot_week_auxiliary',mix,['priority_days','occupancy_pct'],'transport_difficulty_total','mixed_snapshot_week','No exact matched observation grain or total transport denominator: same-week snapshot at prefecture vs sampled fire headquarters weekly number. Auxiliary only; prefecture occupancy not fire-headquarters occupancy; do not fit or treat 52 headquarters as independent prefectures.',kind='auxiliary_mixed_grain',diagnostics=False)
# 4: monthly verified series, source H01-1 rather than historic incorrect merged data.
h=uni('H01-1');h=series(h,'allcause_deaths')
outpatient=csv('data/analysis_unified/rh10/revisions/A02-1_national_monthly_v1.csv')
op=series(outpatient[outpatient.category_code=='hospital_type=all'],'outpatient_visits')
d=join(exact_agg(si,'month','mean').rename('stringency_mean'),native(op,'M'),native(h,'M'))
d['population_oct1_proxy']=annual_pop(d.index,pop);d['allcause_deaths_per100k_proxy']=d.allcause_deaths/d.population_oct1_proxy*100000;d['outpatient_visits_per100k_proxy']=d.outpatient_visits/d.population_oct1_proxy*100000
cor=csv('data/analysis_confirmed/national_month_epi_outcome_join_20261216.csv');cor=cor[cor.candidate_id=='448'].set_index('month').y_value.astype(float)
compare=d.allcause_deaths.rename(index=str).reindex(cor.index)
matched=int(np.isclose(cor,compare,atol=0,rtol=0).sum())
r=save(4,'monthly',d,['stringency_mean','outpatient_visits_per100k_proxy'],'allcause_deaths_per100k_proxy','month','H01-1 native counts; A02-1 all-hospital outpatient visits not unique patients; annual Oct 1 population proxy. Seasonality, trend, age structure, infection, reverse causality; no causal mediation.')
r['corrected_join_overlap_reconciliation']={'match':matched,'compared':len(cor),'note':'Compared with candidate 448 corrected all-cause column; independently retrieved original QA still pending.'}
save_lag(4,d.loc[d.index<=pd.Period('2022-08',freq='M')],pre_cases,['stringency_mean','outpatient_visits_per100k_proxy'],'allcause_deaths_per100k_proxy','month')
# 5: use previously recorded official e-Stat values, verify the 36 month source join.
audit=jsonfile('data/analysis_results/methodology_v12_labour_m01/official_baseline_audit_20261216.json')
ur=pd.Series({pd.Period(x['month'],freq='M'):float(x['rate']) for x in audit['source_values']},name='unemployment_pct')
refur=csv('data/analysis_ready/P_C02_UNEMPLOYMENT_MONTH_JOIN_CANDIDATE_20261215.csv').set_index('month').unemployment_rate_pct.astype(float)
assert len(refur)==36 and all(ur.loc[pd.Period(k,freq='M')]==v for k,v in refur.items())
su=uni('H02-11');s=series(su[(su.time_grain=='month') & (su.sex=='total') & su.series_id.str.startswith('3f6060de')],'suicide_deaths')
d=join(exact_agg(si,'month','mean').rename('stringency_mean'),ur,native(s,'M'))
d['population_oct1_proxy']=annual_pop(d.index,pop);d['suicide_deaths_per100k_proxy']=d.suicide_deaths/d.population_oct1_proxy*100000
r=save(5,'monthly',d,['stringency_mean','unemployment_pct'],'suicide_deaths_per100k_proxy','month','Official saved monthly e-Stat 0003005865 values; annual rates not interpolated. Annual Oct 1 denominator proxy; ecological, seasonal, economic trend and reverse causality.')
r['unemployment_source_comparison']={'match':36,'compared':36}
save_lag(5,d.loc[d.index<=pd.Period('2022-08',freq='M')],pre_cases,['stringency_mean','unemployment_pct'],'suicide_deaths_per100k_proxy','month')
block(6,'H04-9 artifact: 3,060 finite-value native groups (not 5,424 aligned observations); all group units are people, no verified eligible-population denominator for utilization rate; post-2020 national groups sparse (at most 3 nonconsecutive September observations).')
# 7: fixed endpoint (18-month child checkup attendance) and full fiscal-year pre-break count data.
hh=uni('H05-5')
check=series(hh[(hh.indicator=='乳幼児健診：agency_published_attendance_rate') & (hh.category_code=='toddler_checkup;18_months') & (hh.unit=='%')],'checkup_18month_pct')
pre=series(e[e.definition_version.str.endswith(':pre20220926')],'cases_sum')
d=join(exact_agg(si,'fiscal-day','mean').rename('stringency_mean'),exact_agg(pre,'fiscal-day','sum').rename('reported_cases_sum'),native(check,'Y-MAR'))
save(7,'fiscal',d,['stringency_mean','reported_cases_sum'],'checkup_18month_pct','fiscal_year','18-month published checkup rate selected by subject; exact full fiscal years only; exclude FY2022 because case regime changes and policy ends December. Descriptive only; insufficient n.')
school=uni('P01-8');score=uni('C01-1');absent=uni('C01-12')
block(8,'C01-12 rate only FY2024 (47 prefectures and national); C01-1 national test FY2019/FY2021 only; no overlap with outcome rate. P01-8 ordinal school-closing code is not actual closure day count.')
results[-1]['source_evidence']={'C01-12_rate_starts':sorted(absent.loc[absent.unit.str.contains('在籍児童生徒'),'period_start'].unique()),'C01-1_starts':sorted(score.period_start.unique()),'P01-8_units':sorted(school.unit.unique()),'P01-8_last':str(school.period_end.max())}
hours=uni('P01-10');sales=csv('data/analysis_unified/rh10/revisions/C04-9_adjusted_v1.csv');unemp=uni('C02-2')
block(9,'P01-10 Tokyo interval/administrative observations only; C04-9 and C02-2 national month series. No matching geographic scope; no substitution with nationwide stringency.')
results[-1]['source_evidence']={'P01-10':{'regions':sorted(hours.region_code.unique()),'grain':sorted(hours.time_grain.unique()),'starts':sorted(hours.period_start.unique()),'ends':sorted(hours.period_end.unique())},'C04-9_adjusted_regions':sorted(sales.region_code.unique()),'C02-2_native_regions':sorted(unemp.region_code.unique())}
# 10: observed full fiscal years; C6 ordinal >0 days not actual compliance; monthly average not fiscal-year official rate.
stay=uni('P01-12');st=series(stay[stay.time_grain=='day'],'stayhome_code')
stpositive=(st>0).astype(float)
urdates=pd.Series(ur.values,index=ur.index.to_timestamp(),name='unemployment_pct')
ab=uni('C06-2');ab=series(ab[ab.indicator=='child_guidance_centers_handled_abuse_cases'],'child_abuse_handled_cases')
d=join(exact_agg(stpositive,'fiscal-day','sum').rename('stayhome_code_positive_days'),exact_agg(urdates,'fiscal-month','mean').rename('mean_monthly_unemployment_pct'),native(ab,'Y-MAR'))
save(10,'fiscal',d,['stayhome_code_positive_days','mean_monthly_unemployment_pct'],'child_abuse_handled_cases','fiscal_year','National fiscal full years only; C6>0 counts days with policy code (not adherence), mean of 12 published monthly unemployment rates not official FY unemployment rate. Consultations handled, not incidence. No eligible child denominator for rate; descriptive only.')
assert set(r['candidate'] for r in results)==set(range(1,11))
# Candidate-specific method gate: statistical feasibility is distinct from permissions.
for r in results:
    kind=r['kind'];num=r['candidate']
    if kind=='no_valid_exact_join':
        r['method_gate']={'M06':'BLOCKED_NO_EXACT_SERIES','M07':'BLOCKED_NO_EXACT_SERIES','M09':'BLOCKED_NO_EXACT_PANEL'}
    elif kind=='auxiliary_mixed_grain':
        r['method_gate']={'M06':'HOLD_MIXED_GRAIN_NO_DENOMINATOR','M07':'HOLD_MIXED_GRAIN_NO_DENOMINATOR','M09':'HOLD_MIXED_GRAIN_NO_DENOMINATOR'}
    elif r['n']<3:
        r['method_gate']={'M06':'INSUFFICIENT_N','M07':'INSUFFICIENT_N','M09':'NOT_PANEL'}
    elif num==1 and 'post' in r['variant']:
        r['method_gate']={'M06':'HOLD_SMALL_N_CONFOUNDER_UNSPECIFIED','M07':'HOLD_SMALL_N_SEASONAL_ADJUSTMENT','M09':'NOT_PANEL'}
    elif kind=='sensitivity_exact_period':
        r['method_gate']={'M06':'PRE_PERIOD_CONFOUNDER_CANDIDATE_PENDING_QA_AND_AUTHORIZATION','M07':'FULL_DESIGN_DIAGNOSTIC_PENDING_QA_AND_AUTHORIZATION','M09':'NOT_PANEL'}
    else:
        r['method_gate']={'M06':'HOLD_CONTEMPORANEOUS_INTERMEDIATE_NOT_CONFOUNDER','M07':'MATRIX_FEASIBLE_PENDING_QA_AND_AUTHORIZATION','M09':'NOT_PANEL'}
profile_summary=None
if a.profile:
    pr=json.load(open(a.profile));assert len(pr['rows'])==36
    profile_summary={'items':len(pr['rows']),'files':sum('groups' in x for x in pr['rows']),'rows':sum(x.get('rows',0) for x in pr['rows']),'numeric':sum(x.get('numeric',0) for x in pr['rows']),'groups':sum(len(x.get('groups',[])) for x in pr['rows']),'duplicate_key_groups':sum(g['duplicate_keys']>0 for x in pr['rows'] for g in x.get('groups',[])),'priority':{x['id']:{'groups':len(x.get('groups',[])),'numeric':x.get('numeric',0),'duplicate_keys_groups':sum(g['duplicate_keys']>0 for g in x.get('groups',[]))} for x in pr['rows'] if x['id'] in {'E00-7','E00-8','A01-1','H01-1','H02-11','H04-9','H05-5','C01-12','C02-2','C06-2'}}}
for r in results:
    if r.get('file'):
        b=(out/r['file']).read_bytes()
        r['file_sha256']=hashlib.sha256(b).hexdigest()
        r['file_bytes']=len(b)
recorded=dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat()
summary={'recorded_jst':recorded,'source_profile':profile_summary,'scope':'Structural screening and M01 descriptive only; formal gates unchanged. No regression, significance test, causal path or mediation claim. M06/M07 numerical matrix checks are not authorization. M09 requires compatible geographic panel, repeated periods and within-region policy variation; no qualifying candidate in this run.','source_profile_run_id':49938369274,'source_profile_artifact_id':17063343079,'source_profile_zip_sha256':'100252d7f564b55b2f32f9f2233722b5544b7fb432f43bbe2a0347e47a625199','sources':sources,'results':results}
json.dump(summary,open(out/'summary.json','w',encoding='utf8'),ensure_ascii=False,indent=2,allow_nan=False)
print(json.dumps([{k:v for k,v in r.items() if k in ('candidate','variant','n','kind','interval_start','interval_end','M06_M07_design','corrected_join_overlap_reconciliation','unemployment_source_comparison')} for r in results],ensure_ascii=False,indent=2))
