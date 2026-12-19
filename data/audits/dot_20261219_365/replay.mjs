import {readFileSync} from "node:fs";
function verify(after,before) {
  function parse(s) {return s.trimEnd().split("\n").map(line=>{let m=line.match(/(?:^|,)(?:"(?:[^"]|"")*"|[^,]*)/g);if(m.join("")!==line)throw Error("invalid CSV");return m.map((x,i)=>{let z=i?x.slice(1):x;return z.startsWith('"')?z.slice(1,-1).replace(/""/g,'"'):z})})}
  const [header,...rows]=parse(after),[old,...prior]=parse(before);
  const require=(b,m)=>{if(!b)throw Error(m)};
  require(rows.length===5828&&prior.length===5828&&header.length===45&&old.length===38,"shape");
  require(header.slice(0,38).join()===old.join(),"old headers");
  const map=new Map(rows.map(x=>[x[0]+"_"+x[1],x]));
  require(map.size===5828,"unique");
  let changes=[0,0,0], nonblank=[0,0,0], matches=[0,0,0], failures=[], added=[];
  for(let i=0;i<rows.length;i++){
    let x=rows[i];
    require(x.length===45&&x.slice(0,38).every((v,k)=>v===prior[i][k]),"original columns "+i);
    require(x[19].startsWith("NOT_AUTHORIZED"),"permission");
    if(x[38]!=="")added.push([x[0],x[1],x[14],...x.slice(38,42)]);
    else require(x.slice(39,42).every(v=>v===""),"orphan provenance");
    for(let k=0;k<3;k++){
      let day=new Date(Date.parse(x[0]+"T00:00:00Z")+k*604800000).toISOString().slice(0,10);
      let dest=map.get(day+"_"+x[1]);
      let expected=dest?(dest[38]?"1":dest[35]):"";
      if(x[42+k]!==expected)failures.push([x[0],x[1],k,x[42+k],expected]); else matches[k]++;
      nonblank[k]+=x[42+k]!==""; changes[k]+=x[42+k]!==x[35+k];
    }
  }
  return {changes, nonblank,matches,failures,added, old_available:rows.filter(x=>x[35]==="1").length, available:rows.filter(x=>x[42]==="1").length, missing:rows.filter(x=>x[42]==="0").reduce((a,x)=>(a[x[0]]=(a[x[0]]||0)+1,a),{})};
}
console.log(JSON.stringify(verify(readFileSync(process.argv[2],"utf8"),readFileSync(process.argv[3],"utf8")),null,2));
