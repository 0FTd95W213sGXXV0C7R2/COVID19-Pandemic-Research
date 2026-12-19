// node replay.cjs <fixed-input.csv>
const fs=require("node:fs");
const crypto=require("node:crypto");
const raw=fs.readFileSync(process.argv[2]);
const sha=crypto.createHash("sha1").update("blob "+raw.length+"\0").update(raw).digest("hex");
if(sha!=="4f34a76126d33fa64cb9dce28f7b64b469dde5b1")throw Error("unexpected input blob "+sha);
const replay=(raw)=>{
 const [h,...lines]=raw.trimEnd().split(/\r?\n/), k=h.split(",");
 const wanted=["emergency_days_lower","emergency_days_upper","priority_days_lower","priority_days_upper","residential_week_mean","prior_1week_reports_per_100k"];
 const i=wanted.map(x=>k.indexOf(x)), obs=[], failures={nonfinite_only:0,boundary_only:0,both:0};
 if(i.some(j=>j<0)||new Set(k).size!==k.length)throw Error("header");
 for(const line of lines){const c=line.split(",");if(c.length!==k.length)throw Error("columns");
  const s=i.map(j=>c[j]), n=s.map(v=>v.trim()===""?NaN:Number(v));const nv=n.every(Number.isFinite), b=s[0]===s[1]&&s[2]===s[3];
  if(nv&&b)obs.push([n[0]/7,n[2]/7,n[4],n[5]]);
  else failures[!nv&&!b?"both":nv?"boundary_only":"nonfinite_only"]++;
 }
 const m=x=>x.reduce((a,b)=>a+b,0)/x.length;
 const center=x=>{const a=m(x);return x.map(y=>y-a)};
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const corr=(u,v)=>{const a=center(u),b=center(v);return dot(a,b)/Math.sqrt(dot(a,a)*dot(b,b))};
 const ranks=x=>{const f=new Map, r=new Map;for(const y of x)f.set(y,(f.get(y)??0)+1);let n=0;for(const y of [...f.keys()].sort((a,b)=>a-b)){r.set(y,n+(f.get(y)+1)/2);n+=f.get(y)}return x.map(y=>r.get(y))};
 const [e,p,y,z]=[0,1,2,3].map(i=>obs.map(x=>x[i])),zc=center(z);
 const residual=x=>{const a=center(x),b=dot(a,zc)/dot(zc,zc);return a.map((u,i)=>u-b*zc[i])};
 const results=[e,p].map(x=>[corr(x,y),corr(ranks(x),ranks(y)),corr(residual(x),residual(y))]);
 return {population:lines.length,included:obs.length,failures,order:["Pearson","Spearman","partial correlation conditional on preceding week cases per 100k"],results};
};
const result=replay(raw.toString("utf8"));
const expected=[[.28122693139366156,.2734084426196113,.29877084082529665],[.19495259172663726,.2618200785909636,.18554712868596596]];
if(result.included!==5773||result.population!==5828||result.results.some((r,i)=>r.some((v,j)=>!Number.isFinite(v)||Math.abs(v-expected[i][j])>1e-10)))throw Error(JSON.stringify(result));
console.log(JSON.stringify(result,null,2));
