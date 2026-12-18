// Offline coordinator. No uploaded code, model, job, network or activation hook.
import {createHash, randomBytes} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'

export function requireThat(ok, reason='invalid') { if (!ok) throw Error(reason) }
export function shape(x, fields) {
  requireThat(x && Object.getPrototypeOf(x) === Object.prototype &&
    Object.keys(x).sort().join('\0') === [...fields].sort().join('\0') &&
    Object.keys(x).every(k=>!k.includes('\0')), 'fields')
}
export const sha = b => createHash('sha256').update(b).digest('hex')
export const digest = h => requireThat(typeof h === 'string' && /^[0-9a-f]{64}$/.test(h) &&
  new Set(h).size>1, 'digest')
export function integer(n, min=0) { requireThat(Number.isSafeInteger(n) && n>=min && !Object.is(n,-0), 'integer') }

// Cross-runtime subset. No fractional JSON numbers, non-ASCII strings or implicit conversion.
export function canonical(x) {
  if (x===null || typeof x==='boolean') return String(x)
  if (typeof x==='number') {
    requireThat(Number.isSafeInteger(x) && !Object.is(x,-0),'precision')
    return String(x)
  }
  if (typeof x==='string') {
    requireThat(/^[\x20-\x7e]*$/.test(x),'text')
    return JSON.stringify(x)
  }
  if (Array.isArray(x)) return '['+Array.from(x,canonical).join(',')+']'
  requireThat(x && Object.getPrototypeOf(x)===Object.prototype,'type')
  return '{'+Object.keys(x).sort().map(k=>canonical(k)+':'+canonical(x[k])).join(',')+'}'
}
export const pin = x=>sha(canonical(x))
export function parse(s) {
  const v=JSON.parse(s)
  requireThat(canonical(v)===s,'noncanonical or duplicate keys')
  return v
}

export const originalHash='67a90094a77c03b683c57927536efb4e84c77c0b868985f3e16ee98199150654'
export function checkedBytes(bytes,expected){
  if(sha(bytes)===expected) return bytes
  const lf=Buffer.from(bytes.toString('utf8').replaceAll('\r\n','\n'))
  requireThat(sha(lf)===expected,'source drift')
  return lf
}

export function original(root=fileURLToPath(new URL('../../',import.meta.url))) {
  const bytes=readFileSync(new URL('original.json',import.meta.url))
  requireThat(sha(bytes)===originalHash,'release')
  const release=JSON.parse(bytes)
  for (const [file,h] of Object.entries(release.files))
    checkedBytes(readFileSync(join(root,file)),h)
  const lines=f=>readFileSync(join(root,'pool',f+'.jsonl'),'utf8').trim().split('\n').map(JSON.parse)
  const ids=lines('pool').map(r=>String(r.id)), clusters=lines('clusters')
  const set=new Set(ids)
  requireThat(ids.length===600 && set.size===600 && clusters.length===600 &&
    new Set(clusters.map(r=>String(r.id))).size===600 && clusters.every(r=>set.has(String(r.id))),'cohort')
  return {commit:release.commit,framework:release.framework,binding:originalHash,
    cases:ids.length,families:new Set(clusters.map(r=>r.family)).size,activation:false}
}

// These are staged plans, not evaluator outcomes.
export const variants=['dfv1-fixed','fdf-adaptive','v2-loo-eb-canary',
  'paper-axiom-conditional','family-foundation-backprop','custom-plugin']
export function plan(profile, target) {
  shape(profile,['variant','transport','placement','cadence'])
  requireThat(['api','mcp','portable','hybrid'].includes(profile.transport) &&
    ['cloud','local','hybrid','portable'].includes(profile.placement) &&
    ['manual','batch','scheduled'].includes(profile.cadence),'profile')
  requireThat(variants.includes(profile.variant) && profile.variant!=='custom-plugin','adapter-unavailable')
  shape(target,['start','end','width','depth','context','method','family'])
  const {start,end,width,context,method,family,depth}=target
  digest(context); integer(start);integer(end,1);integer(width,1);integer(depth)
  requireThat(start<end && end-start<=1_000_000 && width<=end-start && depth<=1,'budget')
  requireThat(['ENUM','SIEVE','ALG','DP','OPT','SIM','SDP','GRAPHON','QEC','TDA'].includes(family) &&
    ['M1','M4','M5','M7'].includes(method),'restricted')
  const mode=({'dfv1-fixed':'fixed','fdf-adaptive':'checked-chunk','v2-loo-eb-canary':'shadow',
    'paper-axiom-conditional':'premise-review','family-foundation-backprop':'method-review'})[profile.variant]
  return {id:pin({profile,target,originalHash}),mode,profile:{...profile},target:{...target},dispatch:false}
}

export function split(start,end,n) {
  integer(start);integer(end)
  requireThat([2,3].includes(n) && end-start>=n,'partition')
  const cut=i=>Number(BigInt(start)+BigInt(i)*BigInt(end-start)/BigInt(n))
  return Array.from({length:n},(_,i)=>({start:cut(i),end:cut(i+1),mass:[1,n]}))
}

export function delta(parent,change) {
  shape(parent,['axiom','scope','method','depth','authority'])
  for (const key of ['axiom','scope','method']) digest(parent[key])
  requireThat(parent.depth===0 && parent.authority==='fixed','locked-parent')
  shape(change,['field','from','to'])
  const key=change.field
  requireThat(['axiom','scope','method'].includes(key) && parent[key]===change.from &&
    change.to!==change.from,'bad-change')
  digest(change.to)
  const child={...parent,[key]:change.to,depth:1,authority:'proposal'}
  return {parent:pin(parent),profile:child,child:pin(child),axis:key,agreement:false,
    study:({axiom:'premise',method:'method',scope:'scope'})[key],activation:false}
}

export function hint(source,pending,receipt) {
  for(const p of [source,pending]) requireThat(p.id===plan(p.profile,p.target).id,'modified-plan')
  shape(receipt,['source','target','witness','width','status','lane','sequence'])
  digest(receipt.witness);integer(receipt.sequence,1);integer(receipt.width,1)
  requireThat(receipt.source===source.id && receipt.target===pending.id && source.id!==pending.id &&
    receipt.status==='checked' && receipt.lane==='cooperative','sealed')
  requireThat(pin(source.profile)===pin(pending.profile) &&
    plan(pending.profile,pending.target).mode==='checked-chunk','variant')
  const a=source.target,b=pending.target
  requireThat(a.end===b.start && ['context','family','method','depth'].every(k=>a[k]===b[k]),'scope')
  requireThat(receipt.width!==b.width && receipt.width<=Math.min(b.end-b.start,2*b.width) &&
    receipt.width>=Math.ceil(b.width/2),'width')
  return {next:plan(pending.profile,{...b,width:receipt.width}),dependency:source.id,
    independent:false,receipt:pin(receipt)}
}

export function membership(contract,ids,expected) {
  const n=new Map([['PILOT-100-v1',100],['H2H-100-128-v1',128],['DFv1-native-191',191],['roster',600]]).get(contract)
  digest(expected)
  requireThat(n && Array.isArray(ids) && ids.length===n && new Set(ids).size===n &&
    ids.every(s=>typeof s==='string' && /^[A-Za-z0-9_.:-]{1,80}$/.test(s)) &&
    pin([...ids].sort())===expected,'membership')
  return {contract,n,identity:pin([contract,expected]),closed:false}
}

// Reference gateway accepts denied options as holds. No chargeable or remote path exists.
export function preflight(x) {
  shape(x,['provider','cost','model','controls','scope','funds','frozen','fidelity','remaining','flatCycles'])
  for (const k of ['cost','funds','remaining','flatCycles']) integer(x[k])
  requireThat(typeof x.frozen==='boolean','flag')
  if (x.provider!=='none' || x.model!==null || x.cost!==0 || x.funds!==0) return 'blocked-external'
  if (x.frozen || x.fidelity!=='pass' || x.scope!=='cleared') return 'hard-stop'
  if (x.controls!=='pass') return 'failed-control'
  if (!x.remaining) return 'budget-stop'
  return x.flatCycles>=4 ? 'review-stagnation' : 'preview-only'
}

// A curator creates a random per-ticket handle. Only this projection can reach the broker.
export function minimize(request,token=randomBytes(16).toString('hex')) {
  shape(request,['lane','history','control','intent','state','relation','evidence','deadline','policy','revoked'])
  requireThat(request.lane==='3A' && request.history===0 && request.control==='pass' &&
    request.state==='open' && request.revoked===false,'unavailable')
  requireThat(['check','review'].includes(request.intent) &&
    ['requires','conflicts','tests'].includes(request.relation),'unmapped')
  integer(request.deadline,1);digest(request.evidence);digest(request.policy);requireThat(request.policy===originalHash,'policy')
  requireThat(typeof token==='string' && /^[0-9a-f]{32}$/.test(token),'token')
  return {protocol:'handoff/1',lane:'3B',token,history:0,intent:request.intent,relation:request.relation}
}
