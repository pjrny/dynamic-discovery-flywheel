// Offline measurement profile. No changes to policy, registries or ledgers.
import { createHash } from 'node:crypto';

const version = 'paired-development/1';
const e7 = ['direct', 'derivative', 'temporal', 'distributional', 'acquired'];
const dimensions = ['framework', 'governance', 'registry', 'taxonomy', 'rubric', 'stage',
  'budget', 'stamina', 'measurement', 'hardware', 'controls', 'runtime', 'rolePolicy'];
const conditions = ['statement', 'scope', 'method', 'assumptions', 'axioms', 'evaluator', 'coverage'];
const grades = [0, 0.25, 0.5, 0.8, 1];
const draws = 10000;
const sum = xs => xs.reduce((a, b) => a + b, 0);
const pin = x => typeof x === 'string' && /^[a-f0-9]{64}$/.test(x) && new Set(x).size > 1;
const count = x => Number.isSafeInteger(x) && x >= 0;
const bps = x => count(x) && x <= 10000;
const unique = xs => new Set(xs).size === xs.length;
function need(ok, reason = 'invalid-data') { if (!ok) throw new Error(reason); }
function exact(obj, keys) {
  need(obj && Object.getPrototypeOf(obj) === Object.prototype &&
    Object.keys(obj).length === keys.length && keys.every(k => Object.hasOwn(obj, k)));
}
function pins(obj, keys) { exact(obj, keys); need(Object.values(obj).every(pin), 'missing-pin'); }

export function fingerprint(value) {
  function text(x) {
    if (Array.isArray(x)) return '[' + x.map(text).join(',') + ']';
    if (x && typeof x === 'object') {
      return '{' + Object.keys(x).sort().map(k => JSON.stringify(k) + ':' + text(x[k])).join(',') + '}';
    }
    need(x === null || typeof x === 'boolean' || typeof x === 'string' && x.isWellFormed()
      || Number.isFinite(x) && (!Number.isInteger(x) || Number.isSafeInteger(x)));
    return JSON.stringify(x);
  }
  return createHash('sha256').update(text(value)).digest('hex');
}

// Deterministic bootstrap and cluster sign draws. Avoid modulo bias.
function stream(domain) {
  let block = Buffer.alloc(0), offset = 0, index = 0;
  return size => {
    for (;;) {
      if (offset >= block.length) {
        block = createHash('sha256').update(version + ':' + domain + ':' + index++).digest();
        offset = 0;
      }
      const x = block.readUInt32BE(offset);
      offset += 4;
      if (x < 2 ** 32 - (2 ** 32 % size)) return x % size;
    }
  };
}

function quality(groups) {
  const n = groups.length;
  const means = groups.map(g => sum(g) / (20 * g.length));
  // Integrate the midrank over independent uniform representatives from each
  // cluster. Zeros contribute no rank. All members share one permutation sign.
  const scores = groups.map((g, i) => sum(g.map(x => {
    if (x === 0) return 0;
    let rank = 1;
    for (const [j, other] of groups.entries()) if (j !== i) {
      rank += sum(other.map(y => !y ? 0 : Math.abs(y) < Math.abs(x) ? 1 :
        Math.abs(y) === Math.abs(x) ? 0.5 : 0)) / other.length;
    }
    return Math.sign(x) * rank;
  })) / g.length);
  const observed = Math.abs(sum(scores));
  const bootstrap = stream('resample'), sign = stream('flip'), samples = [];
  let extreme = 0;
  for (let r = 0; r < draws; r++) {
    let total = 0, statistic = 0;
    for (let j = 0; j < n; j++) {
      total += means[bootstrap(n)];
      statistic += sign(2) ? scores[j] : -scores[j];
    }
    samples.push(total / n);
    if (Math.abs(statistic) >= observed - 1e-9) extreme++;
  }
  samples.sort((a, b) => a - b);
  const ci95 = [samples[249], samples[9749]];
  const p = (extreme + 1) / (draws + 1), mean = sum(means) / n;
  return { clusters: n, draws, mean, ci95, p, pass: mean > 0 && ci95[0] > 0 && p < 0.05 };
}

function calibration(cases, key) {
  const bins = new Map(), n = cases.length;
  let hits = 0, squared = 0;
  for (const c of cases) {
    const f = c[key], y = c.outcome;
    const bin = bins.get(f) ?? { n: 0, hits: 0 };
    hits += y;
    squared += (f - y * 10000) ** 2;
    bin.n++;
    bin.hits += y;
    bins.set(f, bin);
  }
  const clim = hits * (n - hits) / n ** 2;
  need(n >= 30 && clim >= 0.015, 'insufficient-calibration');
  let rel = 0, correction = 0, singleton = false;
  for (const [f, cell] of bins) {
    const y = cell.hits / cell.n;
    rel += cell.n * (y - f / 10000) ** 2;
    if (cell.n === 1) singleton = true;
    else correction += cell.n * y * (1 - y) / (cell.n - 1);
  }
  const loss = squared / (n * 1e8);
  return { loss, clim, bss: 1 - loss / clim, rel_bc: singleton ? null : (rel - correction) / n };
}

function arm(a, expected, versionPin, roots) {
  exact(a, ['context', 'version', 'root', 'q', 'seal', 'controls', 'verified', 'complete',
    'certificate', 'topology', 'inverse', 'marginMilli', 'signal', 'kernel', 'precisionBps']);
  need(a.context === expected && a.version === versionPin, 'different-context');
  need(a.seal === 'sealed' && a.controls === 'pass' && a.verified === true, 'unverified-pair');
  need(pin(a.root) && !roots.has(a.root), 'duplicate-evidence');
  roots.add(a.root);
  need(grades.includes(a.q) && bps(a.precisionBps) && pin(a.kernel));
  need(['sampled', 'bound', 'sieve'].includes(a.complete) &&
    (a.complete === 'sampled' ? a.certificate === null : pin(a.certificate)), 'certificate');
  need([0, 1, 2].includes(a.topology) && (a.topology === 2 ? pin(a.inverse) : a.inverse === null), 'topology');
  need(a.marginMilli === null || (count(a.marginMilli) && a.marginMilli <= 1000000));
  if (a.signal !== null) {
    exact(a.signal, ['class', 'nontrivial', 'variancePass', 'proof']);
    need(['directional', 'flag', 'confirmed', 'orthogonal'].includes(a.signal.class)
      && a.signal.nontrivial === true && a.signal.variancePass === true && pin(a.signal.proof), 'signal');
  }
}

function assess(input, result, anchors) {
  exact(input, ['plan', 'planHash', 'sample', 'sampleHash']);
  const {plan, planHash, sample, sampleHash} = input;
  if (anchors) {
    need(pin(anchors.plan) && pin(anchors.sample) && planHash === anchors.plan
      && sampleHash === anchors.sample && anchors.plan !== anchors.sample, 'external-anchors');
    need(sample.release === 'approved-development', 'release');
  }
  exact(plan, ['schema', 'synthetic', 'frozenAt', 'context', 'fixed', 'candidate', 'cases',
    'proposer', 'reviewers', 'checker']);
  need(plan.schema === version && plan.synthetic === result.synthetic && count(plan.frozenAt), 'design');
  need(Array.isArray(plan.cases) && plan.cases.length >= 30 && plan.cases.length <= 600, 'sample-size');
  need(fingerprint(plan) === planHash, 'stale-plan');
  pins(plan.context, dimensions);
  need(pin(plan.fixed) && pin(plan.candidate) && plan.fixed !== plan.candidate, 'version');
  need(Array.isArray(plan.reviewers) && plan.reviewers.length >= 3 && plan.reviewers.length <= 32, 'reviewers');
  const actors = [plan.proposer, plan.checker, ...plan.reviewers];
  need(actors.every(pin) && unique(actors), 'actor-collision');
  exact(sample, ['planHash', 'observedAt', 'closedAt', 'active_cycle', 'exposure', 'e7',
    'controls', 'confirmedFalseFlags', 'holdout', 'independence', 'rows', 'reviewers', 'check',
    ...(anchors ? ['release'] : [])]);
  need(sample.planHash === planHash && sample.active_cycle === false && count(sample.observedAt)
    && count(sample.closedAt) && plan.frozenAt < sample.observedAt && sample.observedAt < sample.closedAt,
    'not-closed-or-late-design');
  result.active_cycle = false;
  need(sample.exposure === 'sealed' && sample.holdout === 'fresh'
    && sample.independence === 'attested', 'isolation');
  exact(sample.e7, e7);
  need(e7.every(k => sample.e7[k] === 'controlled'), 'exposure');
  need(sample.controls === 'pass' && sample.confirmedFalseFlags === 0, 'controls');
  need(Array.isArray(sample.rows) && sample.rows.length === plan.cases.length, 'coverage');
  need(fingerprint(sample) === sampleHash, 'stale-sample');
  need(Array.isArray(sample.reviewers) && unique(sample.reviewers) && sample.reviewers.length >= 3
    && sample.reviewers.every(r => plan.reviewers.includes(r)), 'reviewers');
  exact(sample.check, ['actor', 'kind', 'proof']);
  need(sample.check.actor === plan.checker && pin(sample.check.proof)
    && ['external-kernel', 'replicated', 'blind-replay'].includes(sample.check.kind), 'independent-check');

  const clusters = new Map(), cases = new Map(), roots = new Set(), calibrationRows = new Map();
  let upgrades = 0, downgrades = 0, elevations = 0, declines = 0, signals = 0, margins = 0;
  let bridges = 0, reuses = 0;
  for (const [i, spec] of plan.cases.entries()) {
    exact(spec, ['id', 'cluster', 'family', 'pins', 'forecasts']);
    pins(spec.pins, conditions);
    need(pin(spec.id) && pin(spec.cluster) && pin(spec.family) && !cases.has(spec.id), 'duplicate-case');
    const r = sample.rows[i];
    exact(r, ['id', 'fixed', 'candidate', 'outcome', 'bridge', 'reuseFrom']);
    need(r.id === spec.id, 'wrong-order');
    const match = fingerprint([plan.context, spec.id, spec.pins]);
    const a = r.fixed, b = r.candidate;
    arm(a, match, plan.fixed, roots);
    arm(b, match, plan.candidate, roots);
    need(b.precisionBps >= a.precisionBps, 'precision-loss');
    const group = clusters.get(spec.cluster) ?? [];
    group.push(Math.round(20 * b.q) - Math.round(20 * a.q));
    clusters.set(spec.cluster, group);
    if (spec.forecasts === null) need(r.outcome === null, 'extra-calibration');
    else {
      exact(spec.forecasts, ['fixed', 'candidate']);
      need(Object.values(spec.forecasts).every(bps) && [0, 1].includes(r.outcome)
        && !calibrationRows.has(spec.cluster), 'calibration');
      calibrationRows.set(spec.cluster, { ...spec.forecasts, outcome: r.outcome });
    }
    upgrades += Number(a.complete === 'sampled' && b.complete !== 'sampled');
    downgrades += Number(a.complete !== 'sampled' && b.complete === 'sampled');
    elevations += Number(b.topology === a.topology + 1);
    declines += Number(b.topology < a.topology);
    signals += Number(a.signal === null && b.signal !== null);
    need((a.marginMilli === null) === (b.marginMilli === null), 'incomparable-margin');
    margins += Number(a.marginMilli !== null && a.marginMilli - b.marginMilli >= 250);
    if (r.bridge !== null) {
      const edge = r.bridge;
      exact(edge, ['from', 'to', 'newEdge', 'commutes', 'masBps', 'proof']);
      need(pin(edge.from) && pin(edge.to) && edge.from !== edge.to && bps(edge.masBps)
        && pin(edge.proof) && typeof edge.newEdge === 'boolean' && typeof edge.commutes === 'boolean', 'bridge');
      bridges += Number(edge.newEdge && edge.commutes && edge.masBps >= 6000);
    }
    cases.set(spec.id, { spec, row: r, order: i });
  }
  for (const { spec, row, order } of cases.values()) if (row.reuseFrom !== null) {
    const source = cases.get(row.reuseFrom);
    need(source && source.order < order && source.spec.family !== spec.family &&
      source.row.candidate.kernel === row.candidate.kernel, 'unmatched-kernel');
    reuses += Number(row.candidate.q >= 0.25);
  }
  need(clusters.size >= 30 && calibrationRows.size === clusters.size, 'independent-support');
  const cal = [...calibrationRows.values()];
  const a = calibration(cal, 'fixed'), b = calibration(cal, 'candidate');
  const objective = b.loss + 2 * Math.max(0, b.loss - a.loss);
  const improved = b.bss > a.bss || (a.rel_bc !== null && b.rel_bc !== null && b.rel_bc < a.rel_bc - 1e-12);
  const q = quality([...clusters.values()]);
  const directions = [q.pass, (upgrades > 0 && downgrades === 0) || (elevations > 0 && declines === 0),
    signals + margins > 0, bridges + reuses > 0, improved && objective <= a.loss];
  const eligible = directions.filter(Boolean).length >= 4;
  Object.assign(result, { directions, controls_all_pass: true, e7_clean: true,
    reviewer_count: sample.reviewers.length, eligible_for_decision: eligible,
    state: eligible ? 'eligible-for-decision' : 'hold', reason: eligible ? 'threshold-met' : 'below-four',
    details: { quality: q, upgrades, downgrades, elevations, declines, signals, margins, bridges, reuses,
      calibration: { fixed: a, candidate: b, objective } } });
}

function decision(input, anchors) {
  const result = { directions: Array(5).fill(false), eligible_for_decision: false, activation: false,
    active_cycle: true, controls_all_pass: false, e7_clean: false, reviewer_count: 0,
    synthetic: !anchors, state: 'hold', reason: 'invalid-data', details: null };
  try { assess(input, result, anchors); }
  catch (error) { if (error?.constructor === Error) result.reason = error.message; }
  return result;
}

export function evaluate(input) {
  return decision(input, null);
}

export function evaluateDevelopment(input, expectedPlanHash, expectedSampleHash) {
  return decision(input, { plan: expectedPlanHash, sample: expectedSampleHash });
}

export function fixture() {
  const h = fingerprint, makePins = names => Object.fromEntries(names.map(k => [k, h(k)]));
  const plan = { schema: version, synthetic: true, frozenAt: 1, context: makePins(dimensions),
    fixed: h('fixed'), candidate: h('candidate'), cases: [], proposer: h('author'),
    reviewers: [h(1), h(2), h(3)], checker: h('checker') };
  for (let i = 0; i < 32; i++) {
    plan.cases.push({ id: h(['test', i]), cluster: h(['group', i]), family: h(['family', i % 2]),
      pins: makePins(conditions), forecasts: { fixed: 5000, candidate: i % 2 ? 7000 : 3000 } });
  }
  const planHash = h(plan);
  const rows = plan.cases.map((c, i) => {
    const fixed = { context: h([plan.context, c.id, c.pins]), version: plan.fixed, root: h(['left', i]),
      q: 0.25, seal: 'sealed', controls: 'pass', verified: true, complete: 'sampled',
      certificate: null, topology: 0, inverse: null, marginMilli: 500, signal: null,
      kernel: h(['kernel', i]), precisionBps: 9900 };
    const candidate = { ...fixed, version: plan.candidate, root: h(['right', i]),
      q: 0.5, marginMilli: 250 };
    if (i === 0) Object.assign(candidate, { complete: 'bound', certificate: h('test-bound') });
    return { id: c.id, fixed, candidate, outcome: i % 2, reuseFrom: null,
      bridge: i === 1 ? { from: h('x'), to: h('y'), newEdge: true, commutes: true,
        masBps: 6000, proof: h('test-bridge') } : null };
  });
  const sample = { planHash, observedAt: 2, closedAt: 3, active_cycle: false, exposure: 'sealed',
    e7: Object.fromEntries(e7.map(k => [k, 'controlled'])), controls: 'pass', confirmedFalseFlags: 0,
    holdout: 'fresh', independence: 'attested', rows, reviewers: [...plan.reviewers],
    check: { actor: plan.checker, kind: 'blind-replay', proof: h('test-check') } };
  return { plan, planHash, sample, sampleHash: h(sample) };
}
