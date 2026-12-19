// Usage: node replay.cjs output.csv survey_aggregate.csv national_daily_policy_epi.csv
const fs=require('node:fs');
const audit=(texts)=>{
function parse(txt){const [head,...lines]=txt.trimEnd().split(/\r?\n/);const k=head.split(",");return lines.map(l=>{const v=l.split(",");if(v.length!==k.length)throw Error("CSV column count");return Object.fromEntries(k.map((x,i)=>[x,v[i]]))})}
const [out,source,policy]=texts.map(parse);
const index=(rows,f)=>{const m=new Map;for(const x of rows){const k=f(x);if(m.has(k))throw Error("duplicate "+k);m.set(k,x)}return m};
const k=x=>x.wave_number+"|"+x.variable;
const s=index(source.filter(x=>x.region==="Japan"),k), d=index(policy,x=>x.date), o=index(out,k);
const cols={wave_label:"wave_label",survey_window_first_response_date:"response_min_date",survey_window_last_response_date:"response_max_date",survey_n:"survey_n",valid_n:"valid_n",missing_n:"missing_n",survey_weight_sum_valid:"weight_sum_valid",survey_weighted_always_pct:"weighted_always_pct",survey_weighted_always_or_frequently_pct:"weighted_always_or_frequently_pct"};
const waves=new Map, issues=[];let fields=0, flags=0, eligible=0, lag_fields=0;
const pieces=[["prior_first_response_policy_7d","valid_days","mean","stringency_index",-7,-1],["prior_first_response_policy_14d","valid_days","mean","stringency_index",-14,-1],["prior_first_response_cases_7d","valid_days","sum","new_positive_reports",-7,-1],...[1,8,15,22].map(i=>["after_last_response_cases_days_"+i+"to"+(i+6),"valid","sum","new_positive_reports",i,i+6])];
const datecols=["actual_respondent_days","actual_respondent_dates_semicolon","actual_min_day_weight","actual_max_day_weight","google_respondent_days_with_complete_6_metrics","policy_respondent_days_with_values","cases_respondent_days_with_values","policy_survey_day_weighted_mean","cases_survey_day_weighted_daily_mean","observed_response_date_alignment_status"];
for(const [id,x] of o){
 const y=s.get(id);
 const err=[];
 if(!y)err.push("missing national aggregate");
 else for(const [to,from] of Object.entries(cols)){fields++;if(x[to]!==y[from])err.push(to)}
 if(x.region!=="Japan"||!x.analysis_status.startsWith("NOT_AUTHORIZED"))err.push("scope or gate");
 const z=x.actual_respondent_dates_semicolon.split(";");
 const first=z[0],last=z.at(-1);
 const window=(Date.parse(last)-Date.parse(first))/86400000+1;
 if(!z.every((v,i)=>/^\d{4}-\d\d-\d\d$/.test(v)&&(!i||v>z[i-1]))||first!==x.survey_window_first_response_date||last!==x.survey_window_last_response_date||z.length!==+x.actual_respondent_days||window!==+x.survey_window_calendar_days)err.push("dates/window");
 const pv=z.map(t=>d.get(t)?.stringency_index).filter(v=>v!=null&&v!=="").map(Number);
 const cv=z.map(t=>d.get(t)?.new_positive_reports).filter(v=>v!=null&&v!=="").map(Number);
 for(const [v,count,mean] of [[pv,"policy_respondent_days_with_values","policy_survey_day_weighted_mean"],[cv,"cases_respondent_days_with_values","cases_survey_day_weighted_daily_mean"]]){
   flags++;if(v.length!==+x[count]||(v.length!==z.length?x[mean]!=="":x[mean]===""||(+x[mean]<Math.min(...v)-0.000001||+x[mean]>Math.max(...v)+0.000001))) err.push(count+" or outside convex range");
 }
 if(+x.valid_n===0&&(x.survey_weighted_always_pct!==""||x.survey_weighted_always_or_frequently_pct!==""))err.push("missing converted to numeric");
 if("prior_first_response_policy_7d_valid_days" in x){
 for(const [root,ct,agg,col,lo,hi] of pieces){
  const base=Date.parse(lo<0?first:last), vals=[];
  for(let i=lo;i<=hi;i++){const v=d.get(new Date(base+i*86400000).toISOString().slice(0,10))?.[col];if(v!=null&&v!=="") vals.push(Number(v))}
  const actual=x[root+"_"+agg], total=vals.reduce((a,b)=>a+b,0), expected=agg==="mean"?total/vals.length:total;
  lag_fields+=2;
  if(+x[root+"_"+ct]!==vals.length||(vals.length<hi-lo+1?actual!=="":actual===""||Math.abs(+actual-expected)>0.000001))err.push(root);
 }
}
const signature=JSON.stringify(datecols.map(c=>x[c]));
 const w=waves.get(x.wave_number)??{days:z.length,window,policy:pv.length,cases:cv.length,signature,num:0};w.num++;
 if(w.signature!==signature)err.push("wave alignment differs by item");
 waves.set(x.wave_number,w);
 if(pv.length===z.length&&cv.length===z.length&&+x.valid_n>=30)eligible++;
 if(err.length)issues.push([id,err]);
}
const w=[...waves.values()];return {rows:o.size,aggregate_rows:s.size,fields,coverage_checks:flags,lag_fields,issues,missing_output:[...s.keys()].filter(id=>!o.has(id)),waves:w.length,respondent_days:w.reduce((s,x)=>s+x.days,0),gap_waves:w.filter(x=>x.days<x.window).length,full_policy_case:w.filter(x=>x.policy===x.days&&x.cases===x.days).length,waves_wrong_size:w.filter(x=>x.num!==12).length,rows_eligible_count_only:eligible};
};
console.log(JSON.stringify(audit(process.argv.slice(2).map(path=>fs.readFileSync(path,'utf8'))),null,2));
