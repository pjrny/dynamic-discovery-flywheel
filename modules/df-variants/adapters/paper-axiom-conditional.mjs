// Finite integer expressions only. No expression parser, callbacks or file loading.
import {createHash} from 'node:crypto'
import {types} from 'node:util'

export const variant = 'paper-axiom-conditional'
const schema = 'df.paper-fork/1'

function need(condition) {
  if (!condition) throw new TypeError('Invalid finite fork data')
}

// Normalize the restricted data vocabulary without reading accessors or calling hooks.
function copy(input) {
  let count = 0
  function read(x, depth) {
    need(++count <= 4096 && depth <= 16)
    if (x === null || typeof x === 'boolean') return x
    if (typeof x === 'number') {
      need(Number.isSafeInteger(x) && !Object.is(x, -0))
      return x
    }
    if (typeof x === 'string') {
      need(x.length <= 128 && x.isWellFormed())
      return x
    }
    need(typeof x === 'object' && !types.isProxy(x))
    const get = k => {
      const d = Object.getOwnPropertyDescriptor(x, k)
      need(d?.enumerable && Object.hasOwn(d, 'value'))
      return read(d.value, depth + 1)
    }
    const keys = Reflect.ownKeys(x)
    if (Array.isArray(x)) {
      need(Object.getPrototypeOf(x) === Array.prototype && x.length <= 128 && keys.length === x.length + 1)
      return Array.from({length: x.length}, (_, i) => get(String(i)))
    }
    need([null, Object.prototype].includes(Object.getPrototypeOf(x)) && keys.length <= 32)
    need(keys.every(k => typeof k === 'string' && /^[a-zA-Z][a-zA-Z0-9_]{0,63}$/.test(k)))
    return Object.fromEntries(keys.sort().map(k => [k, get(k)]))
  }
  return read(input, 0)
}

function immutable(x) {
  if (x && typeof x === 'object') {
    for (const value of Object.values(x)) immutable(value)
    Object.freeze(x)
  }
  return x
}

function hash(data) {
  return createHash('sha256').update(JSON.stringify(copy(data))).digest('hex')
}

function fields(x, names) {
  need(x && typeof x === 'object' && !Array.isArray(x))
  need(Object.keys(x).length === names.length && names.every(k => Object.hasOwn(x, k)))
}

function list(x, low, high) {
  need(Array.isArray(x) && x.length >= low && x.length <= high)
}

function unique(xs) {
  need(new Set(xs).size === xs.length)
}

function small(n) {
  need(Number.isSafeInteger(n) && Math.abs(n) <= 1_000_000)
}

function expression(root) {
  let nodes = 0
  function visit(t, depth) {
    need(++nodes <= 31 && depth <= 6)
    if (t === 'x') return
    if (typeof t === 'number') return small(t)
    list(t, 3, 3)
    need(['+', '-', '*'].includes(t[0]))
    visit(t[1], depth + 1)
    visit(t[2], depth + 1)
  }
  visit(root, 0)
}

function value(t, x) {
  if (t === 'x') return x
  if (typeof t === 'number') return t
  const a = value(t[1], x), b = value(t[2], x)
  const result = t[0] === '+' ? a + b : t[0] === '-' ? a - b : a * b
  need(Number.isSafeInteger(result))
  return result || 0
}

function syntheticPins() {
  return Object.fromEntries(['parent', 'source', 'method', 'controls'].map(k => [k, hash(['fixture', k])]))
}

function fork(input, name, depth, assumptions) {
  const {pins} = input
  fields(pins, ['parent', 'source', 'method', 'controls'])
  for (const pin of Object.values(pins)) {
    need(typeof pin === 'string' && /^[a-f0-9]{64}$/.test(pin) && new Set(pin).size > 1)
  }
  const branch = {schema: input.schema, variant: name, perturbation_depth: depth,
    parent_assumption_profile_sha256: pins.parent, source_sha256: pins.source,
    E5_conjectural: depth === 'conditional_paper', assumptions}
  const base = {...branch, pins, assumption_profile_sha256: hash(branch), input_sha256: hash(input),
    tag: 'ASSUMPTION-DIVERGENCE', activation: false, admitted: false, q: null}
  return (reason, output) => immutable({...base, status: reason === null ? 'checked' : 'hold', reason, ...output})
}

// Shared internally by the companion foundation policy.
export const finite = Object.freeze({need, copy, fields, list, unique, small, expression,
  value, syntheticPins, fork})

function predicate(p) {
  list(p, 3, 3)
  need(['=', '<', '<='].includes(p[0]))
  expression(p[1])
  expression(p[2])
}

function test(p, x) {
  const a = value(p[1], x), b = value(p[2], x)
  return p[0] === '=' ? a === b : p[0] === '<' ? a < b : a <= b
}

export function run(input) {
  const task = copy(input)
  fields(task, ['schema', 'pins', 'premises', 'consequence', 'controls', 'domain'])
  need(task.schema === schema)
  const {premises, consequence, controls, domain} = task
  list(premises, 1, 2)
  premises.forEach(predicate)
  unique(premises.map(hash))
  predicate(consequence)
  need(!premises.some(p => hash(p) === hash(consequence)))
  list(controls, 2, 16)
  list(domain, 1, 128)
  domain.forEach(small)
  for (const c of controls) {
    fields(c, ['x', 'premises', 'consequence'])
    small(c.x)
    list(c.premises, premises.length, premises.length)
    need([...c.premises, c.consequence].every(b => typeof b === 'boolean'))
  }
  unique([...controls.map(c => c.x), ...domain])
  const finish = fork(task, variant, 'conditional_paper', {premises})
  const hold = reason => finish(reason, {checked: 0, consequence: null, counterexample: null})
  if (!controls.some(c => c.premises.every(Boolean)) ||
      premises.some((_, i) => !controls.some(c => !c.premises[i])) ||
      new Set(controls.map(c => c.consequence)).size < 2) return hold('incomplete-controls')
  for (const c of controls) {
    if (!premises.every((p, i) => test(p, c.x) === c.premises[i]) ||
        test(consequence, c.x) !== c.consequence) return hold('control-failed')
  }
  const eligible = domain.filter(x => premises.every(p => test(p, x)))
  if (!eligible.length) return hold('empty-scope')
  const failures = eligible.filter(x => !test(consequence, x))
  return finish(null, {checked: eligible.length, excluded: domain.length - eligible.length,
    consequence: failures.length === 0, counterexample: failures[0] ?? null, failures: failures.length})
}

export function fixture(pins = syntheticPins()) {
  return {schema, pins, premises: [['<=', 0, 'x'], ['<', 'x', 5]],
    consequence: ['<=', ['*', 'x', 'x'], 16], domain: [-2, 1, 2, 3, 4],
    controls: [
      {x: -1, premises: [false, true], consequence: true},
      {x: 0, premises: [true, true], consequence: true},
      {x: 5, premises: [true, false], consequence: false},
    ]}
}

export function demo(pins) {
  return run(fixture(pins))
}
