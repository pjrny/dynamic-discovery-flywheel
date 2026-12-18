import assert from 'node:assert/strict'
import {createDecipheriv, randomBytes} from 'node:crypto'
import {test} from 'node:test'
import {handoff, openHandoff, seal, unseal} from './vault.mjs'

const key = randomBytes(32)
const ctx = randomBytes(32).toString('hex')
const bad = {message: 'Vault verification failed'}
const refs = Object.freeze([
  Object.freeze({type: 'case', id: 'toy-41'}),
  Object.freeze({type: 'method', id: 'toy-42'}),
  Object.freeze({type: 'premise', id: 'toy-43'}),
])

test('UTF-8 data round trip with fresh 96-bit nonces and 128-bit tags', () => {
  const data = {nested: [{text: 'α ∈ ℕ', values: [false, 0, 0.25, null]}, {}]}
  const a = seal(key, data, ctx)
  const b = seal(key, data, ctx)
  const outer = JSON.parse(a)
  assert.equal(typeof a, 'string')
  assert.deepEqual(Object.keys(outer), ['schema', 'alg', 'nonce', 'ciphertext', 'tag'])
  assert.equal(outer.schema, 'df.vault/1')
  assert.equal(outer.alg, 'A256GCM')
  assert.equal(Buffer.from(outer.nonce, 'base64url').length, 12)
  assert.equal(Buffer.from(outer.tag, 'base64url').length, 16)
  assert.notEqual(outer.nonce, JSON.parse(b).nonce)
  assert.ok(!a.includes(ctx) && !a.includes('nested'))
  assert.deepEqual(unseal(key, a, ctx), data)
  assert.deepEqual(unseal(key, b, ctx), data)
})

test('both wire formats decrypt with the documented framing outside the library', () => {
  function read(raw, purpose) {
    const parsed = JSON.parse(raw)
    const part = field => Buffer.from(parsed[field], 'base64url')
    const decoder = createDecipheriv('aes-256-gcm', key, part('nonce'), {authTagLength: 16})
    decoder.setAAD(Buffer.from(['df.vault/1', 'A256GCM', purpose, ctx].join('\0'), 'ascii'))
    decoder.setAuthTag(part('tag'))
    return JSON.parse(Buffer.concat([decoder.update(part('ciphertext')), decoder.final()]).toString('utf8'))
  }
  assert.deepEqual(read(seal(key, {x: 3}, ctx), 'payload'), {x: 3})
  const {packet, envelope} = handoff(key, refs, ctx)
  assert.deepEqual(read(envelope, 'handoff').rows, openHandoff(key, packet, envelope, ctx))
})

test('wrong key or wrong context fails without identifying the cause', () => {
  const a = seal(key, {}, ctx)
  assert.throws(() => unseal(randomBytes(32), a, ctx), bad)
  assert.throws(() => unseal(key, a, randomBytes(32).toString('hex')), bad)
  for (const invalid of [null, '', 'f'.repeat(63), 'F'.repeat(64), ctx + '\n', [ctx]]) {
    assert.throws(() => seal(key, {}, invalid), TypeError)
    assert.throws(() => unseal(key, a, invalid), bad)
  }
  for (const invalid of [null, randomBytes(31), randomBytes(33), new Uint8Array(32),
                         Buffer.from(new SharedArrayBuffer(32)), 'x'.repeat(32)]) {
    assert.throws(() => seal(invalid, {}, ctx), TypeError)
    assert.throws(() => unseal(invalid, a, ctx), bad)
  }
})

test('each authenticated component rejects a one-bit alteration', () => {
  const e = JSON.parse(seal(key, {example: 'synthetic'}, ctx))
  for (const field of ['ciphertext', 'tag', 'nonce']) {
    const bytes = Buffer.from(e[field], 'base64url')
    bytes[0] ^= 1
    const changed = JSON.stringify({...e, [field]: bytes.toString('base64url')})
    assert.throws(() => unseal(key, changed, ctx), bad)
  }
})

test('no extra fields, duplicate names, alternate encodings or malformed framing', () => {
  const a = seal(key, {a: 1}, ctx)
  const e = JSON.parse(a)
  const alias = e.tag.slice(0, -1) + ({A: 'B', Q: 'R', g: 'h', w: 'x'})[e.tag.at(-1)]
  assert.deepEqual(Buffer.from(alias, 'base64url'), Buffer.from(e.tag, 'base64url'))
  const invalid = [
    false, null, {}, 'null', '[]', ' '.repeat(88_001), a + '\n', a.slice(1),
    '{"schema":"df.vault/1",' + a.slice(1), JSON.stringify({tag: e.tag, ...e}),
    ...[{tag: alias}, {alg: 'unknown'}, {schema: 'unknown'}, {nonce: ''}, {tag: 'AA'},
        {nonce: e.nonce + '='}, {ciphertext: undefined}, {ciphertext: {}},
        {ciphertext: 'A'.repeat(87_383)}, {extra: 1}].map(change => JSON.stringify({...e, ...change})),
  ]
  for (const object of invalid) assert.throws(() => unseal(key, object, ctx), bad)
})

test('byte limit counts encoded bytes. Depth and visit count are bounded', () => {
  const exact = {x: 'a'.repeat(65_528)}
  assert.equal(Buffer.byteLength(JSON.stringify(exact)), 65_536)
  assert.deepEqual(unseal(key, seal(key, exact, ctx), ctx), exact)
  assert.throws(() => seal(key, {x: exact.x + 'b'}, ctx), TypeError)
  assert.throws(() => seal(key, {x: 'β'.repeat(33_000)}, ctx), TypeError)
  let deep = {}
  for (let n = 0; n < 25; n++) deep = {deep}
  assert.throws(() => seal(key, deep, ctx), TypeError)
  assert.throws(() => seal(key, {a: Array(8191).fill(0)}, ctx), TypeError)
})

test('rejects non-data values without running serializers, getters or proxy traps', () => {
  let invoked = false
  function trap() { invoked = true }
  const self = {}
  self.cycle = self
  for (const payload of [
    [], null, 'a', new Date(), new Map(), {a: -0}, {a: Infinity}, {a: NaN}, {a: 2 ** 53},
    {a: undefined}, {a: 2n}, {a: trap}, {a: [, 1]}, {a: '\udc00'}, self, {[Symbol()]: 1},
    JSON.parse('{"__proto__":1}'), {toJSON: trap}, {get x() { trap() }},
    new Proxy({}, {ownKeys: trap}), Object.defineProperty({}, 'hidden', {value: 1}),
  ]) assert.throws(() => seal(key, payload, ctx), TypeError)
  assert.equal(invoked, false)
})

test('only anonymous, local handles and permitted types cross the boundary', () => {
  const {packet, envelope} = handoff(key, refs, ctx)
  const again = handoff(key, refs, ctx)
  assert.deepEqual(Object.keys(packet), ['schema', 'items'])
  assert.equal(packet.schema, 'df.blind/1')
  assert.equal(packet.items.length, refs.length)
  const rows = openHandoff(key, JSON.parse(JSON.stringify(packet)), envelope, ctx)
  assert.deepEqual(rows.map(({handle, type}) => ({handle, type})), packet.items)
  assert.deepEqual(rows.map(({type, id}) => ({type, id})).sort((a, b) => a.id.localeCompare(b.id)), refs)
  for (const {id} of refs) assert.ok(!JSON.stringify(packet).includes(id))
  for (const item of packet.items) {
    assert.deepEqual(Object.keys(item), ['handle', 'type'])
    assert.match(item.handle, /^[0-9a-f]{32}$/)
    assert.ok(!again.packet.items.some(other => other.handle === item.handle))
  }
})

test('no cross-purpose substitutions, swapped envelopes or modified packets', () => {
  const {packet, envelope} = handoff(key, refs, ctx)
  const rows = openHandoff(key, packet, envelope, ctx)
  assert.throws(() => unseal(key, envelope, ctx), bad)
  assert.throws(() => openHandoff(key, packet, seal(key, {rows}, ctx), ctx), bad)
  assert.throws(() => openHandoff(key, packet, handoff(key, refs, ctx).envelope, ctx), bad)
  assert.throws(() => openHandoff(key, packet, envelope, randomBytes(32).toString('hex')), bad)
  assert.throws(() => openHandoff(randomBytes(32), packet, envelope, ctx), bad)
  for (const patch of [
    p => p.items.reverse(), p => p.items.pop(), p => p.items.push(p.items[0]),
    p => { p.items[1] = p.items[0] }, p => { p.items[0].type = 'measurement' },
    p => { p.items[0].label = 'extra' }, p => { p.history = [] }, p => { p.schema = 'old' },
  ]) {
    const changed = structuredClone(packet)
    patch(changed)
    assert.throws(() => openHandoff(key, changed, envelope, ctx), bad)
  }
})

test('rejects free-form references, repeated identifiers and accidental history', () => {
  for (const extra of [{history: []}, {label: 'x'}, {score: 0}, {outcome: true}, {id: ''},
                       {id: 'not canonical'}, {id: 'x'.repeat(129)}, {type: 'unknown'}]) {
    assert.throws(() => handoff(key, [{...refs[0], ...extra}], ctx), TypeError)
  }
  for (const malformed of [[], {}, [null], [refs[0], refs[0]], [{type: 'case'}]]) {
    assert.throws(() => handoff(key, malformed, ctx), TypeError)
  }
  const many = Array.from({length: 128}, (_, i) => ({
    type: ['case', 'method', 'control', 'evaluator', 'premise', 'artifact', 'scope', 'measurement'][i % 8],
    id: 'synthetic-' + i,
  }))
  const {packet, envelope} = handoff(key, many, ctx)
  assert.equal(openHandoff(key, packet, envelope, ctx).length, 128)
  assert.throws(() => handoff(key, [...many, refs[0]], ctx), TypeError)
})
