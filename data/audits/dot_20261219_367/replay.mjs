import {readFileSync} from "node:fs";
function verify(panel, source){
const parse=(s)=>s.trimEnd().split("\n").map(l=>l.match(/(?:^|,)(?:"(?:[^"]|"")*"|[^,]*)/g).map((z,i)=>{let x=i?z.slice(1):z;return x.startsWith('"')?x.slice(1,-1).replace(/""/g,'"'):x}));
const [ph,...pr]=parse(panel),[sh,...sr]=parse(source);
if(ph.length!==45||sh.length!==11)throw Error("header mismatch");
const k=x=>x[0]+"_"+x[1], g=new Map(), uniq=new Set(), pmap=new Map(pr.map(x=>[k(x),x]));
for(const s of sr){const key=k(s); if(!g.has(key))g.set(key,[]);g.get(key).push(s);}
const stats={panel_rows:pr.length,source_rows:sr.length,source_keys:g.size,matching_keys:0,preserved_links:0,source_link_tuple_changes:0,gap:0,equal:0,different:0,conflicts:[],flag_errors:[],different_weeks:{},duplicate_representations:sr.length-g.size,old_valid_counts:0,with_constructed_valid_counts:0,status:{},flags_replayed:0};
const sources=x=>x.slice(14,18).filter(z=>z!==""&&Number.isFinite(Number(z))&&+z>=0).map(Number);
for(const x of pr){const key=k(x),s=g.get(key),olds=sources(x);
if(uniq.has(key))throw Error("duplicate panel key");uniq.add(key);
stats.old_valid_counts+=!!olds.length;stats.with_constructed_valid_counts+=!!(olds.length||s);
if(!s){if(x.slice(28,35).some(Boolean))stats.conflicts.push([key,"orphan"]);continue;}
const vals=[...new Set(s.map(z=>z[4]))];
if(vals.length!==1||x[28]!==vals[0])stats.conflicts.push([key,"count",vals,x[28]]);
else stats.matching_keys++;
const dates=s.map(z=>z[5]), cols=s.map(z=>z[6]), urls=s.map(z=>z[7]), hashes=s.map(z=>z[8]);
const before=s.map(z=>[z[5],z[6],z[7],z[8]].join("|")).sort().join(";");
const after=x[29].split(";").map((z,i)=>[x[32].split(";")[i],z,x[30].split(";")[i],x[31].split(";")[i]].join("|")).sort().join(";");
if(before===after)stats.preserved_links+=s.length;
else {stats.source_link_tuple_changes++;stats.conflicts.push([key,"provenance",before,after]);}
const cls=!olds.length?"GAP_RECOVERED_CANDIDATE":olds.includes(+vals[0])?"AGREES_WITH_EXISTING_NUMERIC":"DIFF_EXISTING_MHLW_PCR_NOT_EQUIVALENT";
if(x[33]!==cls)stats.conflicts.push([key,"classification",cls,x[33]]);
if(cls.startsWith("GAP"))stats.gap++;
else if(cls.startsWith("AGREES"))stats.equal++;
else {stats.different++;stats.different_weeks[x[0]]=1+(stats.different_weeks[x[0]]||0);}
stats.status[x[34]]=1+(stats.status[x[34]]||0);
}
for(const x of pr)for(let i=0;i<3;i++){
const day=new Date(Date.parse(x[0]+"T00:00:00Z")+i*604800000).toISOString().slice(0,10);
const d=pmap.get(day+"_"+x[1]);
const ex=d?((sources(d).length||g.has(k(d)))?"1":"0"):"";
stats.flags_replayed++;
if(x[35+i]!==ex)stats.flag_errors.push([k(x),i,x[35+i],ex]);
}
return stats;
}
const [panel,source]=process.argv.slice(2);
console.log(JSON.stringify(verify(readFileSync(panel,"utf8"),readFileSync(source,"utf8")),null,2));
