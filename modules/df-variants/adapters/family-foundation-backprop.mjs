// Finite counter-tests and evaluator-side equality saturation on existing subterms.
import {finite} from './paper-axiom-conditional.mjs'
const {need, copy, fields, list, unique, small, expression, value, syntheticPins, fork} = finite
export const variant = 'family-foundation-backprop'
const schema = 'df.foundation/1'
const rules = ['add-zero', 'sub-zero', 'mul-one', 'commute-add', 'commute-mul']

function perturb(original, change) {
  fields(change, ['path', 'from', 'to'])
  list(change.path, 1, 7)
  need(change.from !== change.to)
  const branch = copy(original)
  let cursor = branch
  for (const slot of change.path.slice(0, -1)) {
    need(Array.isArray(cursor) && (slot === 1 || slot === 2))
    cursor = cursor[slot]
  }
  const i = change.path.at(-1)
  need(Array.isArray(cursor) && [0, 1, 2].includes(i) && cursor[i] === change.from)
  if (i !== 0) {
    small(change.from)
    small(change.to)
  }
  cursor[i] = change.to
  expression(branch)
  return branch
}

// Congruence closure over at most 62 terms. Only listed identities can merge
// classes. A matching vector of observations is never itself a rewrite rule.
function saturate(a, b, grammar, probes) {
  const nodes = [], ids = new Map(), parent = []
  function add(t) {
    const key = JSON.stringify(t)
    if (ids.has(key)) return ids.get(key)
    const node = Array.isArray(t) ? {op: t[0], l: add(t[1]), r: add(t[2])} : {leaf: t}
    const id = nodes.length
    nodes.push(node)
    parent.push(id)
    ids.set(key, id)
    return id
  }
  const left = add(a), right = add(b)
  function find(i) {
    while (parent[i] !== i) i = parent[i]
    return i
  }
  let merges = 0
  function join(i, j) {
    const u = find(i), v = find(j)
    if (u === v) return
    parent[Math.max(u, v)] = Math.min(u, v)
    merges++
  }
  const is = (id, n) => ids.has(String(n)) && find(id) === find(ids.get(String(n)))
  let previous
  do {
    previous = merges
    const classes = new Map()
    for (const [i, t] of nodes.entries()) {
      if (!t.op) continue
      let l = find(t.l), r = find(t.r)
      if (t.op === '+' && grammar.includes('add-zero')) {
        if (is(r, 0)) join(i, l)
        if (is(l, 0)) join(i, r)
      }
      if (t.op === '-' && grammar.includes('sub-zero') && is(r, 0)) join(i, l)
      if (t.op === '*' && grammar.includes('mul-one')) {
        if (is(r, 1)) join(i, l)
        if (is(l, 1)) join(i, r)
      }
      const commute = (t.op === '+' && grammar.includes('commute-add')) ||
                      (t.op === '*' && grammar.includes('commute-mul'))
      if (commute && l > r) [l, r] = [r, l]
      const key = [t.op, l, r].join(':')
      if (classes.has(key)) join(i, classes.get(key))
      else classes.set(key, i)
    }
  } while (previous !== merges)

  // Children are interned before parents. The earliest representative always
  // references smaller indices, including when an identity folds a parent.
  function extract(id) {
    const t = nodes[find(id)]
    return t.op ? [t.op, extract(t.l), extract(t.r)] : t.leaf
  }
  const equivalent = find(left) === find(right)
  const candidate = equivalent ? extract(left) : null
  if (equivalent) {
    expression(candidate)
    need(probes.every(x => value(a, x) === value(b, x) && value(a, x) === value(candidate, x)))
  }
  return {nodes: nodes.length, merges, equivalent, candidate, probes: probes.length}
}

export function run(input) {
  const task = copy(input)
  fields(task, ['schema', 'pins', 'P_0', 'perturbation', 'controls', 'witness_ladder', 'grammar'])
  need(task.schema === schema)
  const {P_0, perturbation, controls, witness_ladder: ladder, grammar} = task
  expression(P_0)
  const changed = perturb(P_0, perturbation)
  list(controls, 2, 16)
  list(ladder, 1, 32)
  list(grammar, 1, rules.length)
  unique(grammar)
  need(grammar.every(rule => rules.includes(rule)))
  for (const c of controls) {
    fields(c, ['x', 'expected', 'negative'])
    small(c.x)
    need(Number.isSafeInteger(c.expected) && Number.isSafeInteger(c.negative) && c.expected !== c.negative)
  }
  for (const step of ladder) {
    fields(step, ['x', 'expected'])
    small(step.x)
    need(Number.isSafeInteger(step.expected))
  }
  const probes = [...controls, ...ladder].map(c => c.x)
  unique(probes)
  const finish = fork(task, variant, 1, {P_0, perturbation, changed})
  const stop = (reason, i, x, observed) => finish(reason, {index: i, x, observed, m7: null})
  for (const [i, c] of controls.entries()) {
    const observed = value(P_0, c.x)
    if (observed !== c.expected || observed === c.negative) return stop('baseline-control', i, c.x, observed)
  }
  for (const [i, c] of controls.entries()) {
    const observed = value(changed, c.x)
    if (observed !== c.expected || observed === c.negative) return stop('perturbation-control', i, c.x, observed)
  }
  for (const [i, w] of ladder.entries()) {
    const baseline = value(P_0, w.x)
    if (baseline !== w.expected) return stop('invalid-witness', i, w.x, baseline)
    const observed = value(changed, w.x)
    if (observed !== w.expected) return stop('counterexample', i, w.x, observed)
  }
  const m7 = saturate(P_0, changed, grammar, probes)
  return finish(m7.equivalent ? null : 'unresolved-congruence',
    {controls_checked: controls.length, witnesses_checked: ladder.length, m7})
}

export function fixture(pins = syntheticPins()) {
  return {schema, pins, P_0: ['*', ['+', 'x', 0], 2],
    perturbation: {path: [1, 0], from: '+', to: '-'},
    controls: [{x: 0, expected: 0, negative: 1}, {x: 2, expected: 4, negative: 5}],
    witness_ladder: [{x: 1, expected: 2}, {x: -3, expected: -6}],
    grammar: ['add-zero', 'sub-zero']}
}

export function demo(pins) {
  return run(fixture(pins))
}
