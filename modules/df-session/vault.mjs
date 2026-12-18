// Host-only operations. Never load a key or a mapping in a blind worker.
import {createCipheriv, createDecipheriv, randomBytes, randomInt} from 'node:crypto'
import {types} from 'node:util'

const SCHEMA = 'df.vault/1'
const ALGORITHM = 'A256GCM'
const BLIND = 'df.blind/1'
const LIMIT = 65_536
const REF_LIMIT = 128
const FIELDS = new Set(['case', 'method', 'premise', 'control', 'evaluator',
                        'artifact', 'scope', 'measurement'])

function check(condition) {
  if (!condition) throw new TypeError('Invalid vault input')
}

function record(value) {
  return value !== null && typeof value === 'object' && !types.isProxy(value)
    && [Object.prototype, null].includes(Object.getPrototypeOf(value))
}

function shape(value, keys) {
  check(record(value) && Reflect.ownKeys(value).length === keys.length)
  for (const key of keys) {
    const d = Object.getOwnPropertyDescriptor(value, key)
    check(d?.enumerable && Object.hasOwn(d, 'value'))
  }
}

// Accept JSON data without invoking serializers, accessors or proxy traps.
// Bound the walk before encoding even if the caller reuses nested objects.
function validate(root) {
  check(record(root))
  let nodes = 0
  let units = 0
  function text(s) {
    units += s.length
    check(units <= LIMIT && s.isWellFormed())
  }
  function visit(value, depth) {
    check(++nodes <= 8192 && depth <= 24)
    if (value === null || typeof value === 'boolean') return
    if (typeof value === 'string') return text(value)
    if (typeof value === 'number') {
      check(Number.isFinite(value) && !Object.is(value, -0))
      check(!Number.isInteger(value) || Number.isSafeInteger(value))
      return
    }
    check(typeof value === 'object' && !types.isProxy(value))
    const array = Array.isArray(value)
    if (array) {
      check(Object.getPrototypeOf(value) === Array.prototype && value.length <= 8192)
    } else check(record(value))
    const names = Reflect.ownKeys(value)
    if (array) check(names.length === value.length + 1)
    for (const key of names) {
      if (array && key === 'length') continue
      check(typeof key === 'string')
      if (array) {
        check(/^(0|[1-9][0-9]{0,3})$/.test(key) && Number(key) < value.length)
      } else {
        text(key)
        check(!['__proto__', 'constructor', 'prototype', 'toJSON'].includes(key))
      }
      const d = Object.getOwnPropertyDescriptor(value, key)
      check(d.enumerable && Object.hasOwn(d, 'value'))
      visit(d.value, depth + 1)
    }
  }
  visit(root, 0)
}

function aad(key, context, purpose) {
  check(!types.isProxy(key) && Buffer.isBuffer(key) && key.length === 32)
  check(!types.isSharedArrayBuffer(key.buffer))
  check(typeof context === 'string' && /^[a-f0-9]{64}$/.test(context))
  return Buffer.from([SCHEMA, ALGORITHM, purpose, context].join('\0'), 'ascii')
}

function decode(field, low, high) {
  check(typeof field === 'string' && field.length <= Math.ceil(high * 4 / 3))
  check(/^[A-Za-z0-9_-]+$/.test(field))
  const bytes = Buffer.from(field, 'base64url')
  check(bytes.length >= low && bytes.length <= high && bytes.toString('base64url') === field)
  return bytes
}

function encrypt(key, payload, context, purpose) {
  const binding = aad(key, context, purpose)
  validate(payload)
  const json = JSON.stringify(payload)
  check(Buffer.byteLength(json) <= LIMIT)
  const nonce = randomBytes(12)
  const cipher = createCipheriv('aes-256-gcm', key, nonce, {authTagLength: 16})
  cipher.setAAD(binding)
  const ciphertext = Buffer.concat([cipher.update(json, 'utf8'), cipher.final()])
  return JSON.stringify({
    schema: SCHEMA, alg: ALGORITHM, nonce: nonce.toString('base64url'),
    ciphertext: ciphertext.toString('base64url'), tag: cipher.getAuthTag().toString('base64url'),
  })
}

function decrypt(key, envelope, context, purpose) {
  const binding = aad(key, context, purpose)
  check(typeof envelope === 'string' && envelope.length <= 88_000)
  const e = JSON.parse(envelope)
  shape(e, ['schema', 'alg', 'nonce', 'ciphertext', 'tag'])
  check(e.schema === SCHEMA && e.alg === ALGORITHM)
  const nonce = decode(e.nonce, 12, 12)
  const ciphertext = decode(e.ciphertext, 2, LIMIT)
  const tag = decode(e.tag, 16, 16)
  // Exact framing excludes duplicate keys, reordered fields, whitespace and escapes.
  check(envelope === JSON.stringify({
    schema: SCHEMA, alg: ALGORITHM, nonce: e.nonce, ciphertext: e.ciphertext, tag: e.tag,
  }))
  const cipher = createDecipheriv('aes-256-gcm', key, nonce, {authTagLength: 16})
  cipher.setAAD(binding)
  cipher.setAuthTag(tag)
  const pending = cipher.update(ciphertext)
  try {
    check(cipher.final().length === 0)
    const json = new TextDecoder('utf-8', {fatal: true, ignoreBOM: true}).decode(pending)
    const result = JSON.parse(json)
    validate(result)
    check(JSON.stringify(result) === json)
    return result
  } finally {
    pending.fill(0)
  }
}

export function seal(key, payload, context) {
  return encrypt(key, payload, context, 'payload')
}

export function unseal(key, envelope, context) {
  try {
    return decrypt(key, envelope, context, 'payload')
  } catch {
    throw new Error('Vault verification failed')
  }
}

function referencesOk(references, mapped) {
  validate({references})
  check(Array.isArray(references) && references.length >= 1 && references.length <= REF_LIMIT)
  const ids = new Set()
  const handles = new Set()
  for (const ref of references) {
    shape(ref, mapped ? ['type', 'id', 'handle'] : ['type', 'id'])
    check(FIELDS.has(ref.type))
    check(typeof ref.id === 'string' && /^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/.test(ref.id))
    const identity = ref.type + '/' + ref.id
    check(!ids.has(identity))
    ids.add(identity)
    if (mapped) {
      check(typeof ref.handle === 'string' && /^[0-9a-f]{32}$/.test(ref.handle))
      check(!handles.has(ref.handle))
      handles.add(ref.handle)
    }
  }
}

export function handoff(key, references, context) {
  referencesOk(references, false)
  const rows = references.map(({type, id}) => ({type, id, handle: randomBytes(16).toString('hex')}))
  referencesOk(rows, true)
  for (let i = rows.length - 1; i > 0; --i) {
    const j = randomInt(i + 1)
    const tmp = rows[i]
    rows[i] = rows[j]
    rows[j] = tmp
  }
  const packet = {schema: BLIND, items: rows.map(({handle, type}) => ({handle, type}))}
  const envelope = encrypt(key, {rows}, context, 'handoff')
  return {packet, envelope}
}

export function openHandoff(key, packet, envelope, context) {
  try {
    validate(packet)
    shape(packet, ['schema', 'items'])
    check(packet.schema === BLIND && Array.isArray(packet.items) && packet.items.length <= REF_LIMIT)
    const mapping = decrypt(key, envelope, context, 'handoff')
    shape(mapping, ['rows'])
    referencesOk(mapping.rows, true)
    check(mapping.rows.length === packet.items.length)
    for (const [i, item] of packet.items.entries()) {
      shape(item, ['type', 'handle'])
      check(item.type === mapping.rows[i].type && item.handle === mapping.rows[i].handle)
    }
    return mapping.rows
  } catch {
    throw new Error('Vault verification failed')
  }
}
