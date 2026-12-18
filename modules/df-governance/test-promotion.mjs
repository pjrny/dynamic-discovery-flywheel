import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluate, evaluateDevelopment, fingerprint, fixture } from './engine/promotion-gate.mjs';

// Re-anchor synthetic mutations to exercise the semantic gates as well as the pins.
function audit(input) {
  input.planHash = input.sample.planHash = fingerprint(input.plan);
  input.sampleHash = fingerprint(input.sample);
  const result = evaluate(input);
  assert.deepEqual(JSON.parse(JSON.stringify(result)), result);
  assert.equal(result.activation, false);
  return result;
}
function held(input) {
  const out = audit(input);
  assert.equal(out.eligible_for_decision, false);
  assert.equal(out.state, 'hold');
}

test('deterministic positive example, all five checks, no activation or mutation', () => {
  const input = fixture(), copy = structuredClone(input);
  const out = evaluate(input);
  assert.deepEqual(input, copy);
  assert.deepEqual(out, evaluate(copy));
  assert.deepEqual(out.directions, [true, true, true, true, true]);
  assert.deepEqual(out.details.quality.ci95, [0.25, 0.25]);
  assert.equal(out.details.quality.p, 1 / 10001);
  assert.equal(out.details.calibration.candidate.bss, 0.64);
  assert.equal(out.eligible_for_decision, true);
  assert.equal(out.activation, false);
});

test('exactly four qualify for a decision, three remain held', () => {
  const x = fixture();
  x.sample.rows[1].bridge.masBps = 5999;
  const four = audit(x);
  assert.deepEqual(four.directions, [true, true, true, false, true]);
  assert.equal(four.eligible_for_decision, true);
  for (const r of x.sample.rows) r.candidate.marginMilli = 251;
  const three = audit(x);
  assert.equal(three.eligible_for_decision, false);
  assert.deepEqual(three.directions, [true, true, false, false, true]);
});

test('generated records exercise the separate released development contract', () => {
  const x = fixture();
  assert.equal(evaluateDevelopment(x, x.planHash, x.sampleHash).eligible_for_decision, false);
  x.plan.synthetic = false;
  x.planHash = x.sample.planHash = fingerprint(x.plan);
  x.sampleHash = fingerprint(x.sample);
  assert.equal(evaluateDevelopment(x, x.planHash, x.sampleHash).reason, 'release');
  x.sample.release = 'approved-development';
  x.sampleHash = fingerprint(x.sample);
  const { planHash, sampleHash } = x;
  assert.equal(evaluate(x).eligible_for_decision, false);
  assert.equal(evaluateDevelopment(x).reason, 'external-anchors');
  assert.equal(evaluateDevelopment(x, sampleHash, planHash).reason, 'external-anchors');
  const out = evaluateDevelopment(x, planHash, sampleHash);
  assert.equal(out.eligible_for_decision, true);
  assert.equal(out.synthetic, false);
  assert.equal(out.activation, false);
  x.sample.rows[0].candidate.q = 1;
  assert.equal(evaluateDevelopment(x, planHash, sampleHash).reason, 'stale-sample');
  x.sampleHash = fingerprint(x.sample);
  assert.equal(evaluateDevelopment(x, planHash, sampleHash).reason, 'external-anchors');
});

test('scope, chronology, tampering and activation are fail-closed', () => {
  const x = fixture();
  x.plan.context.stamina = fingerprint('other');
  assert.equal(evaluate(x).reason, 'stale-plan');
  const y = fixture();
  y.sample.rows[0].candidate.q = 0;
  assert.equal(evaluate(y).reason, 'stale-sample');
  for (const change of [{ synthetic: false }, { frozenAt: 2 }, { schema: 'other' }]) {
    const input = fixture();
    Object.assign(input.plan, change);
    held(input);
  }
  for (const change of [{ active_cycle: true }, { activation: true }, { observedAt: 3 },
    { exposure: 'tainted' }, { exposure: 'withdrawn' }, { holdout: 'replay' }, { independence: 'cooperative' },
    { confirmedFalseFlags: 1 }, { controls: 'fail' }]) {
    const input = fixture();
    Object.assign(input.sample, change);
    held(input);
  }
  assert.equal(evaluate(null).eligible_for_decision, false);
});

test('five exposure disclosures, distinct reviewers and external verification', () => {
  for (const field of Object.keys(fixture().sample.e7)) {
    const x = fixture();
    x.sample.e7[field] = 'unknown';
    held(x);
  }
  const x = fixture();
  x.sample.reviewers.pop();
  held(x);
  x.sample.reviewers.push(x.sample.reviewers[0]);
  held(x);
  const y = fixture();
  y.sample.check.actor = y.plan.proposer;
  held(y);
  y.plan.checker = y.plan.proposer;
  held(y);
});

test('empirical cluster weighting with a co-shadow pair and a repeated receipt', () => {
  const x = fixture();
  x.plan.cases[1].cluster = x.plan.cases[0].cluster;
  x.plan.cases[1].forecasts = null;
  x.sample.rows[1].outcome = null;
  x.sample.rows[1].candidate.q = 0;
  const out = audit(x);
  assert.equal(out.details.quality.clusters, 31);
  assert.equal(out.details.quality.mean, 30 * 0.25 / 31);
  x.sample.rows[1].candidate.root = x.sample.rows[0].candidate.root;
  held(x);
});

test('insufficient independent units, coverage, or climatology prevent selection', () => {
  const x = fixture();
  x.plan.cases.length = 29;
  x.sample.rows.length = 29;
  held(x);
  const y = fixture();
  y.sample.rows.forEach(r => { r.outcome = 0; });
  held(y);
  const z = fixture();
  z.sample.rows.pop();
  held(z);
  const w = fixture();
  for (let i = 1; i <= 3; i++) {
    w.plan.cases[i].cluster = w.plan.cases[0].cluster;
    w.plan.cases[i].forecasts = null;
    w.sample.rows[i].outcome = null;
  }
  held(w);
});

test('control, precision, completeness, and context defects never become a win', () => {
  for (const change of [{ context: fingerprint('other') }, { controls: 'failed' }, { verified: false },
    { seal: 'shared' }, { precisionBps: 9899 }, { marginMilli: null }, { q: 0.75 },
    { topology: 2, inverse: null }, { certificate: null }, { version: fingerprint('stale') }]) {
    const x = fixture();
    Object.assign(x.sample.rows[0].candidate, change);
    held(x);
  }
  const x = fixture();
  Object.assign(x.sample.rows[1].fixed, { complete: 'sieve', certificate: fingerprint('proof') });
  assert.equal(audit(x).directions[1], false);
});

test('zero shifts, worsening skill, topology, verified signals and reuse', () => {
  const x = fixture();
  for (const r of x.sample.rows) {
    r.candidate.q = r.fixed.q;
    r.candidate.marginMilli = r.fixed.marginMilli;
    r.outcome = 1 - r.outcome;
    r.bridge = null;
  }
  const [a,b] = x.sample.rows;
  Object.assign(a.candidate, { complete: 'sampled', certificate: null, topology: 1,
    signal: { class: 'directional', nontrivial: true, variancePass: true, proof: fingerprint('signal') } });
  b.reuseFrom = a.id;
  b.candidate.kernel = a.candidate.kernel;
  const out = audit(x);
  assert.deepEqual(out.directions, [false, true, true, true, false]);
  assert.equal(out.details.quality.p, 1);
  assert.ok(out.details.calibration.objective > out.details.calibration.fixed.loss);
  assert.equal(out.eligible_for_decision, false);
  b.candidate.kernel = fingerprint('mismatch');
  held(x);
});
