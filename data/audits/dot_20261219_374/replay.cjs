// node replay.cjs original_osaka.csv original_national.csv candidate_national.csv april.csv june.csv
const fs=require("node:fs");
const audit=(texts)=>{
const parse=t=>{const [h,...ls]=t.trimEnd().split(/\r?\n/);const cells=l=>l.startsWith('"')?l.slice(1,-1).split('","'):l.split(",");const keys=cells(h);return ls.map(l=>{const x=cells(l);if(x.length!==keys.length)throw Error("columns");return Object.fromEntries(keys.map((k,i)=>[k,x[i]]))})};
const [oldOs,oldNat,nat,april,june]=texts.map(parse);const vm={unvaccinated:"unvaccinated",second_dose_not_third:"dose2_excluding_dose3",third_dose:"dose3",vaccination_history_unknown:"unknown"}, om={three_doses:"dose3",vaccinated_one_or_two_doses:"vaccinated_at_most2",unvaccinated_or_history_unknown:"unvaccinated_or_unknown"}, am={preschool:"preschool",school_age:"schoolchild",teens:"10s",twenties_thirties:"20-39",forties_fifties:"40-59",sixty_plus:"60+",age_under_investigation:"under_investigation",ALL_AGES_TOTAL:"all"};
const errors=[], out=[], covers=new Set;const equal=(label,a,b)=>{if(a!==b)errors.push({label,a,b})};
for(const x of nat){
 const k=[x.age_group,x.vaccination_history_report_category].join("|");if(covers.has(k))errors.push(k);covers.add(k);
 const ys=oldNat.filter(y=>y.period_start===x.week_start&&y.period_end===x.week_end&&y.age===x.age_group&&y.status===vm[x.vaccination_history_report_category]);if(ys.length!==1){errors.push(k);continue}
 const [y]=ys;for(const [a,b] of [["weekly_new_positive_reports","cases"],["category_population_denominator","population_end"],["published_per_100k","published_rate_per_100k"]])equal(k+":"+a,x[a],y[b]);
 equal(k+":url",x.source_pdf_url+"#page="+x.source_pdf_page_1indexed,y.source_url);equal(k+":denomdate",x.denominator_reference_date,x.week_end);equal(k+":permission",x.analysis_permission,"NOT_AUTHORIZED");
 if(x.category_population_denominator){const calc=+x.weekly_new_positive_reports*100000/+x.category_population_denominator;equal(k+":rate",calc.toFixed(1),x.published_per_100k);equal(k+":stored_recalc",calc.toFixed(8),x.recomputed_per_100k)}else equal(k+":no derived rate",x.recomputed_per_100k,"");
}
out.push({candidate:"national",rows:nat.length,derived_rates:nat.filter(x=>x.category_population_denominator).length});
for(const rows of [april,june]){
 const month=rows[0].positive_diagnosis_start.slice(0,7);let overlaps=0,zeros=0,sums={};
 for(const x of rows){
  const k=[month,x.age_group,x.vaccination_history_category].join("|");if(covers.has(k))errors.push(k);covers.add(k);
  const ys=oldOs.filter(y=>y.start_date===x.positive_diagnosis_start&&y.end_date===x.positive_diagnosis_end&&y.age_group===am[x.age_group]&&y.vaccination_status===om[x.vaccination_history_category]);if(ys.length!==1){errors.push(k);continue}
  const [y]=ys;for(const [a,b] of [["positive_count","cases"],["severe_count","severe"],["death_count","deaths"],["age_group_case_total","all_age_group_cases"],["severe_death_ascertained_through","outcome_as_of"]])equal(k+":"+a,x[a],y[b]);
  equal(k+":vax freeze",x.vaccination_history_ascertained_on,x.positive_diagnosis_end);equal(k+":permission",x.analysis_permission,"NOT_AUTHORIZED");
  const total=x.age_group==="ALL_AGES_TOTAL", pos=+x.positive_count; zeros+=!pos;
  equal(k+":level",x.row_type,total?"PUBLISHED_TOTAL_NOT_INDEPENDENT_OBSERVATION":"AGE_CELL");
  equal(k+":overlap",x.severe_death_known_overlap_count,total&&month==="2022-04"&&x.vaccination_history_category==="three_doses"?"2":"");
  overlaps+=x.severe_death_known_overlap_count!=="";
  for(const [f,n,d] of [["age_vax_status_case_share_pct_calculated",pos,+x.age_group_case_total],["severe_pct_of_vax_group_positives_calculated",+x.severe_count,pos],["death_pct_of_vax_group_positives_calculated",+x.death_count,pos]])equal(k+":"+f,x[f],d?(n*100/d).toFixed(6):"");
  if(total)sums[x.vaccination_history_category]=[x.positive_count,x.severe_count,x.death_count];
 }
 out.push({candidate:month,rows:rows.length,age_cells:rows.filter(x=>x.row_type==="AGE_CELL").length,overlaps,zero_positive_rows:zeros,totals:sums});
}
return {out,errors};
};
console.log(JSON.stringify(audit(process.argv.slice(2).map(p=>fs.readFileSync(p,"utf8"))),null,2));
