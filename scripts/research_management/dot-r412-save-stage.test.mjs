import test from 'node:test';
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const root=process.env.JPSRE_RELEASE_DIR;
if(!root) throw Error('Set JPSRE_RELEASE_DIR to the extracted, SHA-verified production archive');
const load=name=>import(pathToFileURL(resolve(root,'lib',name)));
const { statWorker }=await load('v20-stat-worker.mjs');
const { ownerArchiveAdapter }=await load('v20-owner-archive.mjs');
const { archiveObjectStore }=await load('v20-archive-object-store.mjs');
const table='0003412077', total=14976, failing=11001, limit=1000;
const cases=[
 ['baseline',null], ['write-denied','save_failed'], ['write-timeout','save_failed'],
 ['first-read-denied','save_failed'], ['second-read-corrupt','save_failed'],
 ['checkpoint-conflict','checkpoint_failed']
];
for(const [fault,reason] of cases) test(fault,async t=>{
 const prior=process.env.JPSRE_API_KEY;
 process.env.JPSRE_API_KEY='synthetic-only';
 t.after(()=>{if(prior===undefined) delete process.env.JPSRE_API_KEY; else process.env.JPSRE_API_KEY=prior;});
 let version=0, position=0, upcoming=null, active=!!reason, reads=0;
 const jobs=new Map(), blobs=new Map(), requests=[];
 const save=(p,v)=>{jobs.set(p,{version:String(++version),value:structuredClone(v)});return true;};
 const jobAdapter={
  read:async p=>structuredClone(jobs.get(p)??null),
  create:async(p,v)=>!jobs.has(p)&&save(p,v),
  compareAndSwap:async(p,v,x)=>!(active&&position===failing&&fault==='checkpoint-conflict'&&x.kind==='estat-checkpoint-v1')&&jobs.get(p)?.version===v&&save(p,x)
 };
 const transport={
  put:async(p,b)=>{
   if(position===failing){upcoming=p;reads=0;}
   if(active&&position===failing&&fault==='write-denied') throw Error('ARCHIVE_QUOTA_DENIED');
   if(active&&position===failing&&fault==='write-timeout') throw new DOMException('synthetic timeout','TimeoutError');
   if(blobs.has(p)) return {status:412};
   blobs.set(p,Buffer.from(b));return {status:201};
  },
  get:async p=>{
   const bytes=blobs.get(p); if(!bytes) return {status:404};
   if(active&&p===upcoming){
    reads++;
    if(fault==='first-read-denied'&&reads===1) throw Error('ARCHIVE_EGRESS_DENIED');
    if(fault==='second-read-corrupt'&&reads===2) return new Response(Buffer.from('corrupted'),{status:200});
   }
   return new Response(bytes,{status:200});
  }
 };
 const fixtureFetch=async url=>{
  position=+(url.searchParams.get('startPosition')??'1');requests.push(position);
  const end=Math.min(total,position+limit-1);
  const values=Array.from({length:end-position+1},(_,i)=>({'@time':String(position+i),'@cat01':'001','@area':'00000','@unit':'人','@annotation':'a'.repeat(25),$:'1'}));
  return new Response(JSON.stringify({GET_STATS_DATA:{RESULT:{STATUS:0},STATISTICAL_DATA:{TABLE_INF:{'@id':table},RESULT_INF:{TOTAL_NUMBER:total,FROM_NUMBER:position,TO_NUMBER:end,...(end<total&&{NEXT_KEY:end+1})},DATA_INF:{VALUE:values}}}}));
 };
 const worker=()=>statWorker({jobAdapter,owner:'a'.repeat(64),ownerArchive:ownerArchiveAdapter(archiveObjectStore(transport),'a'.repeat(64)),fixtureFetch,clock:()=>1000,leaseMs:60000,sliceMs:45000,maxPages:20});
 const first=worker();const {jobId}=await first.submit({statsDataId:table,limit});
 let j=await first.run(jobId);
 if(reason){
  assert.equal(j.state,'PAUSED');assert.equal(j.status.reason,reason);
  assert.equal(j.status.verifiedRows,11000);assert.equal(j.status.nextPosition,failing);assert.equal(j.status.verifiedPages,11);
  assert.equal(requests.at(-1),failing);
  await assert.rejects(first.readPage(jobId,{pageNumber:11,limit:1}),/STAT_ARCHIVE_NOT_VERIFIED/);
  active=false;
  j=await worker().run(jobId);
  assert.equal(requests.filter(x=>x===failing).length,2);
 }
 assert.equal(j.state,'COMPLETE');assert.equal(j.status.verifiedRows,total);assert.equal(j.status.verifiedPages,15);
 assert.equal(new Set(requests).size,15);assert.equal(requests.length,reason?16:15);
 const count=requests.length;
 assert.equal((await worker().readPage(jobId,{pageNumber:15,offset:975,limit:1})).fromPosition,total);
 assert.equal(requests.length,count);
 assert.equal(blobs.size,15);
});
