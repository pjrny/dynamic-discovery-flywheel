import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { shrink, epsilon, barrier, step, sprt, demo } from './v2-loo-eb-canary.mjs';

const h = text => createHash('sha256').update(text).digest('hex');
const scope = { run: h('run'), context: h('test'), stage: 'G0', lane: 'development' };
const verified = { scope, exposure: 'sealed', confounded: false, status: 'verified', controls: 'pass' };
const target = { scope, base: 0.4, id: 'a', cluster: 'a', family: 'f', group: 'g', twin: true };
const row = (id, family, group, value) => ({ ...verified, id, cluster: id, family, group,
  value, twin: false, source: h(id) });
const rows = [row('x', 'h', 'z', 0.8), row('y', 'i', 'g', 0.8), row('z', 'f', 'g', 0.8)];
const held = x => assert.equal(x.state, 'hold');

test('four disjoint tiers, leave entire cluster out, twins contribute one unit', () => {
  const x = shrink({ target, rows });
  assert.equal(x.tiers.length, 4);
  assert.equal(x.tiers[1], (3 * 0.4 + 0.4 * 0.8) / 3.4);
  assert.equal(x.units, 3);
  const twins = [0.6, 1].map((v, i) => ({ ...row('s' + i, 'f', 'g', v), twin: true, cluster: 's' }));
  const same = [target.id, 't'].map(k => ({ ...row(k, 'f', 'g', 0), twin: true, cluster: target.cluster }));
  assert.deepEqual(shrink({ target, rows: [...same, ...rows.slice(0, 2), ...twins] }), x);
  held(shrink({ target, rows: [twins[0]] }));
  held(shrink({ target, rows: same }));
});

test('negative transfer floor, zero variance and absent degrees of freedom', () => {
  const cells = [0, 0, 1, 1].map((v, i) => row('s' + i, v ? 'f' : 'b', 'g', v));
  assert.equal(shrink({ target, rows: cells }).gamma, 0.25);
  assert.equal(shrink({ target, rows: cells.map(r => ({ ...r, value: 0.5 })) }).gamma, 1);
  assert.equal(shrink({ target, rows }).tau2, null);
  const mild = shrink({ target, rows: cells.map(r => ({ ...r, value: r.value / 4 })) });
  assert.equal(mild.tau2, 1 / 32);
  assert.equal(mild.gamma, 0.12 ** 2 * 32);
});

test('confounded, stale, duplicate and exposed inputs stay held', () => {
  for (const bad of [{ exposure: 'open' }, { confounded: true }, { value: NaN }, { controls: 'fail' },
    { scope: { ...scope, stage: 'G1' } }, { source: rows[1].source }, { id: rows[1].id }]) {
    held(shrink({ target, rows: [{ ...rows[0], ...bad }, ...rows.slice(1)] }));
  }
});

test('anti-starvation bounds', () => {
  assert.equal(epsilon({ floor: 2, active: 4, parked: 3 }), 0.12);
  assert.equal(epsilon({ floor: 2, active: 1, parked: 4 }), 0.25);
  assert.equal(epsilon({ floor: 2, active: 0, parked: 0 }), 0.35);
  assert.throws(() => epsilon({ floor: -1, active: 0, parked: 2 }));
});

function graph() {
  const nodes = [['a', 'INTAKE', []], ['b', 'FAM', ['a']], ['c', 'MC', ['b']],
    ['d', 'WORK', ['b']], ['e', 'WORK', ['c']]].map(([id, kind, depends]) =>
    ({ id, kind, depends, scope, controls: 'pass', state: kind === 'WORK' ? 'pending' : 'passed',
      digest: h(id) }));
  const cache = ['b', 'c'].map((guard, i) => ({ scope, guard, tier: i + 1, text: guard }));
  return { scope, nodes, cache, waitedMs: 0 };
}

test('guard pipeline keeps independent work available across timeout', () => {
  const g = graph();
  assert.deepEqual(barrier(g).reusable, ['b', 'c']);
  g.nodes[2].state = 'pending';
  g.waitedMs = 34999;
  assert.deepEqual(barrier(g).tasks.map(t => t.state), ['ready', 'wait']);
  assert.deepEqual(barrier(g).reusable, ['b']);
  g.waitedMs++;
  assert.deepEqual(barrier(g).tasks.map(t => t.state), ['ready', 'hold']);
  g.nodes[2].state = 'passed';
  g.nodes[2].controls = 'fail';
  assert.deepEqual(barrier(g).tasks.map(t => t.state), ['ready', 'hold']);
});

test('no skeleton reuse on tampering, unsupported tier, stale stage or wrong edge', () => {
  for (const bad of [{ text: 'changed' }, { tier: 2 }, { scope: { ...scope, run: h('stale') } },
    { scope: { ...scope, stage: 'G1' } }]) {
    const g = graph();
    Object.assign(g.cache[0], bad);
    held(barrier(g));
  }
  const g = graph();
  g.nodes[1].depends = ['c'];
  held(barrier(g));
  g.nodes[1].depends = ['missing'];
  held(barrier(g));
});

test('exact null expectation before every outcome, including truncation', () => {
  for (let n = 1n; n < 2000n; n++) {
    const { violation, clean, denominator } = step(n, 100n);
    assert.equal((violation + 49n * clean) * 100n, 50n * n * denominator);
    assert.ok(violation <= 20n * denominator);
  }
  assert.throws(() => step(20n, 1n));
});

test('cross-loop continuation, deterministic override and first stop', () => {
  const context = { scope, deterministic: false, order: ['a', 'b', 'c'] };
  const events = context.order.map((id, i) => ({ ...verified, id, source: h(id),
    loop: i + 1, independent: true, violation: true }));
  const out = sprt({ context, events });
  assert.equal(out.state, 'stop');
  assert.equal(out.boosts, 1);
  assert.equal(out.checked, 2);
  assert.equal(out.remaining, 1);
  assert.equal(sprt({ context: { ...context, deterministic: true }, events }).checked, 1);
  held(sprt({ context, events: events.slice().reverse() }));
  events[1].source = events[0].source;
  held(sprt({ context, events }));
  assert.equal(demo().monitor, 'monitor');
  assert.equal(demo().activation, false);
});
