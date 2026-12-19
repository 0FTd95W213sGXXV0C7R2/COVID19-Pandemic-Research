import {readFileSync} from 'node:fs';
function csv(s){let a=[],r=[],v="",q=false;for(let i=0;i<s.length;i++){let c=s[i];if(c==='"'){if(q&&s[i+1]==='"'){v+='"';i++}else q=!q}else if(!q&&c===','){r.push(v);v=""}else if(!q&&c==="\n"){r.push(v.replace(/\r$/,""));a.push(r);r=[];v=""}else v+=c}if(r.length||v)a.push([...r,v]);let h=a.shift();if(q||new Set(h).size!==h.length||a.some(r=>r.length!==h.length))throw Error("CSV layout");return a.map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]])))}
function check(raw,pop,pan){
const names="Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa".split(" ");
const iso=n=>new Date(n*86400000).toISOString().slice(0,10),day=s=>{let n=Date.parse(s+"T00:00:00Z")/86400000;if(iso(n)!==s)throw Error("date "+s);return n};
const integer=s=>{const x=s.trim();if(!/^\d+$/.test(x)||!Number.isSafeInteger(+x))throw Error("integer "+s);return +x};
const d=new Map,p=new Map,seen=new Set;
for(const r of csv(raw.replace(/^\uFEFF/,""))){let t=day(r.Date.split("/").map((x,i)=>i?x.padStart(2,"0"):x).join("-"));if(d.has(t))throw Error("daily duplicate");d.set(t,names.map(n=>integer(r[n])))}
for(const r of csv(pop)){let i=+r.region_code.slice(0,2)-1,k=i+":"+r.year,n=integer(r.population);if(i<0||i>46||!n||r.as_of!==r.year+"-10-01"||p.has(k))throw Error("population key");p.set(k,n)}
if(p.size!==141)throw Error("population coverage");
const start=day("2020-05-11"),end=day("2022-09-25"),notice=day("2021-09-13");
function vals(i,w){let n=p.get(i+":"+iso(w).slice(0,4)),z=0;if(!n)throw Error("missing denominator");for(let h=0;h<7;h++){if(!d.has(w+h))throw Error("missing published date");z+=d.get(w+h)[i]}return [n,z*100000/n]}
const cols=["population","weekly_positive_reports_per_100k","prior_1week_reports_per_100k","prior_4week_mean_reports_per_100k"],stats=Object.fromEntries(cols.map(k=>[k,{match:0,mismatch:0,blank:0,max:0}]));const mismatches=[],epochs={};let pre=0,post=0;
for(const r of csv(pan)){let w=day(r.week_start),i=Number(r.prefecture_code)-1,k=w+":"+i;if(!Number.isInteger(i)||i<0||i>46||w<start||w+6>end||(w-start)%7||seen.has(k))throw Error("panel key");seen.add(k);epochs[r.positive_reporting_epoch]=(epochs[r.positive_reporting_epoch]??0)+1;if(w<notice)pre++;else post++;
const ex=[...vals(i,w),w-7>=start?vals(i,w-7)[1]:null,w-28>=start?[7,14,21,28].reduce((a,h)=>a+vals(i,w-h)[1],0)/4:null];cols.forEach((f,j)=>{const a=r[f].trim(),v=a===""?null:Number(a),e=ex[j],o=stats[f];if(v===null&&e===null){o.blank++;return}if(v!==null&&e!==null&&Number.isFinite(v)&&Math.abs(v-e)<=(j===0?0:1e-6)){o.match++;o.max=Math.max(o.max,Math.abs(v-e));return}o.mismatch++;mismatches.push([r.prefecture_code,r.week_start,f,a,e])})}
if(seen.size!==5828)throw Error("panel coverage");return {N:seen.size,sourceDailyCoordinates:seen.size*7,epochs,pre,post,stats,mismatches};}

console.log(JSON.stringify(check(...process.argv.slice(2).map(p=>readFileSync(p,'utf8')))));
