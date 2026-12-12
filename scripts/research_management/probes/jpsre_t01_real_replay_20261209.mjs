// Test-only: sequential separate processes, replay of previously saved e-Stat connector JSON.
import assert from 'node:assert/strict';
import {createHash,randomUUID} from 'node:crypto';
import fs from 'node:fs/promises';
import {dirname,resolve} from 'node:path';
import {statWorker} from './lib/v20-stat-worker.mjs';
import {runPrivateStatSlice} from './lib/v20-stat-private-slice.mjs';
import {ownerArchiveAdapter} from './lib/v20-owner-archive.mjs';
process.env.JPSRE_API_KEY='isolated-fixture-only';
const mode=process.argv[2], base=resolve('state-v2'), B='b'.repeat(64), A='a'.repeat(64);
const dig=b=>createHash('sha256').update(b).digest('hex');
const read=async p=>{try{return await fs.readFile(p)}catch(e){if(e.code!=='ENOENT')throw e;return null}};
const fn=(type,p)=>{if(!/^[a-z0-9/.]+$/.test(p)||p.includes('..')||p.startsWith('/'))throw Error('fixture path');return resolve(base,type,p)};
const job=(k)=>fn('job',k), blob=(k)=>fn('blob',k);
const readJob=async k=>{const b=await read(job(k));return b?JSON.parse(b):null};
const writeJob=async(k,value,expected,create=false)=>{
  const path=job(k);await fs.mkdir(dirname(path),{recursive:true});
  const data=JSON.stringify({version:randomUUID(),value});
  if(create){try{await fs.writeFile(path,data,{flag:'wx'});return true}catch(e){if(e.code==='EEXIST')return false;throw e}}
  if((await readJob(k))?.version!==expected)return false;
  const tmp=path+'.'+randomUUID();await fs.writeFile(tmp,data,{flag:'wx'});await fs.rename(tmp,path);return true;
};
const jobAdapter={read:readJob,create:(k,v)=>writeJob(k,v,null,true),compareAndSwap:(k,expected,v)=>writeJob(k,v,expected)};
const io={get:async k=>read(blob(k)),putIfAbsent:async(k,b)=>{const p=blob(k);await fs.mkdir(dirname(p),{recursive:true});try{await fs.writeFile(p,b,{flag:'wx'})}catch(e){if(e.code!=='EEXIST')throw e}}};
const openOwnerArchive=o=>ownerArchiveAdapter(io,o);
const starts=[1,115,229,343], input={statsDataId:'0004021109',limit:114,filters:{cdArea:'21000,22000',cdTime:'2017,2018,2019,2020',cdCat02:'001',metaGetFlg:'N'}};
const loadPage=async n=>JSON.parse(await fs.readFile('replay/page-'+String(n).padStart(6,'0')+'.json','utf8'));
const positions=[], fixtureFetch=async url=>{const pos=Number(url.searchParams.get('startPosition'));positions.push(pos);
 assert.ok(starts.includes(pos));for(const [k,v] of Object.entries(input.filters))assert.equal(url.searchParams.get(k),v);
 const s=await loadPage(pos);
 return new Response(JSON.stringify(s.data),{status:200});
};
const w=(o=A)=>statWorker({owner:o,ownerArchive:openOwnerArchive(o),jobAdapter,fixtureFetch});
if(mode==='first'||mode==='resume'){
 let id;
 if(mode==='first'){id=(await w().submit(input)).jobId;await fs.writeFile('state-v2/job-id',id,{flag:'wx'});}
 else id=await fs.readFile('state-v2/job-id','utf8');
 const result=await runPrivateStatSlice({config:{environment:'preview',scheduleEnabled:'1',githubDispatchEnabled:'0',githubWorkerEnabled:'0'},
 fixtureFetch,openOwnerArchive,jobAdapter,loadApprovedAssignment:async()=>({kind:'jpsre-approved-stat-schedule-v1',owner:A,jobId:id,expiresAt:Date.now()+60000,minRevision:0,maxRevision:16}),
 makeWorker:opts=>statWorker({...opts,maxPages:2})});
 if(mode==='first'){assert.equal(result.state,'PAUSED');assert.equal(result.verifiedRows,228);assert.equal(result.nextPosition,229);assert.deepEqual(positions,[1,115]);}
 else{assert.equal(result.state,'COMPLETE');assert.equal(result.verifiedRows,456);assert.deepEqual(positions,[229,343]);}
 console.log(JSON.stringify({mode,state:result.state,rows:result.verifiedRows,next:result.nextPosition,positions}));
}else if(mode==='audit'){
 const id=await fs.readFile('state-v2/job-id','utf8');const service=w();
 assert.equal(await w(B).get(id),null);let compared=0;
 const hashes=[];
 for(const [i,n] of starts.entries()){
  const conn=await loadPage(n), expect=conn.data.GET_STATS_DATA.STATISTICAL_DATA.DATA_INF.VALUE, obs=[];
  for(let offset=0;offset!==null;){const page=await service.readPage(id,{pageNumber:i+1,offset,limit:50});
   obs.push(...page.observations);offset=page.nextOffset;
   assert.equal(page.apiResponseSha256,dig(JSON.stringify(conn.data)));}
  assert.deepEqual(obs,expect);compared+=obs.length;
  hashes.push({position:n,connectorReportedOriginalSha256:conn.provenance.apiResponseSha256,replayedPayloadSha256:dig(JSON.stringify(conn.data))});
 }
 assert.equal(compared,456);assert.deepEqual(positions,[]);
 console.log(JSON.stringify({mode,compared,otherOwnerNotFound:true,positions,hashes,providerCalls:0,binaryOriginalIdentityClaimed:false}));
}else throw Error('Unknown test mode');
