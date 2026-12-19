import {readFileSync} from "node:fs";
const bands=[["2020-04-07","2020-05-25","E"],["2021-01-08","2021-03-21","E"],["2021-04-05","2021-09-30","P"],["2022-01-09","2022-03-21","P"]];
function check(s){
 const w=new Map(),key=new Set();
 for(const l of s.trimEnd().split("\n").slice(1)){
  const [week,area,den,e0,e1,p0,p1]=l.split(",",8);
  if(!/^(0[1-9]|[1-3][0-9]|4[0-7])$/.test(area)||key.has(week+area)||![e0,e1,p0,p1].every(x=>/^[0-7]$/.test(x)))throw Error("row key or input fields");
  key.add(week+area);
  const a=w.get(week)??[];a.push({area,flags:[e0,e1,p0,p1].map(Number)});w.set(week,a);
 }
 if(w.size!==124||key.size!==5828)throw Error("coverage");
 const add=(s,n)=>new Date(Date.parse(s+"T00:00:00Z")+n*86400000).toISOString().slice(0,10);
 const zero=[],bad=[];let barred=0,mixed=0,n=0;
 for(const [week,rs] of [...w].sort(([a],[b])=>a.localeCompare(b))){
  if(rs.length!==47||week!==add("2020-05-11",7*n++))throw Error("week grid");
  const end=add(week,6),overlap=bands.some(([a,b])=>week<=b&&end>=a);
  const any=rs.some(r=>r.flags[1]||r.flags[3]);
  if(overlap){mixed++;if(!any)bad.push([week,"official domestic band intersects but panel all zero"]);continue;}
  zero.push(week);for(const r of rs){barred++;if(r.flags.some(Boolean))bad.push([week,r.area,r.flags]);}
 }
 return {weeks:zero.length,prefecture_weeks:barred,cells:barred*4,excluded_nonzero_band_weeks:mixed,mismatch:bad.length,examples:bad.slice(0,15),zero};
}

console.log(JSON.stringify(check(readFileSync(process.argv[2],"utf8")),null,2));
