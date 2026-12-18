// Local host boundary. Packets are immutable capabilities, never bearer strings.
import { types } from 'node:util';
import { canonical, parse, sha } from '../../df-session/canonical.mjs';

const packets = new WeakMap();
const scores = new WeakMap();
const need = (ok, reason = 'shape') => { if (!ok) throw new TypeError('blind-' + reason); };
const unique = items => new Set(items).size === items.length;
const list = (items, min, max) => Array.isArray(items) && items.length >= min && items.length <= max;
const pin = x => typeof x === 'string' && /^[a-f0-9]{64}$/.test(x) && new Set(x).size > 1;
const token = (x, prefix) => typeof x === 'string' && x.startsWith(prefix + '_') &&
  /^[a-f0-9]{12}$/.test(x.slice(prefix.length + 1));

function shape(value, keys) {
  need(value && typeof value === 'object' && !Array.isArray(value) &&
    Object.keys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k)));
}

// Bound expansion before canonicalizing. Never read a getter or invoke a proxy.
function snapshot(input) {
  let left = 4096;
  function visit(value, depth) {
    need(--left >= 0 && depth <= 8, 'size');
    if (typeof value === 'string') need(value.length <= 128, 'size');
    if (value === null || typeof value !== 'object') return;
    need(!types.isProxy(value));
    const keys = Reflect.ownKeys(value);
    need(keys.length <= 129, 'size');
    for (const k of keys) {
      need(typeof k === 'string' && k.length <= 32);
      const d = Object.getOwnPropertyDescriptor(value, k);
      need(Object.hasOwn(d, 'value'));
      visit(d.value, depth + 1);
    }
  }
  visit(input, 0);
  return parse(canonical(input));
}

function lock(value) {
  if (value && typeof value === 'object') {
    for (const child of Object.values(value)) lock(child);
    Object.freeze(value);
  }
  return value;
}

// Reduced rationals throughout. Only the final energy may be negative.
function reduce(n, d) {
  let a = n < 0n ? -n : n, b = d;
  while (b) [a, b] = [b, a % b];
  return [n / a, d / a];
}
const display = ([n, d]) => n + '/' + d;
const plus = ([n, d], [p, q]) => reduce(n * q + p * d, d * q);
const sum = (...xs) => xs.reduce(plus, [0n, 1n]);
const product = (...xs) => xs.reduce(([n, d], [p, q]) => reduce(n * p, d * q), [1n, 1n]);
function rational(s) {
  need(typeof s === 'string' && /^(?:0|[1-9]\d{0,17})\/[1-9]\d{0,17}$/.test(s), 'fraction');
  const [n, d] = s.split('/').map(BigInt);
  need(display(reduce(n, d)) === s, 'fraction');
  return [n, d];
}
function unit(s) {
  const [n, d] = rational(s);
  need(n <= d, 'unit');
  return [n, d];
}
function positive(s) {
  const x = rational(s);
  need(x[0] > 0n, 'weight');
  return x;
}

const premises = ['assumption', 'foundation', 'axiom'];
const subjects = ['method', 'claim'];
const kinds = [...premises, ...subjects, 'control', 'idea', 'gap'];
const states = ['open', 'tested', 'refuted', 'conditional'];
const relations = ['requires', 'tests', 'supports', 'conflicts', 'maps'];

function inspect(input) {
  const ctx = snapshot(input);
  shape(ctx, ['policyHash', 'surface']);
  need(pin(ctx.policyHash), 'pin');
  const s = ctx.surface;
  shape(s, ['nodes', 'edges', 'target', 'parameters', 'neighbors']);
  const { nodes, edges, target, parameters, neighbors } = s;
  need(list(nodes, 1, 64) && list(edges, 0, 128) && list(parameters, 0, 64) &&
    list(neighbors, 0, 20), 'size');
  const byId = new Map();
  for (const n of nodes) {
    shape(n, ['id', 'kind', 'state']);
    need(token(n.id, 'OBJ') && kinds.includes(n.kind) && states.includes(n.state));
    need(!byId.has(n.id), 'collision');
    byId.set(n.id, n);
  }
  need(subjects.includes(byId.get(target)?.kind), 'target');
  need(parameters.every(p => token(p, 'CONST')) && unique(parameters), 'parameter');
  const requires = new Map(nodes.map(n => [n.id, []]));
  const tests = new Map(nodes.map(n => [n.id, []]));
  for (const e of edges) {
    shape(e, ['from', 'to', 'type']);
    need(byId.has(e.from) && byId.has(e.to) && e.from !== e.to && relations.includes(e.type), 'edge');
    if (e.type === 'requires') requires.get(e.from).push(e.to);
    if (e.type === 'tests') {
      const c = byId.get(e.from);
      need(c.kind === 'control', 'control');
      if (c.state === 'tested') tests.get(e.to).push(e.from);
    }
  }
  need(unique(edges.map(canonical)), 'duplicate');
  const handles = new Set(), sources = new Set();
  for (const row of neighbors) {
    shape(row, ['source', 'map', 'inverse', 'distance']);
    need(byId.has(row.source) && row.source !== target && !sources.has(row.source), 'neighbor');
    sources.add(row.source);
    unit(row.distance);
    for (const id of row.inverse === null ? [row.map] : [row.map, row.inverse]) {
      need(token(id, 'MAP') && !handles.has(id), 'collision');
      handles.add(id);
    }
  }

  const active = new Set(), done = new Set(), cycles = new Set();
  function visit(id) {
    if (active.has(id)) { cycles.add(id); return; }
    if (done.has(id)) return;
    active.add(id);
    for (const x of requires.get(id)) visit(x);
    active.delete(id);
    done.add(id);
  }
  for (const n of nodes) visit(n.id);
  const review = {
    cycles: [...cycles],
    missingTests: nodes.filter(n => subjects.includes(n.kind) && !tests.get(n.id).length).map(n => n.id),
    premises: nodes.filter(n => premises.includes(n.kind) && n.state !== 'tested').map(n => n.id),
    contradictions: edges.filter(e => e.type === 'conflicts').length +
      nodes.filter(n => n.state === 'refuted').length,
  };
  return { ctx, s, review, byId, requires, tests };
}

// A pair gets one unambiguous structural witness. Never pick the first path
// through an ambiguous pair or truncate competing paths before checking it.
function match({ s, byId, requires, review }) {
  const { target, neighbors, edges } = s;
  const witnesses = [];
  for (const row of neighbors) {
    const { source } = row;
    if (edges.some(e => (e.from === source && e.to === target) ||
      (e.from === target && e.to === source))) continue;
    const paths = [];
    if (byId.get(source).kind === 'control' && review.missingTests.includes(target)) {
      paths.push({ kind: 'control', via: null });
    }
    for (const via of requires.get(source)) {
      if (requires.get(via).includes(target)) paths.push({ kind: 'gap', via });
      if (requires.get(target).includes(via)) paths.push({ kind: 'bridge', via });
    }
    need(paths.length <= 1, 'ambiguous');
    if (paths.length) witnesses.push({ ...row, ...paths[0] });
  }
  return witnesses;
}

export function isBlindPacket(role, packet) {
  return packets.has(packet) && packets.get(packet) === role;
}

export function blindPacket(role, context, ticket = null) {
  const data = inspect(context);
  const { ctx, s, review } = data;
  const { target, nodes, edges, parameters } = s;
  let packet;
  if (role === 'A') {
    need(ticket === null);
    packet = { target, nodes, edges, parameters, review };
  } else if (role === 'B') {
    need(ticket === null && !review.cycles.length && !review.contradictions, 'reingest');
    packet = { target, nodes: nodes.map(({ id, kind }) => ({ id, kind })), witnesses: match(data) };
  } else {
    need(role === 'C', 'role');
    const record = scores.get(ticket);
    need(record && record.contextHash === sha(ctx), 'score');
    packet = { ...record.offer };
  }
  packets.set(packet, role);
  return lock(packet);
}

function bridge(packet, proposal) {
  shape(proposal, ['status', 'suggestions']);
  need(list(proposal.suggestions, 0, 1), 'suggestion');
  for (const b of proposal.suggestions) {
    shape(b, ['source', 'target', 'map', 'state', 'subtype', 'inverse', 'loss', 'mas', 'commutes']);
    const w = packet.witnesses.find(row => row.source === b.source && row.map === b.map);
    need(w && b.target === packet.target, 'witness');
    const [num, den] = unit(b.mas);
    need(5n * num >= 3n * den && b.commutes === true, 'alignment');
    const [loss, whole] = unit(b.loss);
    if (b.state === 1) {
      need(b.subtype === 'R3g' && b.inverse === null && loss > 0n && loss < whole, 'direction');
    } else {
      need(b.state === 2 && ['R3a', 'R3b', 'R3d'].includes(b.subtype) &&
        b.inverse !== null && b.inverse === w.inverse && (b.subtype !== 'R3a' || loss === 0n), 'inverse');
    }
  }
}

function trade(packet, proposal) {
  shape(proposal, ['status', 'trades']);
  need(list(proposal.trades, 0, 1), 'trade');
  for (const t of proposal.trades) {
    shape(t, ['source', 'target', 'defect', 'control', 'depth', 'swap']);
    need(['source', 'target', 'defect', 'control'].every(k => packet[k] === t[k]), 'trade');
    need(t.depth === 1 && list(t.swap, 1, 2) && unique(t.swap) &&
      ((t.swap.length === 1 && packet.premises.includes(t.swap[0])) ||
        t.swap.every(x => packet.parameters.includes(x))), 'swap');
  }
}

export function checkProposal(role, packet, input) {
  need(isBlindPacket(role, packet), 'packet');
  const p = snapshot(input);
  need(p?.status === 'UNTRUSTED_PROPOSAL', 'status');
  if (role === 'A') {
    shape(p, ['status', 'target', 'test', 'disposition']);
    need(p.target === packet.target && ['survives', 'collapses', 'unknown'].includes(p.test) &&
      ['pass', 'reingest', 'hold'].includes(p.disposition), 'audit');
    const r = packet.review;
    if (r.cycles.length || r.contradictions) need(p.disposition === 'reingest', 'reingest');
    if (p.disposition === 'pass') need(!r.missingTests.length && !r.premises.length &&
      p.test === 'survives', 'hold');
  } else if (role === 'B') bridge(packet, p);
  else trade(packet, p);
  return lock(p);
}

// Verify a finite anonymous commuting triangle over a common prerequisite.
// A constant leg cannot distinguish values, even if the set sizes agree.
function diagramCheck(diagram, state) {
  shape(diagram, ['sourceLeg', 'targetLeg', 'forward', 'backward']);
  const { sourceLeg: x, targetLeg: y, forward: f, backward: g } = diagram;
  const inside = (n, size) => Number.isInteger(n) && n >= 0 && n < size;
  for (const leg of [x, y]) {
    need(list(leg, 2, 64) && leg.every(i => inside(i, 64)) && new Set(leg).size > 1, 'trivial');
  }
  need(list(f, x.length, x.length) && f.every((j, i) => inside(j, y.length) && x[i] === y[j]), 'composition');
  if (state === 1) need(g === null, 'direction');
  else {
    need(list(g, y.length, y.length) && g.every((i, j) => inside(i, x.length) && f[i] === j) &&
      f.every((j, i) => g[j] === i), 'roundtrip');
  }
}

function calculate(p, witness) {
  need(list(p.u, 6, 6) && list(p.v, 6, 6), 'dimension');
  const u = p.u.map(unit), v = p.v.map(unit);
  const loss = unit(p.loss), distance = unit(witness.distance);
  const spec = p.formula;
  let C, F;
  if (spec?.version === 'report-v2') {
    shape(spec, ['version', 'matrix', 'alpha', 'beta', 'gamma', 'delta', 'provenanceCost']);
    const { matrix } = spec;
    need(list(matrix, 6, 6) && matrix.every(row => list(row, 6, 6)), 'dimension');
    C = sum(...matrix.flatMap((row, i) => row.map((s, j) => product(u[i], rational(s), v[j]))));
    F = sum(product(positive(spec.alpha), loss),
      product(positive(spec.beta), rational(spec.provenanceCost)),
      product(positive(spec.gamma), u[1]), product([-1n, 1n], positive(spec.delta), distance));
  } else {
    shape(spec, ['version', 'explanatoryDelta']);
    need(spec.version === 'wave-v2', 'formula');
    const demand = sum(product([2n, 1n], u[0]), product([1n, 2n], u[1]), product([3n, 2n], u[2]));
    C = product(demand, sum(...v.slice(3)));
    F = sum([1n, 1n], product([-1n, 1n], unit(spec.explanatoryDelta)),
      product([3n, 2n], loss), u[2], product([-2n, 1n], unit(p.mas), distance));
  }
  need(C[0] > 0n, 'no-match');
  return { profile: spec.version, complementarity: display(C), energy: display(F) };
}

export function scoreBridge(context, auditProposal, bridgeProposal, policy) {
  const { ctx, s, byId, requires, tests } = inspect(context);
  const a = checkProposal('A', blindPacket('A', ctx), auditProposal);
  need(a.disposition === 'pass', 'hold');
  const packet = blindPacket('B', ctx);
  const b = checkProposal('B', packet, bridgeProposal).suggestions[0];
  need(b, 'abstained');
  const w = packet.witnesses.find(row => row.map === b.map);
  need(w.kind === 'bridge' && byId.get(b.source).kind === byId.get(b.target).kind &&
    premises.includes(byId.get(w.via).kind), 'unsupported-witness');

  // This host policy must have been committed before proposals. No constants,
  // mechanism criteria, control authority or vector comes from a model response.
  const p = snapshot(policy);
  shape(p, ['surfaceHash', 'source', 'map', 'control', 'defect', 'independent', 'theorem',
    'tautologyVeto', 'subtype', 'mas', 'loss', 'diagram', 'u', 'v', 'formula']);
  need(sha(p) === ctx.policyHash && p.surfaceHash === sha(s), 'binding');
  need(['source', 'map', 'mas', 'loss', 'subtype'].every(k => p[k] === b[k]), 'mismatch');
  need(p.tautologyVeto === false && typeof p.theorem === 'boolean' &&
    (b.state !== 2 || p.theorem), 'veto');
  need(token(p.defect, 'INV') && p.independent === true && tests.get(s.target).includes(p.control) &&
    !tests.get(b.source).includes(p.control), 'control');
  diagramCheck(p.diagram, b.state);
  const value = calculate(p, w);
  const offer = {
    source: b.source, target: s.target, map: b.map, state: b.state, defect: p.defect, control: p.control,
    premises: requires.get(s.target).filter(id => premises.includes(byId.get(id).kind)),
    parameters: s.parameters,
  };
  const ticket = Object.freeze(Object.create(null));
  scores.set(ticket, lock({
    contextHash: sha(ctx), offer,
    comparison: sha([s, a, p.u, p.control, p.defect, p.diagram.targetLeg,
      value.profile==='wave-v2' ? value.profile :
      [value.profile, p.formula.matrix, p.formula.alpha, p.formula.beta, p.formula.gamma, p.formula.delta]]),
    receipt: { ...value, policyHash: ctx.policyHash, inputsHash: sha([ctx, a, b]) },
  }));
  return ticket;
}

// Host review only. A receipt, or its serialized copy, grants no role access.
export function scoreReceipt(ticket) {
  need(scores.has(ticket), 'score');
  return scores.get(ticket).receipt;
}

// Coordinator-only ordering. Return the original capabilities, never a reconstructed ticket.
export function rankBridges(tickets) {
  need(Array.isArray(tickets) && tickets.length>0 && tickets.length<=20, 'count');
  const candidates=Array.from(tickets,ticket=>({ticket,record:scores.get(ticket)}));
  const sources=new Set();
  for (const {record} of candidates) {
    need(record && record.comparison===candidates[0].record.comparison, 'scope');
    need(!sources.has(record.offer.source), 'duplicate');
    sources.add(record.offer.source);
  }
  const cmp=(x,y)=>{
    const [a,b]=x.split('/').map(BigInt), [c,d]=y.split('/').map(BigInt);
    return a*d===b*c ? 0 : a*d<c*b ? -1 : 1;
  };
  const order=(a,b)=>cmp(a.energy,b.energy) || cmp(b.complementarity,a.complementarity);
  candidates.sort((a,b)=>order(a.record.receipt,b.record.receipt));
  const groups=[];
  for (let i=0;i<candidates.length;i++) {
    if (i===0 || order(candidates[i-1].record.receipt,candidates[i].record.receipt)!==0) groups.push([]);
    groups.at(-1).push(candidates[i].ticket);
  }
  return Object.freeze(groups.map(group=>Object.freeze(group)));
}
