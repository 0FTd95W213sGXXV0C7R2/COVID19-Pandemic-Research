import {readFileSync} from "node:fs";
function check(w){
const rows=w.trimEnd().split("\n").map(l=>{if(!/^"[^"]*"(,"[^"]*")*$/.test(l))throw Error("CSV dialect changed");return l.slice(1,-1).split('","')});
const h=rows.shift();if(new Set(h).size!==h.length||rows.some(r=>r.length!==h.length))throw Error("shape");const R=rows.map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]])));
const map=new Map(R.map(r=>[r.week_start,r]));if(map.size!==126||R.length!==126)throw Error("weekly key");
const add=(s,n)=>new Date(Date.parse(s+"T00:00:00Z")+n*86400000).toISOString().slice(0,10);
const has=x=>typeof x==="string"&&x!==""&&Number.isFinite(Number(x));
const pre=r=>r?.positive_report_regime==="PRE_20220926";
const stats={},pairs={},bad=[];
function equal(r,k,v,rel){
 if(!(k in r))throw Error(k);
 const x=r[k],ok=typeof v==="number"?(has(x)&&Math.abs(Number(x)-v)<=1e-8):x===v;
 const s=stats[rel]??={n:0,off:0};s.n++;if(!ok){s.off++;bad.push([r.week_start,k,x,v]);}
}
function cnt(rel,n,ok,strict,origin){const x=pairs[rel+":"+n]??={all:0,pre:0,originPre:0};if(ok){x.all++;if(strict)x.pre++;if(origin)x.originPre++;}}
for(const r of R){
 const at=n=>map.get(add(r.week_start,n*7)),past=at(-1),S="severe_daily_mean",F="transport_difficulty_52_departments_sum",D="death_report_increment_sum",G="e06_gmis_snapshot_numeric_flag",C="new_positive_reports_sum";
 if(r.week_end!==add(r.week_start,6)||r.days!=="7"||!["PRE_20220926","POST_20220926"].includes(r.positive_report_regime)||r.analysis_permission!=="NOT_AUTHORIZED")throw Error("week scope");
 equal(r,"epi_e03_case_week_pre_change_flag",String(+pre(r)),"E03");
 equal(r,"epi_e03_prior_1week_severe_stock_mean",has(past?.[S])?+past[S]:"","E03");
 equal(r,"epi_e03_current_severe_stock_mean_change_prior1",has(past?.[S])&&has(r[S])?+r[S]-+past[S]:"","E03");
 equal(r,"epi_e03_critical_incidence_available_flag","0","E03");
 for(let n=0;n<=3;n++){
 const z=at(n),sev=has(z?.[S]),srcSev=has(r[S]),cas=has(r[C]),fd=has(z?.[F]),srcFd=has(r[F]),dst=has(z?.[D]),gmis=r[G]==="1",vrs=r.vrs_observed_days==="7"&&has(r.vrs_second_week_sum)&&has(r.vrs_third_week_sum);
 const A=cas&&sev,B=srcSev&&fd,E=srcSev&&dst,F8=srcFd&&dst,G8=gmis&&dst,strict=pre(r)&&pre(z);
 for(const [k,o] of Object.entries({E03:A,E04:vrs&&has(z?.[C]),E05:vrs&&sev,E06:B,E07:E,E08_FDMA:F8,E08_GMIS:G8}))cnt(k,n,o,strict,pre(r));
 const k=n===0?"sameweek":"next"+n+"week";
 equal(r,"e07_"+k+"_numeric_flag",String(+E),"E07");
 equal(r,"e08_fdma_"+k+"_death_numeric_flag",String(+F8),"E08");
 equal(r,"e08_gmis_"+k+"_death_numeric_flag",String(+G8),"E08");
 if(n===0){equal(r,"e06_sameweek_severe_fdma_numeric_flag",String(+B),"E06");continue;}
 equal(r,"epi_e03_next_"+n+"week_start",add(r.week_start,n*7),"E03");
 equal(r,"epi_e03_next_"+n+"week_severe_stock_mean",sev?+z[S]:"","E03");
 equal(r,"epi_e03_case_and_next_"+n+"week_pre_change_flag",String(+(A&&strict)),"E03");
 equal(r,"e06_"+k+"_qa_flag",String(+B),"E06");
 equal(r,"e06_"+k+"_fdma_sum",fd?+z[F]:"","E06");
 equal(r,"e07_"+k+"_reported_deaths",dst?+z[D]:"","E07");
 equal(r,"e07_"+k+"_strict_pre_case_report_change_flag",String(+(E&&strict)),"E07");
 }
}
return {pairs,stats,bad};}
console.log(JSON.stringify(check(readFileSync(process.argv[2],"utf8")),null,2));
