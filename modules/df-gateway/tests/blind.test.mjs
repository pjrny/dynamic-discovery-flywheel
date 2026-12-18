import { test } from 'node:test';
import assert from 'node:assert/strict';
import { sha } from '../../df-session/canonical.mjs';
import { blindFixture } from '../engine/blind-fixture.mjs';
import {
  blindPacket, checkProposal, isBlindPacket, scoreBridge, scoreReceipt,
} from '../engine/blind.mjs';

const run = f => scoreBridge(f.context, f.auditProposal, f.bridgeProposal, f.policy);
const repin = f => {
  f.policy.surfaceHash = sha(f.context.surface);
  f.context.policyHash = sha(f.policy);
};
const offer = f => blindPacket('C', f.context, run(f));
const suggestion = f => f.bridgeProposal.suggestions[0];

test('generated report contract computes directed complementarity and signed energy exactly', () => {
  const f = blindFixture();
  const ticket = run(f);
  const r = scoreReceipt(ticket);
  // 1/2 × 2/3 + 1/3 × 1/2 + 1/4 × 1/3
  assert.equal(r.complementarity, '7/12');
  // 1/5 + 2/7 + 3/3 − 8/3
  assert.equal(r.energy, '-124/105');
  assert.equal(r.profile, 'report-v2');
  assert.equal(r.policyHash, f.context.policyHash);
  assert.deepEqual(r, scoreReceipt(run(blindFixture())));
  assert.ok(Object.isFrozen(r));
  assert.equal(JSON.stringify(ticket), '{}');
  assert.deepEqual(checkProposal('C', blindPacket('C', f.context, ticket), f.cProposal), f.cProposal);
  [f.policy.u, f.policy.v] = [f.policy.v, f.policy.u];
  repin(f);
  assert.throws(() => run(f), /no-match/);
});

test('wave profile has distinct coefficients, inputs and receipts', () => {
  const f = blindFixture();
  const first = scoreReceipt(run(f));
  f.policy.formula = { version: 'wave-v2', explanatoryDelta: '1/2' };
  repin(f);
  const second = scoreReceipt(run(f));
  // (1 + 1/6 + 3/8) × 3/2 and 1/2 + 3/10 + 1/4 − 4/5
  assert.equal(second.complementarity, '37/16');
  assert.equal(second.energy, '1/4');
  assert.notEqual(first.inputsHash, second.inputsHash);
  delete f.policy.formula.explanatoryDelta;
  repin(f);
  assert.throws(() => run(f));
});

test('C requires a local capability bound to the original topology and policy', () => {
  const f = blindFixture();
  const ticket = run(f);
  for (const fake of [null, undefined, {}, scoreReceipt(ticket), structuredClone(ticket), { verified: true }]) {
    assert.throws(() => blindPacket('C', f.context, fake), /score/);
    assert.throws(() => scoreReceipt(fake), /score/);
  }
  const changed = structuredClone(f.context);
  changed.surface.edges.reverse();
  assert.throws(() => blindPacket('C', changed, ticket), /score/);
  f.policy.formula.alpha = '3/1';
  assert.throws(() => run(f), /binding/);
  repin(f);
  assert.throws(() => blindPacket('C', f.context, ticket), /score/);
  f.context.surface.neighbors[0].distance = '1/3';
  assert.throws(() => run(f), /binding/);
});

test('role projections have disjoint inputs and no private scores or authority', () => {
  const f = blindFixture();
  const a = blindPacket('A', f.context, null);
  const b = blindPacket('B', f.context, null);
  const c = offer(f);
  assert.deepEqual(Object.keys(a).sort(), ['edges', 'nodes', 'parameters', 'review', 'target']);
  assert.deepEqual(Object.keys(b).sort(), ['nodes', 'target', 'witnesses']);
  assert.deepEqual(Object.keys(c).sort(),
    ['control', 'defect', 'map', 'parameters', 'premises', 'source', 'state', 'target']);
  assert.ok(!JSON.stringify(a).includes(f.policy.map));
  assert.ok(!JSON.stringify(b).includes('tested'));
  assert.equal(b.witnesses[0].distance, '2/3');
  for (const [role, packet] of [['A', a], ['B', b], ['C', c]]) {
    assert.ok(isBlindPacket(role, packet));
    assert.ok(!isBlindPacket(role, structuredClone(packet)));
    assert.doesNotMatch(JSON.stringify(packet), /Hash|energy|complementarity|veto|mas|loss|UNTRUSTED/i);
    assert.ok(!JSON.stringify(packet).includes(f.context.policyHash));
  }
  assert.throws(() => checkProposal('B', a, f.bridgeProposal), /packet/);
  assert.throws(() => { b.witnesses[0].source = b.target; });
  assert.throws(() => blindPacket('D', f.context), /role/);
});

test('closed surfaces reject free labels, malformed handles, extra keys and alias collisions', () => {
  for (const corrupt of [
    s => { s.nodes[0].title = 'extra'; },
    s => { s.nodes[1].kind = 'unexpected'; },
    s => { s.nodes[0].id = 'OBJ_1'; },
    s => { s.parameters[0] = 'CONST_000000000000\n'; },
    s => { s.parameters[0] = s.parameters[1]; },
    s => { s.nodes[0].id = s.target; },
    s => { s.edges[0].type = 'tests'; },
    s => { s.edges[1].to = s.target; },
    s => { s.edges.push(s.edges[1]); },
    s => { s.neighbors[0].inverse = s.neighbors[0].map; },
    s => { s.neighbors.push({ ...s.neighbors[0], map: 'MAP_123456789abc' }); },
    s => { s.neighbors = Array(21).fill(s.neighbors[0]); },
    s => { s.nodes = Array(65).fill(s.nodes[0]); },
    s => { s.edges = Array(129).fill(s.edges[0]); },
  ]) {
    const f = blindFixture();
    corrupt(f.context.surface);
    assert.throws(() => blindPacket('A', f.context));
    assert.throws(() => blindPacket('B', f.context));
  }
});

test('no getter, proxy or serialization hook runs during validation', () => {
  let touched = false;
  const trap = () => { touched = true; };
  const f = blindFixture();
  const a = blindPacket('A', f.context);
  Object.defineProperty(f.auditProposal, 'test', { get: trap });
  assert.throws(() => checkProposal('A', a, f.auditProposal));
  assert.throws(() => blindPacket('B', new Proxy(f.context, { ownKeys: trap })));
  f.context.surface.toJSON = trap;
  assert.throws(() => blindPacket('A', f.context));
  assert.equal(touched, false);
});

test('DFS cycles, conflicts and refutations preempt pass and suppress B', () => {
  for (const corrupt of [
    s => { s.edges.push({ from: s.edges[1].to, to: s.target, type: 'requires' }); },
    s => { s.edges.push({ from: s.nodes[0].id, to: s.target, type: 'conflicts' }); },
    s => { s.nodes[2].state = 'refuted'; },
  ]) {
    const f = blindFixture();
    corrupt(f.context.surface);
    repin(f);
    const a = blindPacket('A', f.context);
    assert.ok(a.review.cycles.length || a.review.contradictions);
    assert.throws(() => checkProposal('A', a, f.auditProposal), /reingest/);
    assert.throws(() => blindPacket('B', f.context), /reingest/);
    f.auditProposal.disposition = 'reingest';
    assert.deepEqual(checkProposal('A', a, f.auditProposal), f.auditProposal);
    assert.throws(() => run(f), /hold/);
  }
});

test('unresolved premises, missing controls or no clean rewrite keep C closed', () => {
  for (const corrupt of [
    f => { f.context.surface.nodes[2].state = 'conditional'; },
    f => { f.context.surface.nodes[3].state = 'open'; },
    f => { f.auditProposal.test = 'collapses'; },
    f => { f.auditProposal.test = 'unknown'; },
    f => { f.auditProposal.disposition = 'hold'; },
    f => { f.policy.tautologyVeto = true; },
    f => { f.policy.independent = false; },
    f => { f.policy.control = f.context.surface.nodes[4].id; },
    f => { f.context.surface.edges[3].from = f.policy.control; },
  ]) {
    const f = blindFixture();
    corrupt(f);
    repin(f);
    assert.throws(() => run(f));
  }
});

test('only one structural witness is admissible and competing paths are held', () => {
  const f = blindFixture();
  const s = f.context.surface;
  const byRole = () => blindPacket('B', f.context);
  f.bridgeProposal.suggestions.push(suggestion(f));
  assert.throws(() => checkProposal('B', byRole(), f.bridgeProposal), /suggestion/);
  f.bridgeProposal.suggestions.pop();
  s.edges.push({ from: f.policy.source, to: s.target, type: 'maps' });
  assert.equal(byRole().witnesses.length, 0);
  assert.throws(() => checkProposal('B', byRole(), f.bridgeProposal), /witness/);
  s.edges.pop();
  const via = 'OBJ_112233445566';
  s.nodes.push({ id: via, kind: 'axiom', state: 'tested' });
  s.edges.push(...[f.policy.source, s.target].map(from => ({ from, type: 'requires', to: via })));
  assert.throws(byRole, /ambiguous/);
});

test('gap and uncovered control suggestions stay separate from scored bridges', () => {
  const f = blindFixture();
  const s = f.context.surface;
  s.edges[1] = { from: s.edges[0].to, to: s.target, type: 'requires' };
  repin(f);
  assert.equal(blindPacket('B', f.context).witnesses[0].kind, 'gap');
  assert.throws(() => run(f), /unsupported-witness/);
  s.neighbors[0].source = s.nodes[3].id;
  s.edges.splice(2, 1);
  repin(f);
  assert.deepEqual(blindPacket('A', f.context).review.missingTests, [s.target]);
  assert.equal(blindPacket('B', f.context).witnesses[0].kind, 'control');
  assert.throws(() => run(f), /hold/);
});

test('explicit abstention and exact status apply across role calls', () => {
  const f = blindFixture();
  const c = offer(f);
  f.bridgeProposal.suggestions = [];
  f.cProposal.trades = [];
  const b = blindPacket('B', f.context);
  assert.deepEqual(checkProposal('B', b, f.bridgeProposal), f.bridgeProposal);
  assert.deepEqual(checkProposal('C', c, f.cProposal), f.cProposal);
  assert.throws(() => run(f), /abstained/);
  for (const [role, packet, p] of [['A', blindPacket('A', f.context), f.auditProposal],
    ['B', b, f.bridgeProposal], ['C', c, f.cProposal]]) {
    assert.throws(() => checkProposal(role, packet, { ...p, status: 'APPROVED' }), /status/);
    assert.throws(() => checkProposal(role, packet, { ...p, note: 'extra' }));
  }
});

test('alignment boundary is exact and a candidate cannot set its own score', () => {
  for (const change of [
    { mas: '59999999999999999/100000000000000000' }, { mas: '1/1' },
    { commutes: false }, { loss: '0/1' }, { loss: '1/1' },
    { subtype: 'R3a' }, { state: 0 }, { inverse: 'MAP_0123456789ab' },
    { energy: '-10/1' }, { source: 'OBJ_abcabcabcabc' },
  ]) {
    const f = blindFixture();
    Object.assign(suggestion(f), change);
    assert.throws(() => run(f));
  }
  const f = blindFixture();
  assert.equal(scoreReceipt(run(f)).profile, 'report-v2');
});

test('malformed, unreduced, missing or out-of-domain rational values fail closed', () => {
  for (const value of [
    0.6, null, NaN, '3', '1/0', '2/4', '01/2', '-1/3', '4/3', '1000000000000000000/1',
  ]) {
    const f = blindFixture();
    f.policy.v[3] = value;
    assert.throws(() => { repin(f); run(f); });
  }
  for (const corrupt of [
    p => { p.u.pop(); }, p => { p.formula.matrix.pop(); }, p => { p.formula.matrix[2].pop(); },
    p => { delete p.formula.provenanceCost; }, p => { p.formula.alpha = '0/1'; },
    p => { p.formula.version = 'other'; }, p => { p.formula.explanatoryDelta = '1/2'; },
  ]) {
    const f = blindFixture();
    corrupt(f.policy);
    repin(f);
    assert.throws(() => run(f));
  }
});

test('identical sizes, constant legs or failed composition cannot pass on a boolean', () => {
  for (const diagram of [
    { forward: [1, 1, 0] }, { forward: [1, 2, 0] }, { forward: [1, 0] },
    { sourceLeg: [0, 0, 0], targetLeg: [0, 0] },
    { sourceLeg: [1, 0], targetLeg: [0, 1], forward: [0, 1] },
  ]) {
    const f = blindFixture();
    Object.assign(f.policy.diagram, diagram);
    repin(f);
    assert.throws(() => run(f), /composition|trivial/);
  }
});

test('bidirectional suggestions need a typed inverse, theorem and two actual round trips', () => {
  const f = blindFixture();
  const inverse = 'MAP_1234567890ab';
  f.context.surface.neighbors[0].inverse = inverse;
  Object.assign(suggestion(f), { state: 2, subtype: 'R3a', loss: '0/1', inverse });
  Object.assign(f.policy, { subtype: 'R3a', loss: '0/1', theorem: true,
    diagram: { sourceLeg: [1, 0], targetLeg: [0, 1], forward: [1, 0], backward: [1, 0] } });
  repin(f);
  assert.equal(offer(f).state, 2);
  suggestion(f).inverse = null;
  assert.throws(() => run(f), /inverse/);
  suggestion(f).inverse = inverse;
  f.policy.theorem = false;
  repin(f);
  assert.throws(() => run(f), /veto/);
  f.policy.theorem = true;
  f.policy.diagram.backward = [0, 1];
  repin(f);
  assert.throws(() => run(f), /roundtrip/);
});

test('a trade can change one prerequisite or one to two parameters, never the gate', () => {
  const f = blindFixture();
  const c = offer(f);
  const [p, q] = c.parameters, [via] = c.premises;
  const check = change => checkProposal('C', c, {
    status: f.cProposal.status, trades: [{ ...f.cProposal.trades[0], ...change }],
  });
  for (const swap of [[via], [p], [p, q]]) assert.deepEqual(check({ swap }).trades[0].swap, swap);
  for (const swap of [[], [p, via], [p, p], [p, q, via], [c.source], [c.control]]) {
    assert.throws(() => check({ swap }));
  }
  for (const change of [{ depth: 2 }, { control: via }, { target: c.source }, { approved: true }]) {
    assert.throws(() => check(change));
  }
});
