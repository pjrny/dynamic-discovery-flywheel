import { createHash } from 'node:crypto';
import { readFileSync, realpathSync, lstatSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { canonical, sha as pin } from '../../df-session/canonical.mjs';

export const sha = bytes => createHash('sha256').update(bytes).digest('hex');
export const need = value => { if (!value) throw Error('workspace held'); };
export const line = item => canonical(item)+'\n';
const indexHash='eb1e1a47b07199fbc47802290b0529456cac85183d536546fed8ffb923754090';
const sourceHash='45d60a02fc5bf34a5d1c734d9cde9882bf6ad14ff150f49268f75bb3ed6544e9';
const max=2**21;
const moduleRoot='modules/df-workspace/';
export const domain='math-open-fw-2026-12-09-r2';
const prefix='domain-packs/'+domain+'/';

export function directory(path) {
  const full=resolve(path);
  for(let p=full;;p=dirname(p)){
    const st=lstatSync(p);
    need(st.isDirectory()&&!st.isSymbolicLink());
    if(p===dirname(p)) break;
  }
  const actual=realpathSync.native(full);
  need(actual===full || (process.platform==='win32' && actual.toLowerCase()===full.toLowerCase()));
  return full;
}
export function checked(path,hash,allowCRLF=false) {
  directory(dirname(path));
  const st=lstatSync(path);
  need(st.isFile() && !st.isSymbolicLink() && st.nlink===1 && st.size<=max);
  const raw=readFileSync(path);
  need(raw.length===st.size);
  if (sha(raw)===hash) return raw;
  need(allowCRLF);
  const lf=Buffer.from(raw.toString('utf8').replaceAll('\r\n','\n'));
  need(sha(lf)===hash);
  return lf;
}
export function references(root) {
  const load=(name,digest)=>JSON.parse(checked(resolve(root,moduleRoot+'registry/'+name+'.json'),digest,true));
  const index=load('native-index',indexHash);
  const sources=load('projection',sourceHash);
  const entries=Object.entries(index.files);
  const denied=entries.filter(([,v])=>v.bucket.startsWith('deny-'));
  need(index.schema==='df.partition/1' && entries.length===307 && denied.length===211);
  need(sources.schema==='df.workspace-sources/1');
  return {index,sources,denied};
}

function synthetic() {
  const seq=(lo,hi,order,width,next,hits)=>({lo,hi,seq:order,width,next,hits,
    health:{controls:true,timeout:false,elapsedMs:'5'}});
  const run={id:pin('generated case'),lo:1,hi:44,digest:pin([11,33])};
  const policy=(width,next)=>[{...run,segments:[seq(1,32,0,32,width,[11]),seq(33,44,1,width,next,[33])]}];
  const packet={fixed:policy(32,32),adaptive:policy(64,128)};
  return line({evidence:'simulated',admission:false,packet,anchor:pin(packet)});
}

export function projection(root,role) {
  need(['runner','builder'].includes(role));
  const {index,sources,denied}=references(root);
  const restricted=new Set(denied.map(([k])=>k));
  // Empty .gitkeep templates share the digest of an empty result. Check paths
  // for all files and contents for all nonempty files.
  const blockedBytes=new Set(denied.filter(([,v])=>v.size).map(([,v])=>v.sha256));
  const payload=new Map();
  function put(k,b) {
    need(!payload.has(k) && !restricted.has(k) && !blockedBytes.has(sha(b)));
    need(/^[a-zA-Z0-9_./-]+$/.test(k) && !k.startsWith('/') && !k.includes('..'));
    payload.set(k,Buffer.from(b));
  }
  const roster={};
  const approved={...sources.runner,...(role==='builder'?sources.builder:{})};
  for(const [k,h] of Object.entries(approved)){
    need(!restricted.has(k));
    const original=index.files[k];
    if(original)need(h===original.sha256);
    const b=checked(resolve(root,k),h,true);
    if(k.startsWith('pool/')||k.startsWith('state/')){
      roster[k]=b.toString('utf8').trimEnd().split('\n').map(s=>JSON.parse(s));
    } else if(k==='modules/df-core/core.mjs'){
      // Keep only the independently pinned validation helpers. The native
      // coordinator's original() loads prior outcomes and must stay outside.
      const source=b.toString('utf8');
      const start=source.indexOf('export function requireThat');
      const end=source.indexOf('// Cross-runtime subset.');
      need(start>0 && end>start);
      put(k,"import {createHash} from 'node:crypto'\n"+source.slice(start,end));
    } else if(k.startsWith(moduleRoot+'templates/')){
      put(k.split('/').slice(4).join('/'),b);
    } else put(k,b);
  }
  const pool=roster['pool/pool.jsonl'].map(({id,name})=>({id,name}));
  const ids=new Set(pool.map(x=>x.id));
  const families=roster['state/completeness-tags.jsonl'].map(({family,tag_rule})=>({family,tag_rule}));
  const types=new Set(families.map(x=>x.family));
  const clusters=roster['pool/clusters.jsonl'].map(({id,family})=>({id,family}));
  need(pool.length===600 && ids.size===600 && ids.has('K3') && families.length===12 && types.size===12);
  need(clusters.length===600 && clusters.every(x=>types.has(x.family)&&ids.delete(x.id)));
  put(prefix+'pool.jsonl',pool.map(line).join(''));
  put(prefix+'clusters.jsonl',clusters.map(line).join(''));
  put('state/completeness-tags.jsonl',families.map(line).join(''));
  put('registry/families.json',line({schema:'df.families/1',families:[...types].sort(),historicalInference:false}));
  put(prefix+'pack.json',line({schema:'df.runner-roster/1',original:index.original,
    roster:'titles-only',count:600,mandatory_holds:['K3'],dispatch:false,admission:false,
    pool:sha(payload.get(prefix+'pool.jsonl')),clusters:sha(payload.get(prefix+'clusters.jsonl'))}));
  for (const [k,v] of Object.entries(index.files)) if(v.bucket==='skeleton') put(k,'');
  for (const area of ['results','exchange','state/receipts']) put(area+'/.gitkeep','');
  if(role==='builder')put('benchmarks/simulated/replay.json',synthetic());
  const files=Object.fromEntries([...payload].map(([k,v])=>[k,sha(v)]));
  put('WORKSPACE.json',line({schema:'df.workspace/1',role,pack:domain,original:index.original,files,
    restricted:restricted.size,includedRestricted:0,dispatch:false,admission:false}));
  return payload;
}
