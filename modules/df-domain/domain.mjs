// Coordinator-side reference pack. Do not resolve or run evaluator paths from the roster.
import {lstatSync, mkdirSync, readdirSync, readFileSync, writeFileSync} from 'node:fs'
import {dirname, join, resolve, parse as parsePath} from 'node:path'
import {fileURLToPath, pathToFileURL} from 'node:url'
import {canonical, checkedBytes, digest, original, originalHash, pin, requireThat as must, sha, shape, variants} from '../df-core/core.mjs'

const root=fileURLToPath(new URL('../../',import.meta.url))
const name='math-open-fw-2026-12-09-r2'
const modes=variants.filter(v=>v!=='custom-plugin')
const keys=['statement-fidelity','explicit-scope','positive-control','known-failure','coverage','budget','independent-replay']
const wire=x=>Buffer.from(canonical(x)+'\n','ascii')
const jsonl=bytes=>bytes.toString('utf8').trimEnd().split('\n').map(row=>JSON.parse(row))
const counts=(rows,field)=>Object.fromEntries([...new Set(rows.map(x=>x[field]))].sort()
  .map(t=>[t,rows.filter(r=>r[field]===t).length]))

export function reference(){
  const base=original()
  const releaseBytes=readFileSync(new URL('../df-core/original.json',import.meta.url))
  must(sha(releaseBytes)===originalHash,'source')
  const {files}=JSON.parse(releaseBytes)
  const file=k=>checkedBytes(readFileSync(join(root,k)),files[k])
  const pool=file('pool/pool.jsonl'),clusters=file('pool/clusters.jsonl')
  const rows=jsonl(pool), registry=jsonl(clusters)
  const summary={cases:rows.length,family:counts(registry,'family'),tier:counts(rows,'tier'),
    availability:counts(registry,'evaluator_status')}
  const data={
    'pool.jsonl':pool,'clusters.jsonl':clusters,
    'assumptions.json':wire({schema:'df.scope/1',historical:'unresolved',defaultPremise:null,
      inheritance:false,require:['statement','scope','assumptions','axioms','measurement','coverage']}),
    'controls/index.json':wire({schema:'df.controls/1',required:keys,certified:[],missing:'hold'}),
    'evaluators/index.json':wire({schema:'df.evaluators/1',availability:summary.availability,
      references:'inert',allowed:[],executable:false}),
    'backprop_spec.json':wire({schema:'df.proposals/1',parent:originalHash,
      changes:['method','assumptions','axioms','scope'],changesPerBranch:1,
      destination:'review',updateLedger:false,automatic:false})
  }
  const manifest={schema:'df.domain/1',edition:'1.0.0',name,base,summary,
    governance:files['docs/governance-v2-enacted.md'],rubric:files['docs/risk-reward-layer.md'],
    files:Object.fromEntries(Object.entries(data).map(([k,v])=>[k,sha(v)])),
    use:'coordinator-only',modes,dispatch:false,admission:false}
  return {...data,'pack.json':wire(manifest)}
}

function plain(path,dir){
  const s=lstatSync(path)
  must(!s.isSymbolicLink() && (dir?s.isDirectory():s.isFile()&&s.nlink===1),'path')
  return s
}
function parent(path){
  const p=resolve(path)
  must(p!==parsePath(p).root,'root')
  for(let v=dirname(p);;v=dirname(v)){
    plain(v,true)
    if(dirname(v)===v) break
  }
  return p
}
function receipt(data){
  const {base,summary}=JSON.parse(data['pack.json'])
  return {schema:'df.domain-receipt/1',domain:name,manifest:sha(data['pack.json']),
    original:base.commit,summary,executable:0,graded:0,jobs:0,automatic:false}
}

export function verify(path){
  const dir=parent(path),data=reference()
  for(const d of ['','controls','evaluators']){
    const location=join(dir,d)
    plain(location,true)
    const names=(d?['index.json']:[...new Set(Object.keys(data).map(k=>k.split('/')[0]))]).sort()
    must(canonical(readdirSync(location).sort())===canonical(names),'members')
  }
  for(const [k,expected] of Object.entries(data)){
    const p=join(dir,k)
    must(plain(p,false).size===expected.length && readFileSync(p).equals(expected),'changed member')
  }
  return receipt(data)
}

export function create(path){
  const dir=parent(path),data=reference()
  mkdirSync(dir,{mode:0o700})
  for(const d of ['controls','evaluators']) mkdirSync(join(dir,d),{mode:0o700})
  for(const [k,v] of Object.entries(data)) writeFileSync(join(dir,k),v,{flag:'wx',mode:0o600})
  return verify(dir)
}

export function preview(path,profile){
  shape(profile,['variant','placement','transport','cadence'])
  must(modes.includes(profile.variant) && ['portable','local','cloud','hybrid'].includes(profile.placement)
    && ['api','mcp','portable','hybrid'].includes(profile.transport)
    && ['manual','batch','scheduled'].includes(profile.cadence),'settings')
  const {manifest}=verify(path)
  const selection={schema:'df.selector/1',manifest,profile:{...profile}}
  return {...selection,settings:pin(selection),dispatch:false}
}

export function pair(path,left,right,expected){
  digest(expected)
  const a=preview(path,left),b=preview(path,right)
  must(a.manifest===b.manifest && a.manifest===expected,'anchor')
  must(left.variant==='dfv1-fixed' && right.variant==='fdf-adaptive' &&
    canonical({...left,variant:right.variant})===canonical(right),'confounded')
  return {schema:'df.design-preview/1',input:expected,arms:[a.settings,b.settings],
    changed:'variant',state:'requires-case-pins-and-independent-custody',
    observations:0,comparisons:0,unlocked:false,dispatch:false}
}

function main(args){
  const [action,path,key]=args
  if(action==='inspect' && args.length===1) return receipt(reference())
  if(action==='create' && args.length===2) return create(path)
  if(action==='verify' && args.length===2) return verify(path)
  if(action==='pair' && args.length===3){
    const left={variant:'dfv1-fixed',transport:'portable',placement:'local',cadence:'manual'}
    return pair(path,left,{...left,variant:'fdf-adaptive'},key)
  }
  throw Error('usage')
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  try { console.log(canonical(main(process.argv.slice(2)))) }
  catch { console.error('{"state":"hold","dispatch":false}');process.exitCode=2 }
}
