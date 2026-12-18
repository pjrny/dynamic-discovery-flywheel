import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { syntheticSubmission } from '../engine/registry-validator.mjs';
import { checkChange } from '../scripts/check-pr.mjs';

// Build synthetic Git trees directly. No hooks, remotes or contributor checkout.
function repo(t) {
  const cwd=mkdtempSync(join(tmpdir(),'df-pr-'));
  t.after(()=>rmSync(cwd,{recursive:true,force:true}));
  const env=Object.fromEntries(Object.entries(process.env).filter(([key])=>
    ['SYSTEMROOT','SYSTEMDRIVE','WINDIR','PATH','TMP','TEMP','PATHEXT'].includes(key.toUpperCase())));
  env.GIT_CONFIG_NOSYSTEM='1';
  env.GIT_CONFIG_GLOBAL=process.platform==='win32'?'NUL':'/dev/null';
  for (const role of ['AUTHOR','COMMITTER']) {
    env['GIT_'+role+'_NAME']='Synthetic';
    env['GIT_'+role+'_EMAIL']='fixture'+'@'+'invalid';
  }
  const git=(args,input)=>{
    const p=spawnSync('git',args,{cwd,env,input,windowsHide:true});
    assert.equal(p.status,0,'synthetic git setup');
    return p.stdout.toString().trim();
  };
  git(['init','-q','--object-format=sha1','--bare']);
  const tree=lines=>git(['mktree'],lines.join(''));
  const commit=h=>git(['commit-tree',h,'-m','fixture']);
  const base=commit(tree([]));
  const data=syntheticSubmission();
  const id=JSON.parse(data['run-manifest.json']).run_sha256;
  function build({files=data,dir=id,extra=false,mode='100644',path='submissions'}={}){
    const blob=(name,bits,kind='100644')=>kind+' blob '+git(['hash-object','-w','--stdin'],bits)+'\t'+name+'\n';
    const folder=(name,h)=>'040000 tree '+h+'\t'+name+'\n';
    const group=tree(Object.entries(files).map(([k,v])=>blob(k,v,mode)));
    const rows=[folder(path,tree([folder(dir,group)]))];
    if(extra)rows.push(blob('unrelated.mjs','throw Error("never load me");\n'));
    return commit(tree(rows));
  }
  return {cwd,base,build,data,check:opts=>checkChange(cwd,base,build(opts))};
}
test('two new files checked from a Git tree without checkout',t=>{
  const r=repo(t),result=r.check();
  assert.equal(result.status,'PASS');
  assert.equal(result.admission||result.publication||result.activation,false);
  assert.equal(existsSync(join(r.cwd,'submissions')),false);
  assert.equal(r.check({path:'docs'}).status,'UNRELATED');
});
test('wrong scope, mixed code, executable modes, symlinks and oversized blobs held',t=>{
  const r=repo(t);
  for(const opts of [{mode:'100755'},{mode:'120000'},{extra:true},{dir:'0'.repeat(64)},
    {path:'Submissions'},{files:{...r.data,'exchange.jsonl':Buffer.alloc(262145)}},
    {files:{...r.data,'exchange.jsonl':Buffer.from('tampered\n')}},
    {files:{...r.data,'script.js':Buffer.from('unused')}}])assert.throws(()=>r.check(opts));
});
test('a previously recorded pair cannot be removed or rewritten',t=>{
  const r=repo(t),base=r.build();
  const changed=r.build({files:{...r.data,'exchange.jsonl':Buffer.from('changed')}});
  assert.throws(()=>checkChange(r.cwd,base,changed));
  assert.throws(()=>checkChange(r.cwd,base,r.base));
  assert.throws(()=>checkChange(r.cwd,'HEAD',base));
});
