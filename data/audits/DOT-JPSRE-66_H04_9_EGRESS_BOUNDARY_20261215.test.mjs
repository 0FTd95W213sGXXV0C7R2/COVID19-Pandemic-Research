import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {configuredArchiveForOwnerScope} from './v20-archive-config.mjs';
const env={VERCEL_ENV:'production',JPSRE_V20_ARCHIVE_ENABLED:'1',JPSRE_V20_ARCHIVE_ENDPOINT:'https://aaaaaaaaaaaaaaaaaaaa.supabase.co/storage/v1/s3',JPSRE_V20_ARCHIVE_BUCKET:'jpsre-v20-production-archive',JPSRE_V20_ARCHIVE_QUOTA_TOKEN:'sb_secret_fixture_only'};
const owner='a'.repeat(64),bytes=Buffer.from('synthetic byte fixture'),sha=createHash('sha256').update(bytes).digest('hex');
const cases=[
 ['RESERVED',200,null,true],
 ['MISSING',200,null,false],
 ['DENIED',200,'ARCHIVE_EGRESS_DENIED',false],
 ['INCONSISTENT',200,'ARCHIVE_EGRESS_INCONSISTENT',false],
 ['unknown',200,'ARCHIVE_EGRESS_UNAVAILABLE',false],
 ['unavailable',503,'ARCHIVE_EGRESS_UNAVAILABLE',false],
];
for(const [state,http,error,get] of cases) test(state,async()=>{
 const calls=[];
 const injectedFetch=async(url,options)=>{
  const path=new URL(url).pathname;calls.push(options?.method||'GET');
  if(path.includes('/rest/v1/rpc/'))return new Response(JSON.stringify(state),{status:http});
  assert.equal(options?.method||'GET','GET');
  return new Response(bytes,{headers:{'content-length':String(bytes.length)}});
 };
 const archive=configuredArchiveForOwnerScope(owner,env,injectedFetch);
 if(error)await assert.rejects(archive.read('original',sha),e=>e.message===error&&e.storageBoundary?.operation==='EGRESS_RESERVATION');
 else assert.deepEqual(await archive.read('original',sha),get?bytes:null);
 assert.deepEqual(calls,get?['POST','GET']:['POST']);
});
test('verified transfer rejects changed fixture bytes',async()=>{
 const archive=configuredArchiveForOwnerScope(owner,env,async(url)=>String(url).includes('/rpc/')?new Response('"RESERVED"'):new Response('different fixture'));
 await assert.rejects(archive.read('original',sha),{message:'ARCHIVE_INTEGRITY_FAILED'});
});
