import {test} from 'node:test'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import * as paper from './paper-axiom-conditional.mjs'
import * as family from './family-foundation-backprop.mjs'

const pin = x => createHash('sha256').update(x).digest('hex')
const pins = Object.fromEntries(['parent','source','controls','method'].map(k => [k, pin(k)]))

for (const adapter of [paper, family]) {
  test(adapter.variant + ' pins, frozen branch and repeatability', () => {
    const task = adapter.fixture(pins)
    const pristine = structuredClone(task)
    const out = adapter.run(task)
    assert.deepEqual(out, adapter.demo(pins))
    assert.deepEqual(task, pristine)
    assert.equal(out.status, 'checked')
    assert.equal(out.tag, 'ASSUMPTION-DIVERGENCE')
    assert.equal(out.parent_assumption_profile_sha256, pins.parent)
    assert.notEqual(out.assumption_profile_sha256, pins.parent)
    assert.equal(out.q, null)
    assert.equal(out.activation, false)
    assert.equal(out.admitted, false)
    assert.ok(Object.isFrozen(out.assumptions))
    assert.ok(!Object.isFrozen(pins))
    assert.throws(() => { out.pins.parent = pin('alias') }, TypeError)
    const fork = adapter.demo({...pins, parent: out.assumption_profile_sha256})
    assert.notEqual(fork.assumption_profile_sha256, out.assumption_profile_sha256)
    assert.equal(fork.parent_assumption_profile_sha256, out.assumption_profile_sha256)
    const changed = adapter.demo({...pins, controls: pin('new')})
    assert.equal(changed.assumption_profile_sha256, out.assumption_profile_sha256)
    assert.notEqual(changed.input_sha256, out.input_sha256)
  })

  test(adapter.variant + ' input restrictions suppress hooks and extensions', () => {
    let called = false
    const t = adapter.fixture()
    for (const patch of [{pins: {}}, {pins: {...pins, source: '0'.repeat(64)}},
                          {schema: 'unsupported'}, {activation: true}, {controls: []},
                          {controls: Array(4)}, {controls: [{get x() { called = true }}]},
                          {controls: new Proxy({}, {ownKeys() { called = true }})}]) {
      assert.throws(() => adapter.run({...t, ...patch}), TypeError)
    }
    assert.equal(called, false)
  })
}

test('one or two conditional predicates. Counterexamples stay within finite scope', () => {
  const original = paper.fixture()
  const row = paper.run(original)
  assert.equal(row.perturbation_depth, 'conditional_paper')
  assert.equal(row.E5_conjectural, true)
  assert.equal(row.consequence, true)
  assert.equal(row.checked, 4)
  assert.equal(row.excluded, 1)
  original.consequence[2] = 9
  const refuted = paper.run(original)
  assert.equal(refuted.counterexample, 4)
  assert.equal(refuted.failures, 1)
  assert.equal(refuted.consequence, false)
  assert.equal(refuted.assumption_profile_sha256, row.assumption_profile_sha256)
  assert.notEqual(refuted.input_sha256, row.input_sha256)
  original.premises.pop()
  for (const c of original.controls) c.premises.pop()
  const single = paper.run(original)
  assert.notEqual(single.assumption_profile_sha256, row.assumption_profile_sha256)
  assert.equal(single.counterexample, 4)
  assert.equal(row.assumptions.premises.length, 2)
})

test('false controls and vacuous domains do not produce consequence readings', () => {
  const task = paper.fixture()
  assert.equal(paper.run({...task, domain: [-3, 7]}).reason, 'empty-scope')
  assert.equal(paper.run({...task, controls: task.controls.slice(1)}).reason, 'incomplete-controls')
  task.controls[0].consequence = false
  const result = paper.run(task)
  assert.equal(result.reason, 'control-failed')
  assert.equal(result.consequence, null)
  assert.equal(result.checked, 0)
})

test('rejects malformed predicates, coverage overlap, arithmetic overflow and deep trees', () => {
  const task = paper.fixture()
  const p = task.premises[0]
  let deep = 'x'
  for (let i = 0; i < 7; i++) deep = ['+', deep, 1]
  for (const patch of [{premises: []}, {premises: [p, p]}, {premises: [...task.premises, p]},
     {consequence: p}, {domain: [0]}, {domain: [2, 2]}, {domain: [1.5]}, {domain: [1_000_001]},
     {consequence: ['=', deep, 1]}, {consequence: ['=', ['exec', 'x', 2], 3]},
     {consequence: ['=', ['*', ['*', 1_000_000, 1_000_000], 1_000_000], 1]}]) {
    assert.throws(() => paper.run({...task, ...patch}), TypeError)
  }
})

test('finite congruence propagates through the parent term and synthesizes a simpler candidate', () => {
  const out = family.demo()
  assert.equal(out.perturbation_depth, 1)
  assert.equal(out.E5_conjectural, false)
  assert.deepEqual(out.m7.candidate, ['*', 'x', 2])
  assert.equal(out.m7.merges, 3)
  assert.equal(out.m7.probes, 4)
  assert.equal(out.m7.equivalent, true)
  const limited = family.run({...family.fixture(), grammar: ['add-zero']})
  assert.equal(limited.reason, 'unresolved-congruence')
  assert.equal(limited.m7.candidate, null)
})

test('a broken solved control stops before witnesses or equivalence', () => {
  const task = family.fixture()
  task.perturbation = {path: [2], from: 2, to: 3}
  const failed = family.run(task)
  assert.equal(failed.reason, 'perturbation-control')
  assert.equal(failed.index, 1)
  assert.equal(failed.observed, 6)
  assert.equal(failed.m7, null)
  task.controls[0].expected = -1
  assert.equal(family.run(task).reason, 'baseline-control')
})

test('first distinguishing witness stops the ladder', () => {
  const task = family.fixture()
  task.P_0 = ['+', 'x', 'x']
  task.perturbation = {path: [0], from: '+', to: '*'}
  const result = family.run(task)
  assert.equal(result.reason, 'counterexample')
  assert.equal(result.x, 1)
  assert.equal(result.observed, 1)
  assert.equal(result.m7, null)
  task.witness_ladder[0].expected = 9
  assert.equal(family.run(task).reason, 'invalid-witness')
})

test('equal finite vectors cannot certify inequivalent functions', () => {
  const task = family.fixture()
  task.P_0 = ['*', 1, ['*', 'x', ['*', ['-', 'x', 1], ['-', 'x', 2]]]]
  task.perturbation = {path: [1], from: 1, to: 2}
  task.controls[1].expected = 0
  task.witness_ladder = [{x: 1, expected: 0}]
  task.grammar = ['mul-one']
  const result = family.run(task)
  assert.equal(result.reason, 'unresolved-congruence')
  assert.equal(result.m7.equivalent, false)
  assert.equal(result.m7.probes, 3)
})

test('one typed change only. Invalid grammar, stale replacements and probe reuse fail', () => {
  const t = family.fixture()
  for (const change of [{path: [], from: 2, to: 3}, {path: [1], from: 'x', to: 2},
    {path: [2], from: 1, to: 3}, {path: [2], from: 2, to: 2},
    {path: [0], from: '*', to: 'other'}, {...t.perturbation, extra: 1}]) {
    assert.throws(() => family.run({...t, perturbation: change}), TypeError)
  }
  assert.throws(() => family.run({...t, grammar: ['custom']}), TypeError)
  assert.throws(() => family.run({...t, witness_ladder: [{x: 2, expected: 4}]}), TypeError)
})
