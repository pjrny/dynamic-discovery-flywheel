// Offline protocol stub. Only the fixed synthetic control is representable.
import { createHash, createPublicKey, generateKeyPairSync, KeyObject, randomBytes, sign, verify } from 'node:crypto'
import { types } from 'node:util'
import { canonical, parse, sha } from '../../df-session/canonical.mjs'

const fixture = Object.freeze({
  inputDigest: sha(['df.synthetic-input/1', 2, 3]),
  controlsDigest: sha(['df.synthetic-control/1', 'sum', 'exact-integer']),
  outputDigest: sha(['df.synthetic-output/1', 5])
})
const limits = Object.freeze({ wallMs: 30_000, computeMs: 60_000, spendMicroUsd: 0 })
const ttl = 90_000
const maxTime = 8_640_000_000_000_000
const need = ok => { if (!ok) throw new Error('remote-held') }
const time = n => need(Number.isSafeInteger(n) && n > 0 && n <= maxTime)
const digest = s => need(typeof s === 'string' && /^[a-f0-9]{64}$/.test(s) && new Set(s).size > 1)

function exact(value, keys) {
  need(value && Object.getPrototypeOf(value) === Object.prototype &&
    Reflect.ownKeys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k)))
}

function fingerprint(publicKey) {
  need(publicKey instanceof KeyObject && publicKey.type === 'public' && publicKey.asymmetricKeyType === 'ed25519')
  return createHash('sha256').update(publicKey.export({ type: 'spki', format: 'der' })).digest('hex')
}

function frame(body, privateKey) {
  const signature = sign(null, Buffer.from(canonical(body)), privateKey).toString('hex')
  return Buffer.from(canonical({ body, signature }))
}

function open(bytes, key) {
  need(types.isUint8Array(bytes) && bytes.byteLength > 0 && bytes.byteLength <= 2048 &&
    !types.isSharedArrayBuffer(bytes.buffer))
  // Preserve a BOM so the strict parser rejects it along with duplicate keys and whitespace.
  const text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes)
  const envelope = parse(text)
  exact(envelope, ['body', 'signature'])
  const { body, signature } = envelope
  need(typeof signature === 'string' && /^[0-9a-f]{128}$/.test(signature))
  need(verify(null, Buffer.from(canonical(body)), key, Buffer.from(signature, 'hex')))
  return envelope
}

function taskBody(target, manifestDigest, issuerDigest, workerDigest, nonce, issuedMs) {
  need(target === 'gpu' || target === 'hpc')
  digest(manifestDigest)
  need(issuerDigest !== workerDigest)
  need(typeof nonce === 'string' && /^[a-f0-9]{32}$/.test(nonce) && new Set(nonce).size > 1)
  time(issuedMs)
  time(issuedMs + ttl)
  return {
    schema: 'df.remote-task/1', mode: 'synthetic-offline', target, manifestDigest,
    issuerDigest, workerDigest, nonce, issuedMs, expiresMs: issuedMs + ttl, limits,
    inputDigest: fixture.inputDigest, controlsDigest: fixture.controlsDigest
  }
}

// No arbitrary inputs, task names, commands, endpoints or environment fields.
export function createSyntheticRemoteTask(target, manifestDigest, issuerPrivate, worker, issuedMs) {
  need(issuerPrivate instanceof KeyObject && issuerPrivate.type === 'private' &&
    issuerPrivate.asymmetricKeyType === 'ed25519')
  const issuer = createPublicKey(issuerPrivate)
  const body = taskBody(target, manifestDigest, fingerprint(issuer), fingerprint(worker),
    randomBytes(16).toString('hex'), issuedMs)
  return { id: sha(body), task: frame(body, issuerPrivate) }
}

function checkMeasurements(receipt, task, nowMs) {
  const { startedMs, finishedMs, measurements } = receipt
  time(nowMs)
  time(startedMs)
  time(finishedMs)
  need(task.issuedMs <= startedMs && startedMs < finishedMs && finishedMs <= nowMs && nowMs < task.expiresMs)
  exact(measurements, Object.keys(limits))
  const { wallMs, computeMs, spendMicroUsd } = measurements
  need(wallMs === finishedMs - startedMs && wallMs <= limits.wallMs)
  need(Number.isSafeInteger(computeMs) && computeMs > 0 &&
    computeMs <= Math.min(2 * wallMs, limits.computeMs) && spendMicroUsd === 0)
}

export function verifyRemoteReceipt(taskBytes, receiptBytes, trusted, seen) {
  try {
    exact(trusted, ['issuer', 'worker', 'manifestDigest', 'taskId', 'nowMs'])
    const { issuer, worker, manifestDigest, taskId, nowMs } = trusted
    const issuerDigest = fingerprint(issuer)
    const workerDigest = fingerprint(worker)
    const { body: task } = open(taskBytes, issuer)
    const expected = taskBody(task.target, manifestDigest, issuerDigest, workerDigest, task.nonce, task.issuedMs)
    need(canonical(task) === canonical(expected))
    // Key by the signed task content so a second signed observation cannot replace the first.
    const id = sha(task)
    need(id === taskId && types.isSet(seen) && !Set.prototype.has.call(seen, id))
    const envelope = open(receiptBytes, worker)
    const receipt = envelope.body
    exact(receipt, ['schema', 'taskId', 'manifestDigest', 'workerDigest', 'outputDigest',
      'controlsPassed', 'startedMs', 'finishedMs', 'measurements'])
    need(receipt.schema === 'df.remote-receipt/1' && receipt.taskId === id &&
      receipt.manifestDigest === manifestDigest && receipt.workerDigest === workerDigest &&
      receipt.outputDigest === fixture.outputDigest && receipt.controlsPassed === true)
    checkMeasurements(receipt, task, nowMs)
    const payload = Object.freeze({
      schema: 'df.remote-verified/1', mode: task.mode, target: task.target, manifestDigest,
      issuerDigest, workerDigest, receiptDigest: sha(envelope), ...fixture,
      startedMs: receipt.startedMs, finishedMs: receipt.finishedMs,
      measurements: Object.freeze(receipt.measurements), activation: false, admission: false
    })
    Set.prototype.add.call(seen, id)
    return Object.freeze({ id, payload })
  } catch {
    throw new Error('remote-held')
  }
}

// Test-only issuer, worker and clock. The private keys never leave this factory.
export function syntheticRemoteFixture(target = 'gpu', manifestDigest = sha('df.synthetic-manifest/1')) {
  const issuer = generateKeyPairSync('ed25519')
  const worker = generateKeyPairSync('ed25519')
  const at = 1_700_000_000_000
  const { id, task } = createSyntheticRemoteTask(target, manifestDigest, issuer.privateKey, worker.publicKey, at)
  const receipt = frame({
    schema: 'df.remote-receipt/1', taskId: id, manifestDigest,
    workerDigest: fingerprint(worker.publicKey), outputDigest: fixture.outputDigest,
    controlsPassed: true, startedMs: at + 20, finishedMs: at + 30,
    measurements: { wallMs: 10, computeMs: 12, spendMicroUsd: 0 }
  }, worker.privateKey)
  const trusted = { issuer: issuer.publicKey, worker: worker.publicKey, manifestDigest, taskId: id, nowMs: at + 40 }
  return { task, receipt, trusted }
}
