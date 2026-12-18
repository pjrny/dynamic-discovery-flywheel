// Inert policy cards. No evaluator, external solver or executable content is loaded.
import {readFileSync} from 'node:fs'
import {sha as bytes, digest, shape, integer, requireThat as need} from '../../df-core/core.mjs'
import {canonical, parse, sha} from '../../df-session/canonical.mjs'

export const REGISTRY_SHA256 = '5c6e9b99441b095d6cdee638492d9bb1ef3df403eda08447cad7bc530dca972d'

function freeze(x) {
  if (x && typeof x === 'object') {
    Object.values(x).forEach(freeze)
    Object.freeze(x)
  }
  return x
}

export function registry() {
  const raw = readFileSync(new URL('../registry/method-skeletons.json',import.meta.url))
  need(bytes(raw) === REGISTRY_SHA256,'method registry drift')
  return freeze(JSON.parse(raw))
}

const copy = x => parse(canonical(x))
const status = (r, reason, extra={}) => freeze({...r.locks, registry_sha256:REGISTRY_SHA256,
  status:reason ? 'hold' : 'metadata-only', reason, admission:false, band_eligible:false, inside:null, q:null, ...extra})

function solverScope(r,p) {
  const s = p.solver
  if (s === null) return p.family !== 'SDP'
  shape(s,['id','version','form','purpose','interface','revision'])
  digest(s.revision)
  const spec = r.solvers.find(t => t.id === s.id)
  if (!spec || !spec.forms.includes(s.form) || !spec.families.includes(p.family) ||
      !spec.purposes.includes(s.purpose) || s.interface !== spec.interface) return false
  if (typeof s.version !== 'string' || !/^[0-9]+\.[0-9]+\.[0-9]+$/.test(s.version) ||
      (spec.version !== null && spec.version !== s.version)) return false
  if (spec.record_family && s.purpose === 'record' && p.family !== spec.record_family) return false
  if (s.form === 'bootstrap-shadow' && p.stage !== 'G0') return false
  if (s.purpose === 'cross-check' && !p.components.includes('disagreement-detector')) return false
  return true
}

function prepare(r,p) {
  shape(p,['registry_sha256','run','context','stage','family','method','scope','solver',
    'components','evaluator','peer','predictor','actor','information','units','band','exposure'])
  need(p.registry_sha256 === REGISTRY_SHA256,'wrong registry')
  for (const k of ['run','context','evaluator','predictor','actor','information','units']) digest(p[k])
  shape(p.band,['declared','estimate','half_width'])
  integer(p.band.declared)
  need(Number.isSafeInteger(p.band.estimate),'estimate')
  integer(p.band.half_width)
  const m = r.methods.find(x => x.id === p.method)
  if (!m || ['locked','deferred','lookup-only'].includes(m.scope)) return status(r,m?.scope ?? 'unknown-method')
  if (p.scope !== m.scope || !['G0','G1'].includes(p.stage)) return status(r,'scope')
  const family = r.tier1.find(x => x.families.includes(p.family))
  if (!family) return status(r,'no-family-guard')
  if (p.predictor === p.actor) return status(r,'role-overlap')
  if (p.exposure !== 'sealed') return status(r,'non-blind')
  const cs = p.components
  need(Array.isArray(cs) && cs.length <= r.components.length && new Set(cs).size === cs.length,'components')
  if (!cs.includes('predictor-actor') || cs.some(k => !r.components.some(c => c.id === k)) ||
      (p.method === 'M7') !== cs.includes('equality-saturation')) return status(r,'component-scope')
  if (!solverScope(r,p)) return status(r,'solver-scope')
  if (cs.includes('disagreement-detector')) {
    if (p.peer === null || p.peer === p.evaluator) return status(r,'dependent-evaluators')
    digest(p.peer)
  } else need(p.peer === null,'unexpected peer')

  const plan_sha256 = sha(p)
  const descriptors = [{tier:1,card:family}, ...r.tier2.filter(x => cs.includes(x.component))
    .map(card => ({tier:2,card}))]
  const guards = descriptors.map(({tier,card}) => {
    const text = canonical({schema:'df.guard/1',tier,card,plan_sha256})
    return {guard:card.id,tier,text,digest:bytes(text)}
  })
  return status(r,null,{plan_sha256,guards,required_check:m.check})
}

export function register(plan) {
  return prepare(registry(),copy(plan))
}

export function inspect(plan, trustedPlanDigest, receipt) {
  const r = registry(), p = copy(plan), registration = prepare(r,p)
  if (registration.reason) return registration
  digest(trustedPlanDigest)
  if (registration.plan_sha256 !== trustedPlanDigest) return status(r,'plan-drift')
  const x = copy(receipt)
  shape(x,['plan_sha256','started','exposure','information','units','actor','observed',
    'controls','verified_check','disagreement','external_micros'])
  if (x.plan_sha256 !== trustedPlanDigest || x.actor !== p.actor ||
      x.information !== p.information || x.units !== p.units) return status(r,'receipt-drift')
  integer(x.started)
  if (p.band.declared >= x.started) return status(r,'late-declaration')
  if (x.exposure !== 'sealed') return status(r,'non-blind')
  if (x.external_micros !== 0) return status(r,'spend')
  if (x.controls !== 'pass' || x.verified_check !== registration.required_check) return status(r,'unchecked')
  if (x.disagreement !== false) return status(r,'escalate')
  need(Number.isSafeInteger(x.observed),'measurement')
  const gap = BigInt(x.observed)-BigInt(p.band.estimate), width = BigInt(p.band.half_width)
  return status(r,null,{plan_sha256:trustedPlanDigest,receipt_sha256:sha(x),
    band_eligible:true,inside:-width <= gap && gap <= width})
}

export function fixture() {
  const p = {registry_sha256:REGISTRY_SHA256,method:'M5',scope:'proposal',family:'ENUM',stage:'G0',
    components:['predictor-actor','witness-first'],solver:null,peer:null,
    band:{declared:10,estimate:50,half_width:3},exposure:'sealed'}
  for (const key of ['run','context','evaluator','predictor','actor','information','units']) {
    p[key] = sha(['synthetic',key])
  }
  const receipt = {plan_sha256:sha(p),started:11,exposure:'sealed',information:p.information,
    units:p.units,actor:p.actor,observed:53,controls:'pass',verified_check:'held-out-data',
    disagreement:false,external_micros:0}
  return {plan:p,receipt}
}

export function demo() {
  const {plan,receipt} = fixture()
  return inspect(plan,register(plan).plan_sha256,receipt)
}
