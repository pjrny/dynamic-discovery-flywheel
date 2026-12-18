import test from 'node:test';
import assert from 'node:assert/strict';
import { lstatSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync, mkdirSync, linkSync, symlinkSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { domain, projection, references, sha } from '../engine/partition.mjs';
import { project } from '../scripts/project-workspace.mjs';

const base = fileURLToPath(new URL('../../../',import.meta.url));
const {index,denied}=references(base);
function temp(t){
  const parent=mkdtempSync(join(tmpdir(),'df-workspace-'));
  t.after(()=>rmSync(parent,{recursive:true,force:true}));
  return join(parent,'new');
}
function run(exe,args,cwd){
  const cp=spawnSync(exe,args,{cwd,encoding:'utf8',timeout:25000,windowsHide:true});
  assert.equal(cp.status,0,cp.stderr);
  return JSON.parse(cp.stdout);
}
test('complete original inventory and all restricted names including empty results',()=>{
  const counts={};
  for(const item of Object.values(index.files))counts[item.bucket]=(counts[item.bucket]||0)+1;
  assert.deepEqual(counts,{core:5,skeleton:5,docs:22,descriptors:45,defaults:1,pool:18,
    'deny-outputs':176,'deny-code':9,'deny-quick':26});
  assert.equal(denied.filter(([,x])=>!x.size).length,5);
  for(const role of ['runner','builder']){
    const map=projection(base,role);
    const digests=new Set([...map.values()].map(sha));
    for(const [key,x] of denied){
      assert.ok(!map.has(key));
      assert.ok(!x.size || !digests.has(x.sha256));
    }
    for(const name of map.keys())
      assert.doesNotMatch(name,/(?:^|\/)(?:\.git|\.local|\.quarantine|vault|events\.sqlite|reports|secrets|results\.jsonl|native-index\.json)(?:\/|$)/);
  }
});
test('all titles and family assignments survive, annotations and individual tags do not',()=>{
  const map=projection(base,'runner');
  const rows=x=>x.toString('utf8').trimEnd().split('\n').map(l=>JSON.parse(l));
  const prefix='domain-packs/'+domain+'/';
  const pool=rows(map.get(prefix+'pool.jsonl'));
  const clusters=rows(map.get(prefix+'clusters.jsonl'));
  const defaults=rows(map.get('state/completeness-tags.jsonl'));
  assert.deepEqual(pool,rows(readFileSync(join(base,'pool/pool.jsonl'))).map(({id,name})=>({id,name})));
  assert.deepEqual(clusters,rows(readFileSync(join(base,'pool/clusters.jsonl'))).map(({id,family})=>({id,family})));
  assert.equal(pool.length,600);
  assert.equal(defaults.length,12);
  for(const x of defaults)assert.deepEqual(Object.keys(x),['family','tag_rule']);
  assert.equal(map.has('pool/results.jsonl'),false);
});
test('builder includes the runner files unchanged and badges the generated control',()=>{
  const runner=projection(base,'runner'),builder=projection(base,'builder');
  for(const [k,v] of runner){
    if(k!=='WORKSPACE.json') assert.deepEqual(builder.get(k),v);
    assert.doesNotMatch(k,/test-|builder-docs|research\/|simulated/);
  }
  const fixture=JSON.parse(builder.get('benchmarks/simulated/replay.json'));
  assert.equal(fixture.evidence,'simulated');
  assert.equal(fixture.admission,false);
});
for(const role of ['runner','builder']){
  test(role+' verifies from the separate output using both runtimes',t=>{
    const folder=temp(t);
    const a=project(role,folder);
    const b=project(role,folder,true);
    assert.deepEqual(a,b);
    const py=process.env.DDF_PYTHON || (process.platform==='win32'?'python':'python3');
    const node=run(process.execPath,['ddf.mjs','verify'],folder);
    const alt=run(py,['-I','-B','-S','harness/check.py'],folder);
    assert.equal(alt.digest,a.sha256);
    assert.equal(node.digest,a.sha256);
    assert.equal(node.count,alt.count);
    assert.equal(node.policies.length,5);
    assert.equal(node.jobs,0);
    assert.equal(node.dispatch,false);
    assert.throws(()=>project(role,folder));
    assert.throws(()=>project(role==='runner'?'builder':'runner',folder,true));
  });
}
test('a self-consistent replacement inventory cannot bless leaked data',t=>{
  const folder=temp(t);
  project('runner',folder);
  const path=join(folder,'WORKSPACE.json');
  const meta=JSON.parse(readFileSync(path));
  const key='state/extra.json';
  writeFileSync(join(folder,key),'{}');
  meta.files[key]=sha('{}');
  writeFileSync(path,JSON.stringify(meta));
  assert.throws(()=>project('runner',folder,true));
});
test('junction, hard link, extra hidden folder and recursive destination rejected',t=>{
  const folder=temp(t);
  project('runner',folder);
  const sub=join(folder,'.quarantine');
  mkdirSync(sub);
  assert.throws(()=>project('runner',folder,true));
  rmSync(sub,{recursive:true});
  linkSync(join(folder,'README.md'),join(folder,'..','alias'));
  assert.throws(()=>project('runner',folder,true));
  const target=temp(t);
  symlinkSync(folder,target,'junction');
  assert.throws(()=>project('runner',target,true));
  assert.throws(()=>project('runner',resolve(base,'would-leak')));
  assert.throws(()=>project('unknown',temp(t)));
  assert.equal(lstatSync(target).isSymbolicLink(),true);
});
test('only the pinned input subset is required and a changed pool is held',t=>{
  const folder=temp(t);
  const {sources}=references(base);
  const keys=['modules/df-workspace/registry/native-index.json','modules/df-workspace/registry/projection.json',...Object.keys(sources.runner)];
  for(const k of keys){
    const dest=join(folder,k.split('/').slice(0,-1).join('/'));
    mkdirSync(dest,{recursive:true});
    writeFileSync(join(folder,k),readFileSync(join(base,k)));
  }
  assert.deepEqual(projection(folder,'runner'),projection(base,'runner'));
  assert.ok(!readdirSync(folder).includes('artifacts'));
  writeFileSync(join(folder,'pool/pool.jsonl'),'{}\n');
  assert.throws(()=>projection(folder,'runner'));
});
