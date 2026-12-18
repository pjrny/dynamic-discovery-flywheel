import { test } from 'node:test'
import assert from 'node:assert/strict'
import { sha } from '../../df-kernel/engine/jcs.mjs'
import { fixture, review } from '../review.mjs'

// Tests manufacture new signed-off snapshots. Production callers must not derive pins this way.
function scenario(change) {
  const { input } = fixture(), { plan, release } = input
  change(release, plan)
  release.sample.planHash = sha(plan.paired)
  release.planHash = sha(plan)
  for (const event of release.arrivals) event.scope.context = release.planHash
  let previous = sha(['review-stages/1', release.planHash, sha(release.sample)])
  for (const step of release.stages) {
    step.previous = previous
    previous = sha(step)
  }
  return review(input, { plan: release.planHash, release: sha(release),
    proof: release.stages[4] ? sha(release.stages[4]) : null })
}

test('offline review returns an advisory receipt only, even with all six stages', () => {
  const {input, pins} = fixture()
  const before = sha(input)
  const r = review(input, pins)
  assert.equal(sha(input), before)
  assert.equal(r.state, 'review-only')
  assert.equal(r.synthetic, true)
  assert.equal(r.order.checked, 3)
  assert.equal(r.paired.allFive, true)
  assert.equal(r.escalation.checked, 6)
  assert.equal(r.escalation.replayMatched, true)
  for (const f of ['activation', 'admission', 'promotion', 'dispatch', 'freezeAuthority']) assert.equal(r[f], false)
  assert.equal(r.escalation.writeBack, false)
  assert.equal(r.escalation.formalExecution, false)
  // e-values [40,30,1]. k=1 misses the line but k=2 meets it exactly.
  assert.deepEqual(r.multiplicity.selected, input.plan.forks.slice(0, 2))
  assert.equal(r.multiplicity.sensitivityOnly, true)
})

test('independent pins reject replacement plans, stale samples, arbitrary extras and mismatched controls', () => {
  const {input,pins} = fixture()
  assert.throws(() => review(input, { ...pins, plan: pins.release }), /untrusted-input/)
  input.release.sample.rows[0].candidate.q = 1
  assert.throws(() => review(input, pins), /untrusted-input/)
  assert.throws(() => scenario(r => { r.details = 'extra' }), /shape/)
  assert.throws(() => scenario((_, p) => { p.original = 'old' }), /plan/)
  const r = scenario(r => { r.sample.rows[2].candidate.controls = 'failed' })
  assert.equal(r.paired.reason, 'unverified-pair')
  assert.equal(r.escalation.checked, 0)
  assert.equal(r.state, 'hold')
})

test('reversed delivery and identical retries retain the dispatch-order prefix digest', () => {
  const {input, pins} = fixture()
  const r = scenario(r => {
    r.arrivals.reverse()
    r.arrivals.push(structuredClone(r.arrivals[0]))
  })
  assert.equal(r.order.duplicates, 1)
  assert.equal(r.order.prefixDigest, sha(input.release.arrivals.reverse()))
  assert.equal(r.planDigest, pins.plan)
})

test('no read through a gap and no failed control treated as an observation', () => {
  const r = scenario(r => { r.arrivals.splice(1,1); r.arrivals[0].violation = true })
  assert.equal(r.order.state, 'hold')
  assert.equal(r.order.reason, 'missing-event')
  assert.equal(r.order.buffered, 1)
  assert.equal(r.order.missing, 1)
  assert.equal(r.order.checked, 1)
  assert.equal(r.paired.nativeThresholdMet, null)
  assert.equal(r.escalation.checked, 0)
  for (const bad of [{ controls: 'failed' }, { independent: false }, { exposure: 'open' }, { confounded: true }]) {
    const out = scenario(r => { Object.assign(r.arrivals[2], bad) })
    assert.equal(out.order.checked, 0)
    assert.equal(out.order.reason, 'ineligible-event')
  }
})

test('hard stop dominates a later gap, no suffix contributes to the prefix', () => {
  const r = scenario((r, p) => {
    p.deterministic = true
    r.arrivals[2].violation = true
    r.arrivals.shift()
  })
  assert.equal(r.order.reason, 'deterministic-violation')
  assert.equal(r.state, 'stop')
  assert.equal(r.order.checked, 1)
  assert.equal(r.order.buffered, 1)
  assert.equal(r.escalation.checked, 0)
})

test('dispatch identity, independence, order and retry content enforced', () => {
  assert.throws(() => scenario(r => { r.arrivals.push({ ...r.arrivals[2], violation: true }) }), /conflicting-retry/)
  assert.throws(() => scenario(r => { r.arrivals[0].source = r.arrivals[2].source }), /duplicate-source/)
  assert.throws(() => scenario(r => { r.arrivals[0].id = sha('extra') }), /dispatch-or-context/)
  assert.throws(() => scenario(r => { r.arrivals[0].scope.run = sha('extra') }), /dispatch-or-context/)
  const r = scenario(r => { r.arrivals[0].loop = 0 })
  assert.equal(r.order.checked, 2)
  assert.equal(r.order.state, 'hold')
})

test('no silent truncation, zero imputation, duplicate or substituted e-value', () => {
  const trial = scenario(r => { r.values.pop() })
  assert.deepEqual(trial.multiplicity, { sensitivityOnly: true, selected: [], missing: 1, proposals: null })
  assert.equal(trial.state, 'hold')
  assert.throws(() => scenario(r => { r.values[1] = r.values[0] }), /invalid-evidence/)
  assert.throws(() => scenario(r => { r.values[1].evidence = r.values[2].evidence }), /invalid-evidence/)
  assert.throws(() => scenario(r => { r.values[0].denominator = 0 }), /invalid-evidence/)
  assert.throws(() => scenario(r => { r.values[1].fork = sha('unplanned') }), /invalid-evidence/)
})

test('exact rational boundary and unselected candidate confer no authority', () => {
  const r = scenario(r => {
    r.values[1].numerator = 30 * 100000000000000 - 1
    r.values[1].denominator = 100000000000000
    r.values.reverse()
  })
  assert.deepEqual(r.multiplicity.selected, [])
  assert.equal(r.multiplicity.proposals[0].selected, false)
  assert.equal(r.state, 'review-only')
  assert.equal(r.promotion, false)
})

test('routine kernel reuse alone cannot pass direction 4', () => {
  const r = scenario(r => {
    const [x,y] = r.sample.rows
    y.bridge = null
    y.candidate.kernel = x.candidate.kernel
    y.reuseFrom = x.id
    r.edges[1].candidate = []
  })
  assert.equal(r.paired.nativeThresholdMet, true)
  assert.equal(r.paired.stricterDirections[3], false)
  assert.equal(r.state, 'hold')
})

test('a declared new edge already present in the parent gives no gain', () => {
  const r = scenario(r => { r.edges[1].fixed = r.edges[1].candidate })
  assert.equal(r.paired.stricterDirections[3], false)
  assert.throws(() => scenario(r => { r.edges[1].fixedRoot = r.edges[0].fixedRoot }), /edge-context/)
})

test('calibration must improve without a matched regression even after four native passes', () => {
  const r = scenario((r,p) => { p.paired.cases[0].forecasts.candidate = 8000 })
  assert.equal(r.paired.nativeThresholdMet, true)
  assert.equal(r.paired.stricterDirections[4], false)
  assert.equal(r.state, 'hold')
})

test('paired regressions in quality, coverage and margin are independently visible', () => {
  const r = scenario(r => {
    const y = r.sample.rows[1]
    y.candidate.q = 0
    y.fixed.topology = 1
    y.candidate.marginMilli = 501
  })
  assert.equal(r.paired.nativeThresholdMet, true)
  assert.deepEqual(r.paired.stricterDirections.slice(0,3), [false,false,false])
})

test('malformed path or broken chain cannot skip a stage', () => {
  const r = scenario(r => { r.stages.length = 2 })
  assert.equal(r.escalation.next, 'fidelity')
  assert.equal(r.escalation.reason, 'missing-stage')
  assert.throws(() => scenario(r => { r.stages.splice(2,1) }), /broken-stage-chain/)
  const {input,pins} = fixture()
  input.release.stages[2].previous = sha('wrong')
  assert.throws(() => review(input,{...pins, release:sha(input.release)}), /broken-stage-chain/)
})

test('reserve and zero-spend hard stops retain the checked prefix', () => {
  const x = scenario((r,p) => { p.reserveMs = 1 })
  assert.equal(x.escalation.checked, 1)
  assert.equal(x.escalation.reason, 'budget')
  const y = scenario(r => { r.stages[0].externalMicros = 1 })
  assert.equal(y.escalation.checked, 0)
  assert.equal(y.escalation.reason, 'budget')
})

test('orthogonal replay needs distinct lineage and a matching claim result', () => {
  const a = scenario((r,p) => { r.stages[1].data.lineage = p.lineage })
  const b = scenario(r => { r.stages[1].data.result = sha('other-result') })
  for (const out of [a,b]) {
    assert.equal(out.escalation.reason, 'independent-replay')
    assert.equal(out.escalation.replayMatched, false)
    assert.equal(out.escalation.checked, 1)
  }
})

test('fidelity, decomposition, proof and boundary each fail closed', () => {
  for (const [i, key, value, reason] of [
    [2,'human',false,'fidelity-or-prior-art'],
    [3,'ladder',[],'witness-or-reduction'],
    [4,'axioms',['unreviewed'],'unverified-proof'],
    [5,'activeCycle',true,'boundary-or-return']
  ]) {
    const out = scenario(r => { r.stages[i].data[key] = value })
    assert.equal(out.escalation.checked, i)
    assert.equal(out.escalation.reason, reason)
    assert.equal(out.state, 'hold')
  }
})

test('missing independent proof authority blocks receipt review', () => {
  const {input,pins} = fixture()
  const out = review(input,{...pins,proof:null})
  assert.equal(out.escalation.reason, 'external-proof-pin')
  assert.equal(out.escalation.checked, 4)
  assert.equal(out.escalation.formalExecution, false)
})
