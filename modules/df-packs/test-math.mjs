import test from 'node:test';
import assert from 'node:assert/strict';
import { checkMath, mathSpec } from './math-controls.mjs';

const fail = x => assert.deepEqual(x, { positive: false, negative: false, status: 'CONTROL_FAIL' });

test('all twelve routing defaults, no inherited premises, mandatory hold', () => {
  const { families, assumptions, backprop } = mathSpec();
  assert.deepEqual(Object.keys(families).sort(),
    ['ALG', 'DESK', 'DP', 'ENUM', 'GRAPHON', 'OPT', 'OTHER', 'QEC', 'SDP', 'SIEVE', 'SIM', 'TDA']);
  assert.equal(families.DESK, 'desk_only');
  assert.equal(families.OTHER, 'desk_only');
  assert.equal(families.DP, 'exact_match');
  assert.equal(families.OPT, 'hybrid_bound_exact');
  assert.equal(families.SDP, 'statistic_bearing');
  assert.equal(assumptions.defaultPremise, null);
  for (const name of ['sieve-v1', 'exact-dual-v1']) {
    assert.equal(assumptions.profiles[name].parent, 'finite-v1');
  }
  assert.deepEqual(backprop.mandatory_holds, ['K3']);
  assert.equal(backprop.automatic, false);
  assert.equal(backprop.updateLedger, false);
  assert.deepEqual(Object.keys(backprop.references).sort(), ['K3', 'K4', 'M7', 'RT-2']);
  for (const r of Object.values(backprop.references)) {
    assert.equal(r.executable, false);
    assert.match(r.sha256, /^[a-f0-9]{64}$/);
    assert.match(r.path, /^(artifacts|methods)\/[a-zA-Z0-9-]+\.md$/);
  }
});

test('five known answers and five planted failures survive JSON serialization', () => {
  const { controls } = JSON.parse(JSON.stringify(mathSpec()));
  assert.deepEqual(Object.keys(controls).sort(), ['alg', 'enum', 'graphon', 'sdp', 'sieve']);
  for (const [name, data] of Object.entries(controls)) {
    assert.deepEqual(checkMath(name, data), { positive: true, negative: true, status: 'PASS' });
  }
});

test('both halves are pinned, even an equivalent fraction is a different fixture', () => {
  for (const [name, data] of Object.entries(mathSpec().controls)) {
    fail(checkMath(name, { ...data, positive: data.negative }));
    fail(checkMath(name, { ...data, negative: data.positive }));
    fail(checkMath(name, { positive: data.positive }));
    fail(checkMath(name, { ...data, unexpected: true }));
  }
  const { alg, graphon } = mathSpec().controls;
  alg.positive.total = [10, 12];
  fail(checkMath('alg', alg));
  graphon.floor = 1;
  fail(checkMath('graphon', graphon));
  assert.deepEqual(mathSpec().controls.alg.positive.total, [5, 6]);
});

test('closed-form two-block ratios bracket the declared screen', () => {
  const { graphon } = mathSpec().controls;
  assert.equal(graphon.floor, 1.0014);
  for (const [which, passes] of [['positive', true], ['negative', false]]) {
    const [[a,b],[c,d]] = graphon[which].blocksPercent;
    assert.ok(a === d && b === c);
    const ratio = 1 + ((a - b) / (a + b)) ** 4;
    assert.equal(ratio >= graphon.floor, passes);
    assert.ok(ratio > 1);
  }
});

test('unknown control names and malformed envelopes fail closed', () => {
  for (const unknown of ['constructor', '__proto__', 'K3', 'DESK', 'OTHER', '', null]) {
    fail(checkMath(unknown, mathSpec().controls.enum));
  }
  for (const input of [null, {}, [], undefined, { positive: NaN, negative: Infinity }]) {
    fail(checkMath('enum', input));
  }
});
