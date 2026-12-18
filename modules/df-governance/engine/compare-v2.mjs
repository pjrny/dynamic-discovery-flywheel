import {shape, integer, digest, requireThat as need} from '../../df-core/core.mjs'
import {canonical, parse, sha} from '../../df-session/canonical.mjs'
import {initial, Kernel} from '../../df-variants/engine/variant-adapter.mjs'
import {verifyProfile, freeze} from './stamina-profile.mjs'

const tiers = ['single-model-stateless','multi-model-heterogeneous','separate-operator']

// Every call replays the entire exposure history. The host retains the latest
// head independently and serializes changes across both arms of a study.
function replay(study, events) {
  digest(study)
  need(Array.isArray(events) && events.length > 0,'history')
  const seen = new Set()
  let head = sha(['df.exposure/1',study]), tainted = false, origin
  for (const e of events) {
    shape(e,['proof','status'])
    digest(e.proof)
    need(!seen.has(e.proof) && ['sealed','exposed','unknown'].includes(e.status),'exposure')
    seen.add(e.proof)
    tainted ||= e.status !== 'sealed'
    head = sha([head,e])
    origin ??= head
  }
  return freeze({study,events,head,origin,state:tainted ? 'TAINTED_ANALYSIS_ONLY' : 'sealed'})
}

export function startExposure(study, event) {
  return replay(study,[parse(canonical(event))])
}

function verified(history, expectedHead) {
  digest(expectedHead)
  const h = parse(canonical(history))
  const checked = replay(h.study,h.events)
  need(checked.head === expectedHead && canonical(checked) === canonical(h),'exposure drift')
  return checked
}

export function appendExposure(history, expectedHead, event) {
  const h = verified(history,expectedHead)
  return replay(h.study,[...h.events,parse(canonical(event))])
}

// Install the resulting digest in config.pins.exposure before Kernel.init.
// Only the stable history origin is included. Late exposure is checked at comparison.
export function exposurePin(binding) {
  const b = parse(canonical(binding))
  shape(b,['profile','profile_sha256','history','exposure_head','isolation_tier','slot'])
  const p = verifyProfile(b.profile,b.profile_sha256)
  const h = verified(b.history,b.exposure_head)
  need(tiers.includes(b.isolation_tier),'isolation')
  integer(b.slot)
  need(b.slot < p.cohort_size && (p.dials.cohort_subset === null ||
    p.dials.cohort_subset.includes(b.slot)),'cohort slot')
  return sha(['df.comparison/1',p.profile_sha256,h.study,h.origin,b.isolation_tier,b.slot])
}

function arm(kernel, manifest) {
  const m = parse(canonical(manifest))
  shape(m,['config','head','binding'])
  digest(m.head)
  const pin = exposurePin(m.binding)
  const c = m.config, b = m.binding, p = b.profile
  const identity = initial(c).identity
  need(c.pins.exposure === pin && c.pins.assumptions === p.assumption_profile_sha256 &&
    c.windowMs === p.dials.compute_budget.budgetMs,'unbound profile')
  const live = Kernel.prototype.status.call(kernel)
  need(live.head === m.head && live.identity === identity && live.state === 'closed','journal drift')
  return m
}

export function compareV2(leftKernel, leftManifest, rightKernel, rightManifest) {
  const left = arm(leftKernel,leftManifest), right = arm(rightKernel,rightManifest)
  const a = left.binding, b = right.binding
  const result = {rate:null, independent:false, admission:false, activation:false, q:null}
  if ([a,b].some(x => x.history.state !== 'sealed')) return {...result,status:'TAINTED_ANALYSIS_ONLY'}
  if (a.isolation_tier !== b.isolation_tier) return {...result,status:'isolation-hold'}
  if (a.profile_sha256 !== b.profile_sha256) return {...result,status:
    a.profile.assumption_profile_sha256 === b.profile.assumption_profile_sha256
      ? 'CROSS-VERSION' : 'ASSUMPTION-DIVERGENCE'}
  need(a.exposure_head === b.exposure_head && a.slot === b.slot,'study drift')
  const checked = Kernel.compare(leftKernel,left.head,rightKernel,right.head)
  return {...result,...checked,profile_sha256:a.profile_sha256,contract:a.profile.base.contract,
    isolation_tier:a.isolation_tier,exposure_head:a.exposure_head}
}

export function demo() {
  const h = startExposure(sha('synthetic-study'),{proof:sha('first'),status:'exposed'})
  return appendExposure(h,h.head,{proof:sha('second'),status:'sealed'})
}
