// Rebuild the family view from the fixed public sources. This entry point emits no row identities.
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {fileURLToPath, pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import {canonical,parse,sha} from '../df-kernel/engine/jcs.mjs'

const lockSha='f4394aef1a0229931c3a225991c743dee24a6dbf3264ab59b7029d21f6e6ccb8'
const digest=bytes=>createHash('sha256').update(bytes).digest('hex')
const decode=bytes=>new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes)
const need=ok=>{ if(!ok)throw Error('snapshot-held') }
const verdicts=['CONTINUE','PARK','KILL','DESK','PRIOR','INCUMBENT-SKIP','DESK-REASSIGN?']
const evidence=['linked_output','reported_only','unexecuted','scoping','wrong_statement']
const families=['ALG','DESK','DP','ENUM','GRAPHON','OPT','OTHER','QEC','SDP','SIEVE','SIM','TDA']
const empty=keys=>Object.fromEntries(keys.map(k=>[k,0]))
const pathFromModule=path=>fileURLToPath(new URL(path,import.meta.url))
const root=pathFromModule('../../')
const lines=s=>s.trimEnd().split(/\r?\n/)
const total=o=>Object.values(o).reduce((a,b)=>a+b,0)

export function sources(){
  const bytes=readFileSync(pathFromModule('snapshot-lock.json'))
  need(digest(bytes)===lockSha)
  return parse(decode(bytes))
}

// The immutable byte check precedes the line parser. No code, arguments or
// output paths are read from the historical files.
export function summarize(read=key=>readFileSync(resolve(root,key))) {
  const {native,reference,edition,files}=sources()
  const text=new Map()
  for(const [path,expected] of Object.entries(files)) {
    const bytes=read(path)
    need(Buffer.isBuffer(bytes) && digest(bytes)===expected)
    text.set(path,decode(bytes))
  }
  const data=key=>lines(text.get(key)).map(line=>parse(line))
  const groups=Object.fromEntries(families.map(family=>[family,
    {family,roster:0,verdicts:empty(verdicts),G0:empty(evidence),G1_linked:0}]))
  const roster=new Map(),clusters=new Map(),decided=new Set(),first=new Set()
  for(const [i,r] of data('pool/pool.jsonl').entries()) {
    need(!roster.has(r.id));roster.set(r.id,i+1)
  }
  for(const [i,r] of data('pool/clusters.jsonl').entries()) {
    need(roster.has(r.id)&&!clusters.has(r.id)&&families.includes(r.family))
    clusters.set(r.id,{line:i+1,family:r.family})
    groups[r.family].roster++
  }
  for(const path of text.keys())if(path.endsWith('-verdicts.jsonl')){
    for(const {entry,verdict} of data(path)) {
      need(clusters.has(entry)&&!decided.has(entry)&&verdicts.includes(verdict))
      decided.add(entry)
      groups[clusters.get(entry).family].verdicts[verdict]++
    }
  }
  need(decided.size===600 && clusters.size===600 && roster.size===600)
  const events=data('pool/results.jsonl')
  const refs=lines(text.get('reports/evidence-fw-2026-12-09-r2/references.tsv'))
  const header=refs.shift().split('\t')
  need(new Set(header).size===header.length && refs.length===events.length && refs.length===422)
  for(const [i,line] of refs.entries()){
    const fields=line.split('\t')
    need(fields.length===header.length)
    const r=Object.fromEntries(header.map((k,j)=>[k,fields[j]])), e=events[i]
    const member=clusters.get(e.entry)
    need(member && r.entry===e.entry && r.gate===e.gate && r.batch===e.batch &&
      r.event_line===String(i+1) && r.pool_line===String(roster.get(r.entry)) &&
      r.cluster_line===String(member.line) && r.snapshot_family===member.family &&
      Number(r.raw_q)===e.q && r.raw_reading===e.reading && evidence.includes(r.execution_evidence))
    if(e.gate==='G0'){
      need(!first.has(r.entry));first.add(r.entry)
      groups[member.family].G0[r.execution_evidence]++
    }else{
      need(e.gate==='G1'&&first.has(r.entry)&&r.execution_evidence==='linked_output')
      groups[member.family].G1_linked++
    }
  }
  const rows=Object.values(groups)
  need(first.size===416&&rows.every(r=>total(r.verdicts)===r.roster && total(r.G0)<=r.roster))
  return {edition,native,references:reference,rows}
}

export function table(input) {
  const data=parse(canonical(input))
  need(sha(data)===snapshotDigest)
  return [['family','roster',...verdicts,...evidence.map(k=>'G0_'+k),'G1_linked','no_G0_row'],
    ...data.rows.map(x=>[x.family,x.roster,...verdicts.map(k=>x.verdicts[k]),
      ...evidence.map(k=>x.G0[k]),x.G1_linked,x.roster-total(x.G0)])]
}

export const snapshotDigest='2b16738eab3671d2ac776c5a525c29e1a788820cb2e39e577e7af21d36f34685'
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url){
  try{
    const args=process.argv.slice(2)
    need(args.length===1&&['json','tsv','verify','portable'].includes(args[0]))
    const view=args[0]==='portable' ? parse(readFileSync(pathFromModule('fixtures/history.json'),'utf8')) : summarize()
    const rows=table(view)
    if(args[0]==='json') console.log(canonical(view))
    if(['tsv','portable'].includes(args[0])) console.log(rows.map(row=>row.join('\t')).join('\n'))
    if(args[0]==='verify')console.log(canonical({snapshot:sha(view),families:view.rows.length,
      scope:'historical-only',jobs:0,admission:false,score:null}))
  } catch {
    console.error('Snapshot held. Check the pinned public sources and run from a full checkout.')
    process.exitCode=2
  }
}
