import test from 'node:test'
import assert from 'node:assert/strict'
import { generateKeyPairSync, sign } from 'node:crypto'
import { canonical, parse, sha } from '../../df-session/canonical.mjs'
import { createSyntheticRemoteTask, syntheticRemoteFixture, verifyRemoteReceipt } from '../engine/remote.mjs'

const manifest = sha('synthetic-test-context')
const at = 1_700_000_000_000
const keys = () => generateKeyPairSync('ed25519')
const read = bytes => parse(bytes.toString('utf8')).body
const wire = (body, key) => Buffer.from(canonical({
  body, signature: sign(null, Buffer.from(canonical(body)), key).toString('hex')
}))

// Test malformed but correctly signed messages without adding a general-purpose signer to the module.
function pair() {
  const issuer = keys(), worker = keys()
  const { task } = createSyntheticRemoteTask('hpc', manifest, issuer.privateKey, worker.publicKey, at)
  const body = read(task)
  return (taskEdit = {}, receiptEdit = {}, nowMs = at + 40) => {
    const request = { ...body, ...taskEdit }
    const taskId = sha(request)
    const claim = {
      schema: 'df.remote-receipt/1', taskId, manifestDigest: manifest,
      workerDigest: body.workerDigest, outputDigest: sha(['df.synthetic-output/1', 5]),
      controlsPassed: true, startedMs: at + 20, finishedMs: at + 30,
      measurements: { wallMs: 10, computeMs: 12, spendMicroUsd: 0 }, ...receiptEdit
    }
    return {
      task: wire(request, issuer.privateKey), receipt: wire(claim, worker.privateKey),
      trusted: { issuer: issuer.publicKey, worker: worker.publicKey, manifestDigest: manifest, taskId, nowMs }
    }
  }
}

function verify({ task, receipt, trusted }, seen = new Set()) {
  return verifyRemoteReceipt(task, receipt, trusted, seen)
}

function held(input, seen = new Set()) {
  const before = [...seen]
  assert.throws(() => verify(input, seen), /^Error: remote-held$/)
  assert.deepEqual([...seen], before)
}

test('portable canonical frames produce only a synthetic observation for each target', () => {
  for (const target of ['gpu', 'hpc']) {
    const sample = syntheticRemoteFixture(target, manifest)
    const { id, payload } = verify({ ...sample, task: Uint8Array.from(sample.task) })
    assert.equal(id, sha(read(sample.task)))
    assert.match(id, /^[0-9a-f]{64}$/)
    assert.equal(payload.schema, 'df.remote-verified/1')
    assert.equal(payload.manifestDigest, manifest)
    assert.equal(payload.target, target)
    assert.equal(payload.mode, 'synthetic-offline')
    assert.equal(payload.receiptDigest, sha(parse(sample.receipt.toString())))
    assert.deepEqual(payload.measurements, { wallMs: 10, computeMs: 12, spendMicroUsd: 0 })
    assert.ok(Object.isFrozen(payload) && Object.isFrozen(payload.measurements))
    assert.equal(payload.admission, false)
    assert.equal(payload.activation, false)
    assert.doesNotMatch(canonical(payload), /nonce|signature|publicKey|privateKey|score/)
  }
})

test('only distinct Ed25519 roles with anchored public keys can attest', () => {
  const x = syntheticRemoteFixture()
  const issuer = keys(), worker = keys(), other = generateKeyPairSync('ed448')
  for (const change of [
    { issuer: issuer.publicKey }, { worker: worker.publicKey }, { worker: x.trusted.issuer },
    { worker: worker.privateKey }, { issuer: other.publicKey }, { worker: undefined },
    { worker: null }, { issuer: x.trusted.worker, worker: x.trusted.issuer }
  ]) held({ ...x, trusted: { ...x.trusted, ...change } })
  for (const [a, b] of [
    [issuer.privateKey, issuer.publicKey], [issuer.privateKey, other.publicKey],
    [issuer.publicKey, worker.publicKey], [other.privateKey, worker.publicKey]
  ]) assert.throws(() => createSyntheticRemoteTask('gpu', manifest, a, b, at))
  assert.throws(() => syntheticRemoteFixture('shell', manifest))
  assert.throws(() => syntheticRemoteFixture('gpu', '0'.repeat(64)))
})

test('task, receipt and trusted context are inseparable', () => {
  const x = syntheticRemoteFixture()
  const y = syntheticRemoteFixture()
  held({ ...x, receipt: y.receipt })
  held({ ...x, task: y.task })
  held({ ...x, trusted: { ...x.trusted, manifestDigest: manifest } })
  held({ ...x, trusted: { ...x.trusted, taskId: y.trusted.taskId } })
  held({ ...x, trusted: { ...x.trusted, override: true } })
  held({ ...x, trusted: undefined })
  for (const field of ['task', 'receipt']) {
    const envelope = parse(x[field].toString())
    envelope.signature = '0'.repeat(128)
    held({ ...x, [field]: Buffer.from(canonical(envelope)) })
  }
})

test('a newly signed and readdressed task still must describe the fixed control', () => {
  const make = pair()
  verify(make())
  const alternate = sha('alternate')
  for (const change of [
    { inputDigest: alternate }, { controlsDigest: alternate }, { workerDigest: alternate },
    { issuerDigest: alternate }, { manifestDigest: alternate }, { mode: 'live' },
    { schema: 'df.remote-task/2' }, { target: 'other' }, { nonce: 'f'.repeat(32) },
    { expiresMs: at + 90_001 }, { issuedMs: -1, expiresMs: 89_999 },
    { limits: { wallMs: 30_001, computeMs: 60_000, spendMicroUsd: 0 } },
    { script: '' }, { input: [] }
  ]) held(make(change))
})

test('rejects stale digest, invalid controls and added fields even under a valid worker signature', () => {
  const make = pair()
  for (const change of [
    { taskId: sha(1) }, { manifestDigest: sha(2) }, { workerDigest: sha(3) },
    { outputDigest: sha(4) }, { controlsPassed: false }, { controlsPassed: 1 },
    { schema: 'df.remote-receipt/2' }, { data: [] }, { admission: true }
  ]) held(make({}, change))
})

test('byte limits and canonical UTF-8 apply before either frame is trusted', () => {
  const x = syntheticRemoteFixture()
  for (const field of ['task', 'receipt']) {
    const frame = x[field]
    const raw = frame.toString()
    for (const bytes of [
      Buffer.alloc(0), Buffer.alloc(2049), Buffer.from(raw + '\n'), Buffer.from(raw.slice(1)),
      Buffer.from('{"body":null,' + raw.slice(1)), Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), frame]),
      Buffer.concat([frame, Buffer.from([0xff])]), new Uint8Array(new SharedArrayBuffer(frame.length)),
      new DataView(frame.buffer), raw, JSON.parse(raw)
    ]) held({ ...x, [field]: bytes })
  }
})

test('time budget is inclusive at issuance and exclusive at expiry', () => {
  const make = pair()
  verify(make({}, { startedMs: at, finishedMs: at + 10 }, at + 10))
  verify(make({}, {}, at + 89_999))
  for (const t of [at + 29, at + 90_000, at + 30.1, -1, Infinity, null, String(at + 40)]) held(make({}, {}, t))
  for (const change of [
    { startedMs: at - 1, finishedMs: at + 9 }, { finishedMs: at + 20 },
    { startedMs: at + 30, finishedMs: at + 20 }, { startedMs: at + 20.5, finishedMs: at + 30.5 },
    { startedMs: String(at + 20) }, { finishedMs: at + 31 }
  ]) held(make({}, change))
})

test('finite exact units, aggregate compute, zero spend and wall cap are all enforced', () => {
  const make = pair()
  const base = { wallMs: 10, computeMs: 12, spendMicroUsd: 0 }
  for (const change of [
    { wallMs: 11 }, { wallMs: '10' }, { computeMs: 21 }, { computeMs: 1.2 },
    { computeMs: 0 }, { computeMs: false }, { spendMicroUsd: '0' },
    { spendMicroUsd: -1 }, { spendMicroUsd: 1 }, { other: null }
  ]) held(make({}, { measurements: { ...base, ...change } }))
  held(make({}, { measurements: null }))
  const edge = (wallMs, computeMs) => make({}, {
    startedMs: at, finishedMs: at + wallMs, measurements: { ...base, wallMs, computeMs }
  }, at + wallMs)
  verify(edge(30_000, 60_000))
  held(edge(30_001, 60_000))
  held(edge(30_000, 60_001))
})

test('failed checks cannot consume a task or replace the first valid observation', () => {
  const make = pair(), seen = new Set()
  held(make({}, { controlsPassed: false }), seen)
  const { id } = verify(make(), seen)
  assert.deepEqual([...seen], [id])
  held(make(), seen)
  held(make({}, { measurements: { wallMs: 10, computeMs: 18, spendMicroUsd: 0 } }), new Set([id]))
  assert.throws(() => verify(make(), null), /remote-held/)
  verify(syntheticRemoteFixture(), seen)
  assert.equal(seen.size, 2)
})

test('the journal record survives a restart with a later trusted verification time', () => {
  const x = syntheticRemoteFixture()
  const observation = verify(x)
  const later = { ...x.trusted, nowMs: x.trusted.nowMs + 1000 }
  assert.deepEqual(verify({ ...x, trusted: later }), observation)
  held({ ...x, trusted: later }, new Set([observation.id]))
})
