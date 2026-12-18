// Profile construction is a pre-run operation. Keep the anchor outside the work packet.
import {shape, integer, digest, requireThat as need} from '../../df-core/core.mjs'
import {canonical, parse, sha} from '../../df-session/canonical.mjs'
import {DOM, nativePins} from '../../df-variants/engine/variant-adapter.mjs'
import {MAX_SPLIT_DEPTH} from '../../df-variants/engine/rational-splitter.mjs'

const sizes = Object.freeze({'PILOT-100-v1':100, 'H2H-100-128-v1':128,
  'DFv1-native-191':191, 'DFv1-original-600':600})
export function freeze(x) {
  if (x && typeof x === 'object') {
    Object.values(x).forEach(freeze)
    Object.freeze(x)
  }
  return x
}

const invariants = freeze({
  ...nativePins, domain:DOM, controls_first:true, independent_replay:true,
  q_grades:[0, 0.25, 0.5, 0.8, 1], control_abort_limit:3, dual_disagreements:1,
  m6:false, g3:false, lean:false, quarantine_access:false, activation:false,
  external_micros:0, max_split_depth:MAX_SPLIT_DEPTH, confirm:0.001, flag:0.01,
  probe_limit:1, sprt_upper:20, deterministic_violation_limit:1, g2_dampening:2,
  priorities:[0,1,2,3,4]
})

export function makeProfile(base, overrides = {}) {
  const b = parse(canonical(base)), edit = parse(canonical(overrides))
  shape(b, ['contract','cohort_sha256','assumption_profile_sha256','m6_contract_sha256',
    'variance_floor','max_budget_ms'])
  need(typeof b.contract === 'string' && Object.hasOwn(sizes,b.contract), 'cohort')
  for (const h of [b.cohort_sha256,b.assumption_profile_sha256,b.m6_contract_sha256]) digest(h)
  need(typeof b.variance_floor === 'number' && b.variance_floor > 0, 'floor')
  integer(b.max_budget_ms,1)
  need(b.max_budget_ms <= 300000, 'ceiling')
  const defaults = {
    cohort_subset:null, loop_horizon:4, stagnation_window_sec72:4,
    compute_budget:{budgetMs:b.max_budget_ms, budget_usd:0},
    ebbi_epsilon_floor:0.12, conditional_paper_premises:[]
  }
  need(edit && Object.getPrototypeOf(edit) === Object.prototype, 'dials')
  const d = {...defaults,...edit}
  shape(d, Object.keys(defaults))
  const subset = d.cohort_subset
  if (subset !== null) {
    need(Array.isArray(subset) && subset.length > 0 && subset.length <= sizes[b.contract], 'subset')
    subset.forEach((slot,i) => {
      integer(slot)
      need(slot < sizes[b.contract] && (!i || slot > subset[i-1]), 'cohort order')
    })
    if (subset.length === sizes[b.contract]) d.cohort_subset = null
  }
  integer(d.loop_horizon,1)
  integer(d.stagnation_window_sec72,1)
  shape(d.compute_budget, ['budgetMs','budget_usd'])
  integer(d.compute_budget.budgetMs,1)
  need(d.compute_budget.budgetMs <= b.max_budget_ms && d.compute_budget.budget_usd === 0,'budget')
  const floor = d.ebbi_epsilon_floor
  need(typeof floor === 'number' && floor >= 0.12 && floor <= 0.35,'exploration')
  const premises = d.conditional_paper_premises
  need(Array.isArray(premises) && premises.length <= 2 && new Set(premises).size === premises.length,'premises')
  premises.forEach(digest)
  const tags = canonical(d) === canonical(defaults) ? [] : ['CROSS-VERSION']
  if (premises.length) tags.push('ASSUMPTION-DIVERGENCE')
  const assumptions = premises.length ? sha(['df.conditional/1',b.assumption_profile_sha256,premises])
    : b.assumption_profile_sha256
  const verification = {...invariants, m6_contract_sha256:b.m6_contract_sha256,
    variance_floor:b.variance_floor}
  const body = {schema:'df.stamina/1', base:b, cohort_size:sizes[b.contract], dials:d, tags, verification,
    verification_sha256:sha(verification), assumption_profile_sha256:assumptions}
  return freeze({...body,profile_sha256:sha(body)})
}

export function verifyProfile(profile, expectedDigest) {
  digest(expectedDigest)
  const x = parse(canonical(profile))
  const rebuilt = makeProfile(x.base,x.dials)
  need(rebuilt.profile_sha256 === expectedDigest && canonical(rebuilt) === canonical(x),'stamina drift')
  return rebuilt
}

export function fixture() {
  return {contract:'PILOT-100-v1', cohort_sha256:sha('synthetic-cohort'),
    assumption_profile_sha256:sha('synthetic-parent'), m6_contract_sha256:sha('synthetic-lock'),
    variance_floor:0.01, max_budget_ms:10000}
}

export function demo() { return makeProfile(fixture()) }
