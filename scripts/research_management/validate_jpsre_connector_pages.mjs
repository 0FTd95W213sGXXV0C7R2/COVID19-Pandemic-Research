#!/usr/bin/env node
// Validate authenticated JPSRE v20 connector responses. Does not use GitHub Actions.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
const fail = msg => { throw new Error(msg); };
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const eq = (a,b) => String(a) === String(b);
const integer = x => Number.isSafeInteger(x) && x > 0;
const count = x => typeof x === 'number' || (typeof x === 'string' && /^\d+$/.test(x)) ? Number(x) : NaN;
const plain = x => x && typeof x === 'object' && !Array.isArray(x);
const fields = n => Object.keys(n).sort().map(k => [k,n[k]]);
const dimensions = /^(cdArea|cdTime|cdTab|cdCat(?:0[1-9]|1[0-5]))$/;
export function validate(plan, pages) {
  const {statsDataId, fixed = {}, exactCoordinates = null} = plan;
  if (!/^\d+$/.test(statsDataId) || !plain(fixed) ||
      Object.entries(fixed).some(([k,v])=>!dimensions.test(k)||typeof v!=='string'||!/^[0-9]+(,[0-9]+)*$/.test(v))) fail('Unsupported scope');
  const coord = row => fields(Object.fromEntries(Object.entries(row).filter(([k]) => /^@(area|time|tab|cat\d{2})$/.test(k))));
  const filterAttr = k => '@'+k.slice(2).toLowerCase();
  const required = exactCoordinates===null ? null : new Set(exactCoordinates.map(row=>JSON.stringify(coord(row))));
  if (required && (!required.size || required.size!==exactCoordinates.length || required.has('[]'))) fail('Invalid expected coordinates');
  const seen = new Set();
  let next=1, total=null, firstTableVersion=null;
  const saved=[];
  for (const bytes of pages) {
    if (next===null) fail('Unexpected page after end');
    const obj=JSON.parse(bytes), p=obj.provenance, resp=obj.data?.GET_STATS_DATA, d=resp?.STATISTICAL_DATA, info=d?.RESULT_INF, params=p?.parameters;
    if (p?.source!=='e-Stat'||p.operation!=='getStatsData'||!eq(p.upstreamStatus,0)||!eq(resp?.RESULT?.STATUS,0)||
        !eq(params?.statsDataId,statsDataId)||!eq(resp?.PARAMETER?.STATS_DATA_ID,statsDataId)||
        !eq(d?.TABLE_INF?.['@id'],statsDataId)||!eq(params?.startPosition,next)||
        !eq(resp?.PARAMETER?.START_POSITION,next)||
        !/^[a-f0-9]{64}$/.test(p?.apiResponseSha256||'') || !p.retrievedAtJST?.endsWith('+09:00') ||
        Object.keys(params).some(k => !['statsDataId','startPosition','limit','metaGetFlg'].includes(k) && !Object.hasOwn(fixed,k)) ||
        Object.entries(fixed).some(([k,v]) => !eq(params?.[k],v))) fail('Source, request or table identity mismatch');
    const tableVersion=JSON.stringify(fields(d.TABLE_INF));
    if (firstTableVersion===null) firstTableVersion=tableVersion;
    if (firstTableVersion!==tableVersion) fail('Table metadata changed between pages');
    const from=count(info?.FROM_NUMBER), to=count(info?.TO_NUMBER), t=count(info?.TOTAL_NUMBER);
    if(!integer(t)||!integer(from)||!integer(to)||from!==next||to<from||to>t||
       (total!==null && t!==total)||['TOTAL_NUMBER','FROM_NUMBER','TO_NUMBER','NEXT_KEY'].some(k=>!eq(info?.[k],p.pagination?.[k])))
       fail('Invalid or discontinuous page ranges');
    total=t;
    const arr=d.DATA_INF?.VALUE, rows=Array.isArray(arr)?arr:plain(arr)?[arr]:[];
    if (rows.length!==to-from+1) fail('Page row count mismatch');
    for(const row of rows) {
      if(!plain(row) || Object.entries(fixed).some(([k,v])=>!v.split(',').includes(String(row[filterAttr(k)])))) fail('Unexpected scope');
      const axes=coord(row), key=JSON.stringify(axes);
      if(!axes.length||seen.has(key)||(required&&!required.has(key))) fail('Missing, duplicate or unexpected coordinate');
      seen.add(key);
    }
    if (to===total) {
      if (info.NEXT_KEY!==undefined&&info.NEXT_KEY!==null&&String(info.NEXT_KEY)!=='') fail('Unexpected continuation on terminal page');
      next=null;
    } else {
      next=count(info.NEXT_KEY);
      if (next!==to+1) fail('Non-contiguous continuation');
    }
    saved.push({from,to,responseSha256:digest(bytes),upstreamSha256:p.apiResponseSha256,retrievedAtJST:p.retrievedAtJST});
  }
  if (next===null && (seen.size!==total || (required && seen.size!==required.size))) fail('Incomplete coordinates');
  return {schema:'dot-jpsre-paged-connector-v1',state:next===null?'COMPLETE':'RESUME',statsDataId,verifiedRows:seen.size,total,nextPosition:next,strictCoordinateScope:!!required,pages:saved,originalBytesArchived:false,automaticProductionWorker:false};
}
if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const [plan,...paths]=process.argv.slice(2);
  console.log(JSON.stringify(validate(JSON.parse(readFileSync(plan,'utf8')),paths.map(p=>readFileSync(p))),null,2));
}
