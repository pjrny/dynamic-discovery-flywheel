// Development-only advisory policy. No evaluator, clock, dispatcher or persistent cache.
import { createHash } from 'node:crypto';

export const variant = 'v2-loo-eb-canary';
const digest = s => createHash('sha256').update(s, 'utf8').digest('hex');
const pin = x => typeof x === 'string' && /^[a-f0-9]{64}$/.test(x) && new Set(x).size > 1;
const id = x => typeof x === 'string' && /^[A-Za-z0-9_-]{1,64}$/.test(x);
const count = x => Number.isSafeInteger(x) && x >= 0;
const unit = x => Number.isFinite(x) && x >= 0 && x <= 1;
const need = (ok, reason = 'invalid-input') => { if (!ok) throw new RangeError(reason); };
const batch = xs => Array.isArray(xs) && xs.length <= 1024;
const sum = xs => xs.reduce((a, x) => a + x, 0);
function scopeOf(s) {
  need(pin(s.run) && pin(s.context) && ['G0', 'G1'].includes(s.stage)
    && s.lane === 'development' && Object.keys(s).length === 4, 'scope');
  return [s.run, s.context, s.stage].join(':');
}
function verified(x, scope, seen) {
  need(scopeOf(x.scope) === scope && x.exposure === 'sealed' && x.confounded === false
    && x.controls === 'pass' && x.status === 'verified', 'ineligible');
  need(pin(x.source) && !seen.has(x.source), 'dependency');
  seen.add(x.source);
}
function advice(fn) {
  try { return { ...fn(), activation: false }; }
  catch (e) { return { state: 'hold', reason: e instanceof RangeError ? e.message : 'invalid-input', activation: false }; }
}

export function epsilon({ floor, active, parked }) {
  need([floor, active, parked].every(count));
  return Math.min(0.35, Math.max(0.12, (floor - active) / Math.max(1, parked)));
}

// Unbalanced one-way random effects ANOVA over independent units.
function variance(cells) {
  const n = sum(cells.map(c => c.n)), k = cells.length;
  if (k < 2 || n <= k) return null;
  const mean = sum(cells.map(c => c.n * c.mean)) / n;
  const between = sum(cells.map(c => c.n * (c.mean - mean) ** 2)) / (k - 1);
  const within = sum(cells.map(c => sum(c.values.map(v => (v - c.mean) ** 2)))) / (n - k);
  return Math.max(0, (between - within) * (k - 1) / (n - sum(cells.map(c => c.n ** 2)) / n));
}

export function shrink({ target, rows }) {
  return advice(() => {
    const scope = scopeOf(target.scope), seen = new Set(), ids = new Set();
    const clusters = new Map(), families = new Map();
    need(unit(target.base) && batch(rows));
    for (const r of [target, ...rows]) {
      need([r.id, r.cluster, r.family, r.group].every(id) && typeof r.twin === 'boolean');
      need(!families.has(r.family) || families.get(r.family).group === r.group, 'family-conflict');
      if (!families.has(r.family)) families.set(r.family, { group: r.group, values: [] });
      if (r === target) continue;
      verified(r, scope, seen);
      need(!ids.has(r.id) && unit(r.value), 'duplicate-or-invalid');
      ids.add(r.id);
      if (r.id === target.id) need(r.cluster === target.cluster, 'cluster-conflict');
      if (r.cluster === target.cluster) continue; // Entire target cluster stays out.
      const block = clusters.get(r.cluster) ?? [];
      need(!block.length || (r.twin && block[0].twin && block[0].family === r.family), 'dependency');
      block.push(r);
      clusters.set(r.cluster, block);
    }
    for (const block of clusters.values()) {
      need(block.length === (block[0].twin ? 2 : 1), 'incomplete-or-oversized-cluster');
      families.get(block[0].family).values.push(sum(block.map(r => r.value)) / block.length);
    }
    const cells = [];
    for (const [family, { group, values }] of families) {
      const n = values.length;
      if (n) cells.push({ values, n, mean: sum(values) / n, weight: n / (n + 1.5),
        level: family === target.family ? 2 : group === target.group ? 1 : 0 });
    }
    need(cells.length, 'no-independent-support');
    const tau2 = variance(cells);
    const gamma = tau2 === null ? 0.25 : Math.max(0.25, Math.min(1, 0.12 ** 2 / tau2));
    let estimate = target.base;
    const tiers = [estimate];
    for (let level = 0; level < 3; level++) {
      const peers = cells.filter(c => c.level === level);
      estimate = (3 * estimate + sum(peers.map(c => c.mean * c.weight))) /
        (3 + sum(peers.map(c => c.weight)));
      tiers.push(estimate);
    }
    return { state: 'advisory', tiers, units: clusters.size, tau2, gamma,
      estimate: target.base + 0.30 * gamma * (estimate - target.base) };
  });
}

const parents = { INTAKE: [], FAM: ['INTAKE'], MC: ['FAM'], WORK: ['FAM', 'MC'] };
export function barrier({ scope, nodes, cache, waitedMs }) {
  return advice(() => {
    const key = scopeOf(scope), byId = new Map(), blobs = new Map(), results = new Map();
    need(count(waitedMs) && batch(nodes) && nodes.length && batch(cache));
    for (const n of nodes) {
      need(id(n.id) && !byId.has(n.id) && Object.hasOwn(parents, n.kind) && scopeOf(n.scope) === key);
      need(batch(n.depends) && new Set(n.depends).size === n.depends.length
        && (n.kind === 'INTAKE') === (n.depends.length === 0));
      need(['passed', 'failed', 'pending'].includes(n.state) && (n.kind !== 'WORK' || n.state === 'pending'));
      if (['FAM', 'MC'].includes(n.kind)) need(pin(n.digest), 'missing-skeleton-pin');
      byId.set(n.id, n);
    }
    for (const blob of cache) {
      const node = byId.get(blob.guard);
      need(node && ['FAM', 'MC'].includes(node.kind) && !blobs.has(blob.guard)
        && (node.kind === 'FAM' ? 1 : 2) === blob.tier && scopeOf(blob.scope) === key
        && typeof blob.text === 'string' && blob.text.length > 0 && blob.text.isWellFormed()
        && digest(blob.text) === node.digest, 'cache-mismatch');
      blobs.set(blob.guard, node.digest);
    }
    // Edges can only point back to an earlier stage, so cycles are impossible.
    for (const kind of Object.keys(parents)) {
      for (const n of nodes.filter(n => n.kind === kind)) {
        need(n.depends.every(k => parents[kind].includes(byId.get(k)?.kind)), 'invalid-edge');
        const states = n.depends.map(k => results.get(k));
        let state;
        if (states.includes('hold') || n.state === 'failed') state = 'hold';
        else if (states.includes('wait')) state = 'wait';
        else if (kind === 'WORK') state = 'ready';
        else if (n.state === 'pending') state = waitedMs >= 35000 ? 'hold' : 'wait';
        else state = n.controls === 'pass' && (kind === 'INTAKE' || blobs.has(n.id)) ? 'passed' : 'hold';
        need(n.state !== 'passed' || states.every(s => s === 'passed'), 'premature-pass');
        results.set(n.id, state);
      }
    }
    const tasks = nodes.filter(n => n.kind === 'WORK').map(n => ({ id: n.id, state: results.get(n.id) }));
    need(tasks.length, 'no-work');
    return { state: 'advisory', tasks, reusable: [...blobs.keys()].filter(k => results.get(k) === 'passed') };
  });
}

// Return exact next capital numerators over a common denominator. Under the null
// one part in 50 violates and 49 parts are clean. Verify both branches pre-event.
export function step(n, d) {
  need(typeof n === 'bigint' && typeof d === 'bigint' && n > 0n && d > 0n && n < 20n * d);
  const boosted = 15n * n > 40n * d;
  const denominator = 98n * d;
  const violation = boosted ? 20n * denominator : 735n * n;
  const clean = boosted ? 100n * n - 40n * d : 85n * n;
  need(violation + 49n * clean === 50n * 98n * n && clean > 0n, 'null-expectation');
  return { violation, clean, denominator, boosted };
}

export function sprt({ context, events }) {
  return advice(() => {
    const scope = scopeOf(context.scope), seen = new Set();
    need(batch(events) && events.length && batch(context.order) && events.length <= context.order.length
      && context.order.every(id) && new Set(context.order).size === context.order.length
      && typeof context.deterministic === 'boolean');
    let n = 1n, d = 1n, loop = 0, boosts = 0;
    for (const [i, e] of events.entries()) {
      verified(e, scope, seen);
      need(e.id === context.order[i] && count(e.loop) && e.loop >= loop
        && typeof e.violation === 'boolean' && e.independent === true, 'event-order-or-dependence');
      const next = step(n, d);
      n = e.violation ? next.violation : next.clean;
      d = next.denominator;
      loop = e.loop;
      boosts += Number(next.boosted);
      if (n >= 20n * d || (e.violation && context.deterministic)) {
        return { state: 'stop', reason: context.deterministic ? 'deterministic-violation' : 'upper-bound',
          checked: i + 1, remaining: events.length - i - 1, boosts };
      }
    }
    return { state: 'monitor', checked: events.length, boosts, capital: [String(n), String(d)] };
  });
}

export function demo() {
  const scope = { run: digest('trial'), context: digest('fixture'), stage: 'G0', lane: 'development' };
  const verified = { scope, controls: 'pass', status: 'verified', exposure: 'sealed', confounded: false };
  const target = { scope, id: 'a', cluster: 'a', family: 'a', group: 'x', twin: false, base: 0.5 };
  const rows = ['b', 'c', 'd', 'e'].map((k, i) => ({ ...target, ...verified, id: k, source: digest(k),
    cluster: k, family: i < 2 ? 'a' : 'b', value: i / 4 }));
  const events = rows.map((r, i) => ({ ...verified, source: r.source, id: r.id,
    independent: true, loop: i, violation: i === 0 }));
  const check = sprt({ context: { scope, deterministic: false, order: rows.map(r => r.id) }, events });
  return { variant, synthetic: true, activation: false, jobs: 0,
    estimate: shrink({ target, rows }).estimate, exploration: epsilon({ floor: 5, active: 4, parked: 4 }),
    monitor: check.state, checked: check.checked };
}
