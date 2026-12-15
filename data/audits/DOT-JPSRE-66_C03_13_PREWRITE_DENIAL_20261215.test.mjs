import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {officialAcquisitionRecovery} from './lib/v20-acquisition-recovery.mjs';
const sha=b=>createHash('sha256').update(b).digest('hex');
const raw=Buffer.from('synthetic-only fixture');
const provenance={originalFileSha256:sha(raw),bytes:raw.length,sourceURL:'https://www.mhlw.go.jp/synthetic-fixture.pdf',statusCode:200};
function fixture(mode){
 const ledger=new Map(),box=new Map(),writes=[];
 const adapter={async read(k){return structuredClone(ledger.get(k)??null)}, async create(k,value){if(ledger.has(k))return false; ledger.set(k,{value,version:1});return true},async compareAndSwap(k,v,value){if(ledger.get(k)?.version!==v)return false;ledger.set(k,{value,version:v+1});return true}};
 const deny=(after=false)=>Object.assign(Error('ARCHIVE_EGRESS_DENIED'),{storageBoundary:{operation:'EGRESS_RESERVATION',httpStatus:200,state:'DENIED'},...(after?{archiveWriteAcknowledged:true}:{})});
 const archive={async read(k,d){if(mode==='preflight'&&k==='original')throw deny();return box.get(k+':'+d)??null},async put(k,d,b){writes.push(k);box.set(k+':'+d,Buffer.from(b));if(mode==='after-put'&&k==='original')throw deny(true);return {sha256:d,bytes:b.length}}};
 return {service:officialAcquisitionRecovery(adapter,archive),writes,clear(){mode='normal'}};
}
function check(err,op,ack){
 assert.equal(err.message,'ARCHIVE_EGRESS_DENIED');
 const d=err.officialDiagnostic;assert.equal(d.failedStage,'ORIGINAL_STORAGE');assert.equal(d.lastSuccessfulStage,'RECOVERY_PREPARED');assert.equal(d.originalSaved,null);
 assert.equal(d.storageBoundary.operation,op);assert.equal(d.storageBoundary.writeAcknowledged,ack);assert.equal(d.storageBoundary.currentOriginalReadbackVerified,false);assert.equal(d.storageBoundary.reservation.state,'DENIED');return d.recoveryId;
}
test('pre-write egress refusal survives repair; no original writes',async()=>{
 const f=fixture('preflight');let id;await assert.rejects(f.service.persist(raw,provenance),err=>{id=check(err,'READ_ORIGINAL',false);return true});
 await assert.rejects(f.service.repair(id),err=>{assert.equal(check(err,'READ_ORIGINAL',false),id);assert.equal(err.officialDiagnostic.networkAttempted,false);return true});assert.deepEqual(f.writes,[]);
});
test('clearing denial cannot restore bytes never written',async()=>{
 const f=fixture('preflight');let id;await assert.rejects(f.service.persist(raw,provenance),err=>{id=check(err,'READ_ORIGINAL',false);return true});
 f.clear();await assert.rejects(f.service.repair(id),err=>{assert.equal(err.message,'ORIGINAL_MISSING');assert.equal(err.officialDiagnostic.originalSaved,null);return true});assert.deepEqual(f.writes,[]);
});
test('post-write refusal differs; durable fixture can finish without second original write',async()=>{
 const f=fixture('after-put');let id;await assert.rejects(f.service.persist(raw,provenance),err=>{id=check(err,'READBACK_ORIGINAL',true);return true});assert.deepEqual(f.writes,['original']);
 f.clear();const r=await f.service.repair(id);assert.equal(r.originalSaved,true);assert.equal(r.durableReadbackVerified,true);assert.equal(r.qualityState,'HOLD'); assert.deepEqual(f.writes,['original','provenance']);
});
