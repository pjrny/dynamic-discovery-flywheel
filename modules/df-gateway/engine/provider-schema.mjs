// Provider identity, policy and permission to send a particular job are separate inputs.
import { createPublicKey, verify } from 'node:crypto'
import { canonical, parse, sha } from '../../df-session/canonical.mjs'
import { parse as decode } from '../../df-kernel/engine/jcs.mjs'

export const roles=Object.freeze(['blinder','solver','forensic_auditor','blind_matcher','paper_forensics','analytic_reviewer'])
const localKinds=['local_ollama','local_llamacpp','local_vllm','local_sglang']
export const local = r => localKinds.includes(r.kind)
export function need(ok) { if (!ok) throw new Error('gateway-held') }
export function keys(o,names) {
  need(o && Object.getPrototypeOf(o)===Object.prototype &&
    Object.keys(o).length===names.length && names.every(k=>Object.hasOwn(o,k)))
}
export const digest = d => typeof d==='string' && /^[0-9a-f]{64}$/.test(d) && new Set(d).size>1
export const uint = (v,max) => Number.isSafeInteger(v) && v>=0 && v<=max
export function clone(o,limit=65536) {
  const text=canonical(o)
  need(Buffer.byteLength(text)<=limit)
  return parse(text)
}
function freeze(o) {
  if (o && typeof o==='object') {
    Object.values(o).forEach(freeze)
    Object.freeze(o)
  }
  return o
}

function route(r,role,shadow) {
  keys(r,['kind','base','model','endpoint','secret_ref','family','checkpoint','provider','allow_abliterated','must_differ_family_from'])
  need([r.provider,r.family,r.checkpoint].every(digest))
  need(typeof r.model==='string' && r.model.length<=128 && !/(?:sk-|or-|token|secret|@|auto$|\.\.)/i.test(r.model))
  need(typeof r.allow_abliterated==='boolean' && (r.must_differ_family_from===null ||
    (roles.includes(r.must_differ_family_from) && r.must_differ_family_from!==role)))
  if (r.allow_abliterated) need(shadow && local(r) && ['solver','forensic_auditor','paper_forensics'].includes(role))
  if (local(r)) {
    need(/^http:\/\/127\.0\.0\.1:[1-9][0-9]{3,4}\/v1$/.test(r.base) && Number(new URL(r.base).port)>=1024)
    need(r.endpoint===null && r.secret_ref===null)
    need(/^[A-Za-z0-9][A-Za-z0-9_.-]*(?:\/[A-Za-z0-9][A-Za-z0-9_.-]*)?(?::[A-Za-z0-9._-]+)?$/.test(r.model))
  } else {
    need(typeof r.secret_ref==='string' && /^(?:env|keychain):[A-Z][A-Z0-9_]{1,62}$/.test(r.secret_ref))
    if (r.kind==='openrouter') {
      need(r.base==='https://openrouter.ai/api/v1' &&
        /^[a-z0-9][a-z0-9._-]*\/[a-z0-9][a-z0-9._-]*:free$/.test(r.model) &&
        !r.model.startsWith('openrouter/'))
      need(typeof r.endpoint==='string' && /^[a-z0-9][a-z0-9-]{0,40}(?:\/[a-z0-9-]{1,32}){0,3}$/.test(r.endpoint))
    } else {
      need(r.kind==='direct-api' && ['https://api.mistral.ai/v1','https://integrate.api.nvidia.com/v1'].includes(r.base))
      need(r.endpoint===null && /^[a-z0-9][a-z0-9_.-]*(?:\/[a-z0-9][a-z0-9_.-]*)?$/.test(r.model))
    }
  }
}

export function providers(value) {
  try {
    const c=clone(typeof value==='string'?decode(value):value)
    keys(c,['schema','budget_usd','max_requests','max_tokens','timeout_ms','shadow','roles'])
    need(c.schema==='ddf-providers/v1' && c.budget_usd===0 && typeof c.shadow==='boolean')
    need(uint(c.max_requests,1000) && c.max_requests>0 && uint(c.max_tokens,4096) && c.max_tokens>0)
    need(uint(c.timeout_ms,60000) && c.timeout_ms>=100)
    keys(c.roles,roles)
    const checkpoints=new Map(), coordinates=new Map()
    for (const role of roles) {
      const r=c.roles[role]
      route(r,role,c.shadow)
      const source=sha([r.kind,r.base,r.model])
      if (coordinates.has(source)) need(coordinates.get(source)===r.checkpoint)
      if (checkpoints.has(r.checkpoint)) need(checkpoints.get(r.checkpoint)===r.family)
      checkpoints.set(r.checkpoint,r.family)
      coordinates.set(source,r.checkpoint)
    }
    let distinct=false
    for (const r of Object.values(c.roles)) {
      if (r.must_differ_family_from===null) continue
      const b=c.roles[r.must_differ_family_from]
      need(r.family!==b.family && r.checkpoint!==b.checkpoint && r.provider!==b.provider)
      need((local(r) && local(b)) ? r.base!==b.base :
        (r.kind==='openrouter' && b.kind==='openrouter') ? r.endpoint.split('/')[0]!==b.endpoint.split('/')[0] : r.base!==b.base)
      distinct=true
    }
    return freeze({config:c,configDigest:sha(c),isolation_tier:distinct?'multi-model-heterogeneous':'single-model-stateless'})
  } catch { throw new Error('provider-configuration-held') }
}

export function rolePins(value) {
  const {config}=providers(value)
  return Object.fromEntries(roles.map(name=>{
    const r=config.roles[name]
    return [name,{checkpoint_sha256:r.checkpoint,family_sha256:r.family,provider_sha256:r.provider}]
  }))
}

// Two independently trusted Ed25519 authorities must attest the same sealed run.
// The caller owns the key directory and must check who actually controls each key.
export function verifyIsolation(value,runDigest,evidence,authorities,nowMs) {
  const result=providers(value)
  if (evidence===null) return result.isolation_tier
  try {
    need(digest(runDigest) && uint(nowMs,Number.MAX_SAFE_INTEGER))
    const statements=clone(evidence)
    need(Array.isArray(statements) && statements.length===2 && Array.isArray(authorities) && authorities.length===2)
    const ids=new Set()
    for (const [i,{body,signature}] of statements.entries()) {
      keys(statements[i],['body','signature'])
      keys(body,['schema','host','operator','sealed','runDigest','configDigest','issuedMs','expiresMs','authority'])
      need(body.schema==='df.isolation/1' && body.configDigest===result.configDigest &&
        body.runDigest===runDigest && body.sealed===true && [body.host,body.operator].every(digest))
      need(uint(body.issuedMs,Number.MAX_SAFE_INTEGER) && uint(body.expiresMs,Number.MAX_SAFE_INTEGER) &&
        body.issuedMs<=nowMs && nowMs<body.expiresMs && body.expiresMs-body.issuedMs<=86400000)
      const key=authorities[i]
      need(key?.type==='public' && key.asymmetricKeyType==='ed25519' && typeof signature==='string')
      const pub=createPublicKey({key:key.export({format:'der',type:'spki'}),format:'der',type:'spki'})
      need(sha(pub.export({format:'der',type:'spki'}).toString('base64'))===body.authority)
      const bytes=Buffer.from(signature,'base64')
      need(bytes.length===64 && bytes.toString('base64')===signature &&
        verify(null,Buffer.from(canonical(body)),pub,bytes))
      for (const id of [body.host,body.operator,body.authority]) ids.add(id)
    }
    need(ids.size===6)
    return 'multi-instance-independent'
  } catch { throw new Error('isolation-held') }
}
