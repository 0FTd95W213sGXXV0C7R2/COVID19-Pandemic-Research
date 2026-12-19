// node replay.cjs <fixed-input.csv>
const fs=require("node:fs"),crypto=require("node:crypto");
const raw=fs.readFileSync(process.argv[2]);
if(crypto.createHash("sha1").update("blob "+raw.length+"\0").update(raw).digest("hex")!=="4f34a76126d33fa64cb9dce28f7b64b469dde5b1")throw Error("input blob");
const replay=(raw)=>{
const [head,...ls]=raw.trimEnd().split(/\r?\n/), ix=Object.fromEntries(head.split(",").map((k,i)=>[k,i]));
const r=ls.map(l=>l.split(",")), str=(x,k)=>x[ix[k]], num=(x,k)=>str(x,k)?.trim()?+str(x,k):NaN;
const keys=["emergency_days","priority_days"], mobility="residential_week_mean", prior="prior_1week_reports_per_100k", group=x=>str(x,"prefecture_code"), week=x=>str(x,"week_start");
const ok=r.filter(x=>keys.every(k=>Number.isFinite(num(x,k+"_lower"))&&str(x,k+"_lower")===str(x,k+"_upper"))&&[mobility,prior].every(k=>Number.isFinite(num(x,k))));
const base=ok.map(x=>[num(x,keys[0]+"_lower")/7,num(x,keys[1]+"_lower")/7,num(x,prior),num(x,mobility)]);
const ixweek=new Map(r.map(x=>[group(x)+week(x),x]));if(ixweek.size!==r.length)throw Error("key duplicate");
const lag=[];
for(let i=0;i<ok.length;i++){const x=ok[i], t=new Date(Date.parse(week(x))+604800000).toISOString().slice(0,10), v=ixweek.get(group(x)+t);if(!v)continue;
 const y=num(v,mobility);if(!Number.isFinite(y)||Math.abs(y-num(x,"next_1week_residential_week_mean"))>1e-9)throw Error("lag mismatch "+t);lag.push([base[i][0],base[i][1],y]);}
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0), mean=a=>a.reduce((s,b)=>s+b,0)/a.length;
const corr=(a,b)=>{const ma=mean(a),mb=mean(b),x=a.map(z=>z-ma),y=b.map(z=>z-mb);return dot(x,y)/Math.sqrt(dot(x,x)*dot(y,y))};
const groupings=(fn)=>{const m=new Map;ok.forEach((x,i)=>{const k=fn(x);if(!m.has(k))m.set(k,[]);m.get(k).push(i)});return [...m.values()]};
const gs=groupings(group), ws=groupings(week);
function matinv(M){const n=M.length,A=M.map((row,i)=>[...row,...Array.from({length:n},(_,j)=>+(i===j))]);for(let k=0;k<n;k++){let pivot=k;for(let i=k+1;i<n;i++)if(Math.abs(A[i][k])>Math.abs(A[pivot][k]))pivot=i;
 [A[k],A[pivot]]=[A[pivot],A[k]];const q=A[k][k];if(Math.abs(q)<1e-12)throw Error("singular");A[k]=A[k].map(v=>v/q);
 for(let i=0;i<n;i++)if(i!==k){const b=A[i][k];A[i]=A[i].map((v,j)=>v-b*A[k][j]);}}
 return A.map(v=>v.slice(n))}
function solve(A,y,k){const x=A[0].map((_,j)=>A.map(a=>a[j])), bread=matinv(x.map(a=>x.map(b=>dot(a,b)))), rhs=x.map(a=>dot(a,y)), beta=bread.map(a=>dot(a,rhs)), e=y.map((v,i)=>v-dot(A[i],beta));
 const scores=gs.map(g=>x.map((_,j)=>g.reduce((s,i)=>s+A[i][j]*e[i],0)));
 const adj=gs.length/(gs.length-1)*(y.length-1)/(y.length-k);
 return {beta,se:bread.map(row=>Math.sqrt(adj*scores.reduce((s,g)=>s+dot(row,g)**2,0)))}}
const z=base.map(v=>[...v]);let it=0;
for(;it<1000;it++){let delta=0;for(const sets of [gs,ws])for(const q of sets)for(let j=0;j<4;j++){const m=q.reduce((s,i)=>s+z[i][j],0)/q.length;delta=Math.max(delta,Math.abs(m));for(const i of q)z[i][j]-=m}if(delta<1e-11)break;}
if(it>=1000)throw Error("FE convergence");
return {n:r.length,n_valid:ok.length,regions:gs.length,weeks:ws.length,lag_n:lag.length,lag:[0,1].map(j=>corr(lag.map(x=>x[j]),lag.map(x=>x[2]))),M07:solve(base.map(x=>[1,x[0],x[1],x[2]/100]),base.map(x=>x[3]),4),M09:solve(z.map(x=>x.slice(0,3)),z.map(x=>x[3]),3+gs.length+ws.length-1),within_iterations:it+1};
};
const result=replay(raw.toString("utf8"));
const expected={"lag":[0.24565833530182854,0.17540789563736514],"M07":{"beta":[4.827194568043176,4.023098780087311,2.135834430092274,0.212725831990474],"se":[0.12954260122277875,0.5240134434977562,0.15169114069252576,0.00992726996283625]},"M09":{"beta":[1.9484492613875326,0.7262027940063298,0.0008679669620325796],"se":[0.16136463801942558,0.075047871618281,0.0002741145762035713]}};
const flat=o=>[...o.lag,...o.M07.beta,...o.M07.se,...o.M09.beta,...o.M09.se];
if(result.n_valid!==5773||result.lag_n!==5726||flat(result).some((v,i)=>!Number.isFinite(v)||Math.abs(v-flat(expected)[i])>1e-10))throw Error(JSON.stringify(result));
console.log(JSON.stringify(result,null,2));
