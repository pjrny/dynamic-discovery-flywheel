// Run only from a trusted base. Both arguments are full Git commit IDs.
// No checkout, text conversion, artifact following, PR-supplied paths or commands.
import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { checkSubmission } from '../engine/registry-validator.mjs';

function need(ok) { if (!ok) throw Error('change held'); }
const commit = /^[0-9a-f]{40}$/;
const fields = new Map([['exchange.jsonl',262144],['run-manifest.json',16384]]);
function git(cwd,args,maxBuffer=1048576) {
  const env = Object.fromEntries(Object.entries(process.env).filter(([k])=>
    ['PATH','WINDIR','SYSTEMROOT','TMP','TEMP','PATHEXT','SYSTEMDRIVE'].includes(k.toUpperCase())));
  const result=spawnSync('git',['--no-replace-objects','--no-pager',...args],{
    env:{...env,GIT_CONFIG_NOSYSTEM:'1',GIT_CONFIG_GLOBAL:process.platform==='win32'?'NUL':'/dev/null',
      GIT_OPTIONAL_LOCKS:'0',GIT_TERMINAL_PROMPT:'0',GIT_NO_LAZY_FETCH:'1'},
    cwd,windowsHide:true,timeout:15000,maxBuffer,
  });
  need(result.status===0 && !result.error);
  return result.stdout;
}

export function checkChange(cwd,base,merged) {
  need([base,merged].every(x=>typeof x==='string' && commit.test(x)) && base!==merged);
  for(const h of [base,merged])need(git(cwd,['cat-file','-t',h]).toString().trim()==='commit');
  const diff=git(cwd,['diff-tree','-r','--no-commit-id','--raw','--no-renames','--no-abbrev',
    '--no-ext-diff','--no-textconv','-z',base,merged,'--']).toString('latin1').split('\0');
  need(diff.pop()==='' && diff.length%2===0);
  if(!diff.some((x,i)=>i%2 && /^submissions(?:[\\/]|$)/i.test(x)))
    return {status:'UNRELATED',admission:false};
  need(diff.length===4);
  let scope;
  const entries=new Map();
  for(let i=0;i<4;i+=2){
    const header=/^:000000 100644 0{40} ([0-9a-f]{40}) A$/.exec(diff[i]);
    const key=/^submissions\/([a-f0-9]{64})\/(exchange\.jsonl|run-manifest\.json)$/.exec(diff[i+1]);
    need(header && key && !entries.has(key[2]));
    scope ??= key[1];
    need(scope===key[1]);
    const cap=fields.get(key[2]);
    const n=Number(git(cwd,['cat-file','-s',header[1]],128).toString().trim());
    need(Number.isSafeInteger(n)&&n>0&&n<=cap);
    const bytes=git(cwd,['cat-file','blob',header[1]],cap);
    need(bytes.length===n);
    entries.set(key[2],bytes);
  }
  // Extract by fixed trusted names only, never by a caller-controlled path.
  const folder=mkdtempSync(join(tmpdir(),'df-data-'));
  try {
    for(const name of fields.keys())writeFileSync(join(folder,name),entries.get(name),{flag:'wx',mode:0o600});
    const summary=checkSubmission(folder);
    const run=JSON.parse(entries.get('run-manifest.json')).run_sha256;
    need(run===scope);
    return summary;
  } finally {rmSync(folder,{recursive:true,force:true});}
}
if(import.meta.main){
  try {
    need(process.argv.length===4);
    console.log(JSON.stringify(checkChange(process.cwd(),...process.argv.slice(2))));
  } catch {
    console.log('{"status":"HOLD","admission":false,"publication":false}');
    process.exitCode=2;
  }
}
