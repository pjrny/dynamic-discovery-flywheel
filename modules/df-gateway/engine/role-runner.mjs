import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { canonical, sha } from '../../df-session/canonical.mjs'
import { parse } from '../../df-kernel/engine/jcs.mjs'
import { blindPacket, isBlindPacket, checkProposal } from './blind.mjs'
import { clone, keys, need, uint, digest } from './provider-schema.mjs'
import { promptPins } from './prompt-pins.mjs'

const routes = Object.freeze({blinder:'blinder',solver:'solver',A:'forensic_auditor',B:'blind_matcher',
  C:'blind_matcher',paper_forensics:'paper_forensics',analytic_reviewer:'analytic_reviewer'})
const packetId = v => typeof v==='string' && /^T_[a-f0-9]{24}$/.test(v)
const text = v => typeof v==='string' && v.length>0 && v.length<=4096 &&
  !/[\u0000-\u0008\u000b-\u001f\u007f]|(?:authorization|bearer\s|sk-|or-[a-z0-9_-]{12}|:\/\/|[\\@]|\/(?:home|Users)\/|-----BEGIN)/i.test(v)
const handle = v => typeof v==='string' && /^(?:OBJ|INV|MAP|CONST)_[a-f0-9]{12}$/.test(v)
const kinds=['definition','theorem','protocol','empirical','specification','interpretation']
const families=['ENUM','SIEVE','OPT','ALG','DP','SIM','SDP','GRAPHON','QEC','TDA','OTHER','DESK']
const methods=['M1','M2','M3','M4','M5','M7']
const phases=['sources','statement','replication','steps','uncertainty','premises','controls','transfer']
const directions=['quality','completeness_or_topology','signal_or_margin','bridge_or_reuse','calibration_and_verification']
const tag='UNTRUSTED_PROPOSAL'
function vector(a,valid,max=64) {
  need(Array.isArray(a) && a.length<=max && a.every(valid) && new Set(a).size===a.length)
}

function checkPacket(name,p) {
  need(packetId(p.packetId))
  if (name==='blinder') {
    keys(p,['packetId','claim','kind','family','sourcePinned'])
    need(text(p.claim) && kinds.includes(p.kind) && families.includes(p.family) && typeof p.sourcePinned==='boolean')
  } else if (name==='solver') {
    keys(p,['packetId','contractHash','statement','family','method','controls','slice'])
    need(text(p.statement) && digest(p.contractHash) && families.includes(p.family) && p.family!=='DESK' &&
      methods.includes(p.method) && p.method!=='M2' && p.method!=='M3')
    keys(p.controls,['positive','negative'])
    need(digest(p.controls.positive) && digest(p.controls.negative) && p.controls.positive!==p.controls.negative)
    keys(p.slice,['first','last'])
    need(uint(p.slice.first,1e9) && uint(p.slice.last,1e9) && p.slice.last>=p.slice.first)
  } else if (name==='paper_forensics') {
    keys(p,['packetId','question','source','registry','scope','evidence'])
    need(text(p.question) && text(p.scope) && digest(p.registry) && (p.source===null || digest(p.source)))
    vector(p.evidence,digest,32)
  } else {
    keys(p,['packetId','sample','eligible','n','bs_clim','exposure','directions','matched','independent'])
    need(digest(p.sample) && uint(p.n,1e7) && uint(p.eligible,p.n) && typeof p.bs_clim==='number' &&
      p.bs_clim>=0 && p.bs_clim<=1 && ['sealed','exposed','unknown'].includes(p.exposure) &&
      typeof p.matched==='boolean' && typeof p.independent==='boolean')
    keys(p.directions,directions)
    need(Object.values(p.directions).every(v=>['pass','fail','unknown'].includes(v)))
  }
}

function decode(text,name) {
  need(typeof text==='string' && Buffer.byteLength(text)<=65536)
  if (!text.startsWith('<')) return {proposal:clone(parse(text)),artifact:null}
  // A closed, ordered XML envelope only. No DTDs, entities, namespaces or extra blocks.
  need(name==='solver')
  const m=/^<control_plan>(positive-negative-first)<\/control_plan>\s*<manifest_json>([^<>]+)<\/manifest_json>\s*<evaluator_py><!\[CDATA\[([\s\S]+?)\]\]><\/evaluator_py>$/.exec(text)
  need(m && m[0]===text && !m[3].includes(']]>') && !m[2].includes('&') && m[3].trim().length>0)
  return {proposal:clone(parse(m[2])),artifact:createHash('sha256').update(m[3]).digest('hex')}
}

function validate(name,p,q) {
  need(q.status===tag && q.packetId===p.packetId)
  if (name==='blinder') {
    keys(q,['packetId','status','route','blind_surface','contamination'])
    vector(q.blind_surface,handle)
    need(['L0_QUARANTINE','HOLD_DESK','L1_AUDIT','L1_BRIDGE'].includes(q.route) && q.contamination==='unknown')
    if (p.kind==='interpretation') need(q.route==='L0_QUARANTINE')
    else if (!p.sourcePinned || p.family==='DESK') need(q.route==='HOLD_DESK')
    else if (q.route.startsWith('L1_')) need(q.blind_surface.length>0)
  } else if (name==='solver') {
    keys(q,['packetId','status','contractHash','posture','controls','mode','plan'])
    need(q.contractHash===p.contractHash && q.controls==='positive-negative-first')
    need(['logical','conservative','machiavellian','overexcited'].includes(q.posture))
    need(['exact','statistic'].includes(q.mode) && ['plan-only','hold'].includes(q.plan))
    if (['ALG','ENUM','SIEVE','DP'].includes(p.family)) need(q.mode==='exact')
  } else if (name==='paper_forensics') {
    keys(q,['packetId','status','phases','lean','analytics','disposition'])
    need(q.lean==='lookup-only' && typeof q.analytics==='boolean' && ['hold','review'].includes(q.disposition))
    need(Array.isArray(q.phases) && q.phases.length===phases.length)
    for (const [i,v] of q.phases.entries()) {
      keys(v,['phase','state','reference'])
      need(v.phase===phases[i] && ['checked','missing','conflict'].includes(v.state))
      need(v.state==='missing'? v.reference===null : p.evidence.includes(v.reference))
    }
    if (p.source===null || q.phases.some(v=>v.state!=='checked')) need(q.disposition==='hold')
  } else {
    keys(q,['packetId','status','sample','recommendation','directions','caveat','activation'])
    need(q.sample===p.sample && canonical(q.directions)===canonical(p.directions) && q.activation===false &&
      q.caveat==='sensitivity-only' && ['approve','reject','hold'].includes(q.recommendation))
    if (p.eligible===0 || p.n<30 || p.bs_clim<0.015 || p.exposure!=='sealed' || !p.matched ||
        !p.independent || Object.values(p.directions).includes('unknown')) need(q.recommendation==='hold')
    if (Object.values(p.directions).filter(v=>v==='pass').length<4) need(q.recommendation!=='approve')
  }
  return q
}

export function prepareRole(name,input,gate=null) {
  try {
    need(typeof name==='string' && Object.hasOwn(routes,name))
    const blind=['A','B','C'].includes(name)
    need(name==='C' || gate===null)
    const packet=blind?blindPacket(name,input,gate):clone(input,16384)
    if (blind) need(isBlindPacket(name,packet))
    else checkPacket(name,packet)
    const b=readFileSync(new URL('../06_runtime_agent_prompts/'+name+'.md',import.meta.url))
    const promptDigest=createHash('sha256').update(b).digest('hex')
    need(promptDigest===promptPins[name])
    const messages=Object.freeze([Object.freeze({role:'system',content:b.toString('utf8')}),
      Object.freeze({role:'user',content:canonical(packet)})])
    const packetDigest=sha(packet)
    return Object.freeze({role:routes[name],name,messages,promptDigest,packetDigest,blind,
      accept(value) {
        try {
          const {proposal,artifact}=decode(value,name)
          need(proposal.status===tag)
          const checked=blind?checkProposal(name,packet,proposal):validate(name,packet,proposal)
          return {proposal:checked,artifactDigest:artifact,admission:false,activation:false}
        } catch { throw new Error('proposal-held') }
      }
    })
  } catch { throw new Error('role-held') }
}
