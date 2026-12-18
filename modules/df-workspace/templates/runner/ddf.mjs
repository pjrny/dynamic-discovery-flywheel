import { readFileSync, readdirSync, lstatSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from './modules/df-session/canonical.mjs';
import * as fixed from './modules/df-variants/adapters/dfv1-fixed.mjs';
import * as adaptive from './modules/df-variants/adapters/fdf-adaptive.mjs';
import * as conditional from './modules/df-variants/adapters/paper-axiom-conditional.mjs';
import * as foundation from './modules/df-variants/adapters/family-foundation-backprop.mjs';
import * as canary from './modules/df-variants/adapters/v2-loo-eb-canary.mjs';
import { ADAPTER_API_VERSION } from './modules/df-variants/adapters/custom-plugin-loader.mjs';

const root = fileURLToPath(new URL('.',import.meta.url));
const digest = b => createHash('sha256').update(b).digest('hex');
function need(x){ if (!x) throw Error('workspace mismatch'); }
function bytes(key) {
  const p = join(root,key), info = lstatSync(p);
  need(info.isFile() && !info.isSymbolicLink() && info.nlink === 1 && info.size <= 2 ** 21);
  return readFileSync(p);
}
function lines(k){return bytes(k).toString('utf8').trimEnd().split('\n').map(parse);}
function verify(){
  const raw = bytes('WORKSPACE.json');
  const meta = parse(raw.toString('utf8').slice(0,-1));
  need(meta.schema==='df.workspace/1' && ['runner','builder'].includes(meta.role));
  const names = new Set([...Object.keys(meta.files),'WORKSPACE.json']);
  function visit(dir){
    for (const k of readdirSync(join(root,dir))) {
      const key=dir+k, info=lstatSync(join(root,key));
      need(!info.isSymbolicLink());
      if (info.isDirectory()) {
        need([...names].some(name=>name.startsWith(key+'/')));
        visit(key+'/');
      } else {
        need(names.delete(key));
        if(key!=='WORKSPACE.json')need(digest(bytes(key))===meta.files[key]);
      }
    }
  }
  visit('');
  need(names.size===0);
  const path='domain-packs/'+meta.pack+'/';
  const pool=lines(path+'pool.jsonl'), clusters=lines(path+'clusters.jsonl');
  const ids=new Set(pool.map(x=>x.id));
  need(pool.length===600 && ids.size===600 && ids.has('K3') && clusters.length===600);
  need(pool.every(x=>Object.keys(x).join() === 'id,name'));
  need(clusters.every(x=>Object.keys(x).join() === 'family,id' && ids.delete(x.id)));
  const policies = [fixed.variant,adaptive.variant,conditional.variant,foundation.variant,canary.variant];
  need(policies.every(x=>typeof x==='string') && new Set(policies).size===5);
  return {role:meta.role,digest:digest(raw),count:pool.length,policies,custom:ADAPTER_API_VERSION,
    jobs:0,scores:0,dispatch:false,admission:false};
}
try {
  need(process.argv.length===3 && process.argv[2]==='verify');
  console.log(JSON.stringify(verify()));
} catch {console.error('workspace held');process.exitCode=2;}
