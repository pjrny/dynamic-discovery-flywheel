// Conditional sidecar. The existing finite adapter owns evaluation and scope.
import { createHmac } from 'node:crypto'
import { canonical, parse, sha } from '../df-kernel/engine/jcs.mjs'
import { fixture as finiteExample, run as finiteCheck } from '../df-variants/adapters/paper-axiom-conditional.mjs'

const schema = 'df.conditional-overlay/1'
const pin = x => typeof x==='string' && /^[a-f0-9]{64}$/.test(x) && new Set(x).size > 1
const need = ok => { if (!ok) throw new Error('premise-held') }
const exact = (o,fields) => need(o && !Array.isArray(o) && typeof o==='object' &&
  Object.keys(o).length===fields.length && fields.every(k=>Object.hasOwn(o,k)))
const clean = x => parse(typeof x==='string' ? x : canonical(x))

// A read adapter for historical displays. Never use a legacy handle on a new wire.
export function vocabulary(token) {
  need(typeof token==='string')
  if (/^(OBJ|INV|MAP)_[a-f0-9]{12}$/.test(token)) return 'epoch48'
  if (/^(OBJ|INV|MAP)_(?:[1-9]|[1-5][0-9]|6[0-4])$/.test(token)) return 'legacy64'
  throw new Error('invalid-handle')
}

// A trusted curator owns the 32-byte random epoch key. Do not serialize it.
// The caller must supply the same key for all items in a disclosed epoch.
export function handles(key,epoch,records) {
  need(Buffer.isBuffer(key) && key.length===32 && new Set(key).size>1 && pin(epoch))
  const rows=clean(records)
  need(Array.isArray(rows) && rows.length>0 && rows.length<=10000)
  const issued=new Map()
  return rows.map(({kind,id,...other})=>{
    need(!Object.keys(other).length && ['OBJ','INV','MAP'].includes(kind) && pin(id))
    const hex=createHmac('sha256',key).update(canonical([schema,epoch,kind,id])).digest('hex')
    const token=kind+'_'+hex.slice(0,12)
    need(!issued.has(token) || issued.get(token)===id)
    issued.set(token,id)
    return token
  })
}

// This boundary accepts no bibliographic metadata. The caller separately authorizes
// the structural release and keeps its receipt outside the recipient view.
export function project(input,key) {
  const row=clean(input)
  exact(row,['epoch','parent','method','source','object','invariant','premises','consequence','domain','controls'])
  const {epoch,parent,method,source,object,invariant,premises,consequence,domain,controls}=row
  need([epoch,parent,method,source,object,invariant].every(pin))
  const [obj,inv]=handles(key,epoch,[{kind:'OBJ',id:object},{kind:'INV',id:invariant}])
  const opaque=createHmac('sha256',key).update(canonical([schema,epoch,'revision',source])).digest('hex')
  const task={schema:'df.paper-fork/1',pins:{parent,source:opaque,method,controls:sha(controls)},
    premises,consequence,domain,controls}
  const overlay={schema,epoch,object:obj,invariant:inv,perturbation_depth:'conditional_paper',
    E5_conjectural:true,tag:'ASSUMPTION-DIVERGENCE',task}
  const pins={overlay:sha(overlay),epoch,parent,method}
  const report=inspectPremise(overlay,pins)
  return {overlay,pins,report}
}

export function inspectPremise(payload,expected) {
  const x=clean(payload),p=clean(expected)
  exact(p,['overlay','epoch','parent','method'])
  exact(x,['schema','epoch','object','invariant','perturbation_depth','E5_conjectural','tag','task'])
  need(x.schema===schema && x.tag==='ASSUMPTION-DIVERGENCE' && x.E5_conjectural===true &&
    x.perturbation_depth==='conditional_paper' && x.object.startsWith('OBJ_') && x.invariant.startsWith('INV_') &&
    vocabulary(x.object)==='epoch48' && vocabulary(x.invariant)==='epoch48')
  need(Object.values(p).every(pin) && sha(x)===p.overlay && x.epoch===p.epoch &&
    x.task.pins.parent===p.parent && x.task.pins.method===p.method && x.task.pins.controls===sha(x.task.controls))
  const check=finiteCheck(x.task)
  need(check.parent_assumption_profile_sha256===p.parent && check.E5_conjectural===true &&
    check.tag===x.tag && check.q===null && !check.admitted && !check.activation)
  return {schema:'df.checked-conditional/1',state:check.status!=='checked'?'hold':
    check.consequence?'conditional-review':'counterexample-review',reason:check.reason,
    tested:check.checked,excluded:check.excluded??null,overlay:p.overlay,profile:check.assumption_profile_sha256,
    parent:p.parent,tag:x.tag,admission:false,activation:false,dispatch:false,sameContext:false,score:null}
}

export function premiseFixture() {
  const {premises,consequence,domain,controls}=finiteExample()
  const fields=Object.fromEntries(['epoch','parent','method','source','object','invariant'].map(k=>[k,sha(['sample',k])]))
  return {...fields,premises,consequence,domain,controls}
}
