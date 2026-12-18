import test from 'node:test';
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { mkdirSync, mkdtempSync, writeFileSync, rmSync, readFileSync, linkSync } from 'node:fs';
import { canonical } from '../../df-session/canonical.mjs';
import { sha } from '../../df-core/core.mjs';
import { createMath } from '../engine/math.mjs';
import { loadDomain } from '../engine/domain-pack-loader.mjs';

const pin = 'a751b376fb5bc39774a25b674fc4aeda65baca90f2a4a42c145d19bb858a5e26';
function temp(t) {
  const base = mkdtempSync(join(tmpdir(),'df-domain-'));
  t.after(()=>rmSync(base,{recursive:true,force:true}));
  const path = join(base,'pack');
  createMath(path);
  const put = (k,s) => writeFileSync(join(path,k),s);
  const get = k => readFileSync(join(path,k),'utf8');
  const json = (k,x) => put(k,canonical(x)+'\n');
  const update = (f = ()=>{}) => {
    const meta = JSON.parse(get('pack.json'));
    f(meta);
    for (const k of Object.keys(meta.files)) meta.files[k] = sha(get(k));
    json('pack.json',meta);
  };
  const example = () => {
    json('pool.jsonl',{id:'x',statement:' x ',note:'withheld'});
    json('clusters.jsonl',{id:'x',family:'DESK'});
    update(m=>Object.assign(m,{id:'example',roster:'review-statement',count:1,mandatory_holds:['x']}));
    json('backprop_spec.json',{...JSON.parse(get('backprop_spec.json')),mandatory_holds:['x']});
    update();
  };
  return {path,put,get,json,update,example};
}
test('source roster, native row bytes and unaltered K3 hold', t=>{
  const {path,get} = temp(t);
  const {receipt:r,records} = loadDomain(path,pin);
  assert.equal(r.count,600);
  assert.equal(new Set(records.map(x=>x.family)).size,12);
  assert.deepEqual(records.filter(x=>x.mandatory).map(x=>x.id),['K3']);
  assert.equal(Object.values(r.controls).filter(x=>x.positive && x.negative).length,5);
  const row = get('pool.jsonl').split('\n')[0];
  assert.equal(records[0].rowHash,sha(row));
  assert.equal(records[0].statementHash,sha(JSON.parse(row).name));
  assert.ok(records.every(x=>x.statementKind==='title-only' && !Object.hasOwn(x,'note')));
  assert.equal(r.jobs+r.scored,0);
  assert.throws(()=>createMath(path));
});
test('CRLF transport and excluded scratch leave the digest stable', t=>{
  const {path,put,get}=temp(t);
  for(const k of ['pack.json',...Object.keys(JSON.parse(get('pack.json')).files)])
    put(k,get(k).replaceAll('\n','\r\n'));
  for(const dir of ['.local','evaluators/__pycache__']){
    mkdirSync(join(path,dir));
    put(dir+'/ignored','ignored');
  }
  assert.equal(loadDomain(path,pin).receipt.domain_pack_sha256,pin);
  put('pool.jsonl','\r'+get('pool.jsonl'));
  assert.throws(()=>loadDomain(path));
});
test('untrusted extension retains spaces, has no native certificate or blind link',t=>{
  const {path,example}=temp(t);
  example();
  const {receipt:r,records,opaque} = loadDomain(path);
  assert.equal(records[0].statementHash,sha(' x '));
  assert.equal(r.controls,null);
  assert.equal(r.dispatch || r.admission || r.pinned || r.original,false);
  assert.deepEqual(Object.keys(opaque()[0]),['kind','token']);
  assert.notEqual(opaque()[0].token,opaque()[0].token);
  assert.throws(()=>loadDomain(path,pin));
});
test('a freshly hashed forged original still fails',t=>{
  const {path,update,get,put}=temp(t);
  put('controls/sieve.json',get('controls/sieve.json').replace('11','12'));
  update();
  assert.throws(()=>loadDomain(path),/original scope/);
});
test('duplicate IDs, absent holds and unknown classes fail closed',t=>{
  const {path,example,put,get,update,json}=temp(t);
  example();
  const line=get('pool.jsonl');
  put('pool.jsonl',line.repeat(2));
  update();
  assert.throws(()=>loadDomain(path),/row/);
  put('pool.jsonl',line);
  json('clusters.jsonl',{id:'x',family:'toString'});
  update();
  assert.throws(()=>loadDomain(path),/cluster/);
  json('clusters.jsonl',{id:'x',family:'DESK'});
  update(m=>m.mandatory_holds=[]);
  assert.throws(()=>loadDomain(path),/scope/);
});
test('reject duplicate JSON keys and cyclic assumption branches',t=>{
  const {path,example,put,get,update,json}=temp(t);
  example();
  const line = get('pool.jsonl');
  put('pool.jsonl','{"id":"x",'+line.slice(1));
  update();
  assert.throws(()=>loadDomain(path));
  put('pool.jsonl',line);
  const a=JSON.parse(get('assumptions.json'));
  a.profiles['finite-v1'].parent='sieve-v1';
  json('assumptions.json',a);
  update();
  assert.throws(()=>loadDomain(path),/parent/);
});
test('no evaluator discovery or execution, no activation flags',t=>{
  const {path,example,put,update,json,get}=temp(t);
  example();
  put('evaluators/example.py','raise RuntimeError()\n');
  assert.throws(()=>loadDomain(path));
  json('evaluators/index.json',{...JSON.parse(get('evaluators/index.json')),sources:['example']});
  update(m=>m.files['evaluators/example.py']='');
  assert.equal(loadDomain(path).receipt.jobs,0);
  for (const k of ['admission','dispatch']) {
    update(m=>{m.admission=false;m[k]=true;});
    assert.throws(()=>loadDomain(path));
  }
});
test('hard-linked members, unexpected folders and missing controls rejected',t=>{
  const {path}=temp(t);
  const key=join(path,'controls','alg.json');
  const alias=join(path,'..','alias');
  linkSync(key,alias);
  assert.throws(()=>loadDomain(path));
  rmSync(alias);
  mkdirSync(join(path,'extra'));
  assert.throws(()=>loadDomain(path));
  rmSync(join(path,'extra'),{recursive:true});
  rmSync(key);
  assert.throws(()=>loadDomain(path));
});
