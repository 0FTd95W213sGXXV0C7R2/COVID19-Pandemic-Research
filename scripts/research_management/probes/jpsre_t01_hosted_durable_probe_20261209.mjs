import {createHash} from 'node:crypto';
import {statWorker} from '../lib/v20-stat-worker.mjs';
import {runPrivateStatSlice} from '../lib/v20-stat-private-slice.mjs';
import {configuredArchiveForOwnerScope} from '../lib/v20-archive-config.mjs';
import {githubJobAdapter} from '../lib/v20-github-job-adapter.mjs';

// Isolated test-only route protected by Vercel Authentication. Never promote this deployment.
const repository='0FTd95W213sGXXV0C7R2/japan-public-statistics-engine';
const owner=createHash('sha256').update('jpsre-preview-only-t01-cross-invocation-20261209-2115').digest('hex');
const input={statsDataId:'0003411563',limit:1,filters:{cdArea:'00000',cdCat01:'100',cdTime:'2024000000,2022000000',metaGetFlg:'N'}};
export default async function(req,res){
 res.setHeader('Cache-Control','no-store');
 if(req.method!=='GET'||process.env.VERCEL_ENV!=='preview')return res.status(404).end();
 const phase=new URL(req.url,'https://invalid.invalid').searchParams.get('probe')??'preflight';
 if(!['preflight','first','resume','readback'].includes(phase))return res.status(400).end();
 const e=process.env;
 const gates={previewBucket:e.JPSRE_V20_ARCHIVE_BUCKET==='jpsre-v20-archive',archiveEnabled:e.JPSRE_V20_ARCHIVE_ENABLED==='1',
   expectedJobRepository:e.JPSRE_JOB_REPOSITORY===repository,jobCredentialPresent:!!e.JPSRE_JOB_TOKEN,
   upstreamCredentialPresent:!!(e.ESTAT_APP_ID&&e.JPSRE_API_KEY)};
 if(!Object.values(gates).every(Boolean)||phase==='preflight')return res.status(200).json({phase,gates,ready:Object.values(gates).every(Boolean),externalCalls:false});
 try{
  const openOwnerArchive=o=>configuredArchiveForOwnerScope(o,e);
  const jobAdapter=githubJobAdapter({repository,token:e.JPSRE_JOB_TOKEN,statisticalStateOnly:true});
  const w=statWorker({jobAdapter,owner,ownerArchive:openOwnerArchive(owner)});
  // Deterministic scope; re-submission is idempotent. Preflight never enters this branch.
  const {jobId,state,status}=await w.submit(input);
  if(phase==='readback'){
   if(state!=='COMPLETE')return res.status(409).json({phase,state});
   const a=await w.readPage(jobId,{pageNumber:1}),b=await w.readPage(jobId,{pageNumber:2});
   const times=[...a.observations,...b.observations].map(x=>x['@time']).sort();
   return res.status(200).json({phase,state,count:times.length,exactScope:times.join(',')==='2022000000,2024000000',
     distinctPageHashes:a.apiResponseSha256!==b.apiResponseSha256,readback:true});
  }
  if((phase==='first'&&state!=='QUEUED')||
     (phase==='resume'&&!(state==='PAUSED'&&status?.nextPosition===2)))
      return res.status(409).json({phase,state,reason:'unexpected_probe_order'});
  const result=await runPrivateStatSlice({jobAdapter,openOwnerArchive,config:{environment:'preview',scheduleEnabled:'1',githubDispatchEnabled:'0',githubWorkerEnabled:'0'},
   loadApprovedAssignment:async()=>({kind:'jpsre-approved-stat-schedule-v1',owner,jobId,expiresAt:Date.now()+60000,minRevision:0,maxRevision:8}),
   makeWorker:opts=>statWorker({...opts,maxPages:1})});
  return res.status(200).json({phase,result});
 }catch(err){const reason=/^[A-Z_]{3,80}$/.test(err?.message??'')?err.message:'PROBE_FAILED';return res.status(503).json({phase,reason});}
}
