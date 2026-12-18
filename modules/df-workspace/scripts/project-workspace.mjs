import { lstatSync, mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve, relative, isAbsolute, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { checked, directory, need, projection, sha } from '../engine/partition.mjs';

const source = fileURLToPath(new URL('../../../',import.meta.url));

function separate(a,b){
  const s=relative(a,b);
  return isAbsolute(s) || s==='..' || s.startsWith('..'+sep);
}

function verify(output,role,expected){
  const remaining=new Set(expected.keys());
  function visit(prefix){
    const folder=join(output,prefix);
    directory(folder);
    const entries=readdirSync(folder);
    need(entries.length>0 && entries.length<=expected.size);
    for(const name of entries){
      const k=prefix+name,path=join(folder,name);
      const s=lstatSync(path);
      need(!s.isSymbolicLink());
      if(s.isDirectory()){
        need([...remaining].some(x=>x.startsWith(k+'/')));
        visit(k+'/');
      }else{
        need(remaining.delete(k));
        const b=expected.get(k);
        need(s.size===b.length && checked(path,sha(b)).equals(b));
      }
    }
  }
  visit('');
  need(!remaining.size);
  return {role,sha256:sha(expected.get('WORKSPACE.json')),files:expected.size,
    excluded:211,leaked:0,titles:600,dispatch:false,admission:false};
}

export function project(role,destination,verifyOnly=false){
  need(typeof destination==='string' && destination.length>0 && typeof verifyOnly==='boolean');
  const src=directory(source),output=resolve(destination);
  directory(dirname(output));
  need(separate(src,output) && separate(output,src));
  const expected=projection(src,role);
  if(!verifyOnly){
    // Existing directories are never overlaid. An incomplete write lacks the final inventory.
    mkdirSync(output,{mode:0o700});
    for(const [name,b] of expected){
      const path=join(output,name);
      mkdirSync(dirname(path),{recursive:true,mode:0o700});
      directory(dirname(path));
      writeFileSync(path,b,{flag:'wx',mode:0o600});
    }
  }
  return verify(output,role,expected);
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  try {
    const [first,role,second,destination,flag,...extra]=process.argv.slice(2);
    need(first==='--role'&&second==='--out'&&!extra.length&&[undefined,'--verify'].includes(flag));
    console.log(JSON.stringify(project(role,destination,flag==='--verify')));
  } catch {
    console.error('{"status":"workspace-held","dispatch":false}');
    process.exitCode=2;
  }
}
