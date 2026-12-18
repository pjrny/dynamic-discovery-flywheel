// Preserve the shared v1 data manifest. Execution facts belong in a separate binding.
import { existsSync, readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'
import { canonical, sha } from '../../df-session/canonical.mjs'
import { manifestFixture, validateManifest } from '../../df-workspace/engine/manifest.mjs'
import { canonicalFile } from './jcs.mjs'
import { describePython, runTrustedPython } from './python-runner.mjs'
import { openJournal, openTmpfsJournal } from './journal.mjs'
import { verifyRemoteReceipt } from './remote.mjs'
export { buildManifest, validateManifest } from '../../df-workspace/engine/manifest.mjs'

const hash = bytes => createHash('sha256').update(bytes).digest('hex')
const read = p => readFileSync(new URL(p,import.meta.url))
function need(ok) {
  if (!ok) throw new Error('execution-held')
}

function reference() {
  const bytes = read('../../df-workspace/engine/submission-contexts.json')
  need(hash(bytes) === '58fce76c0f2130a52343ee183b982cdec26dab60e94361fceb76c1c3cad48ce7')
  const { contexts:[{trust,manifest_sha256}], example } = JSON.parse(bytes)
  const { manifest } = manifestFixture(trust.outputs)
  need(validateManifest(manifest,trust).manifest_sha256 === manifest_sha256)
  const input = Buffer.from(JSON.stringify(example,null,2)+'\r\n')
  need(hash(canonicalFile(input)) === trust.outputs['exchange.jsonl'])
  return { manifest, manifest_sha256, input }
}

function controlSpec({base,profile,venv=null,selectionDigest=null}) {
  need(selectionDigest === null || (typeof selectionDigest === 'string' &&
    /^[a-f0-9]{64}$/.test(selectionDigest) && new Set(selectionDigest).size > 1))
  const {manifest,manifest_sha256,input} = reference()
  const script = fileURLToPath(new URL('../harness/jcs.py',import.meta.url))
  const script_sha256 = hash(readFileSync(script))
  need(script_sha256 === 'a3f39138764fa77b92b506252074bd2644f8850828beb706650a82cc526bf72a')
  const dependency = hash(read('../../df-session/canonical.py'))
  need(dependency === '2ab1e81ccdfa6fdb401d78c2c0a46bb78487ca74d42471939a3812fe34b831c1')
  const { lock_sha256 } = describePython({base,profile,venv})
  const runtime = {base,profile,venv,script,script_sha256,lock_sha256,input,trust:'reviewed-host-tool',
    timeoutMs:5000,maxOutputBytes:4096,memoryMiB:256}
  const components = ['manifest.mjs','jcs.mjs','journal.mjs','python-runner.mjs','remote.mjs',
    'sandbox-transport.mjs','../../df-session/canonical.mjs','../../df-workspace/engine/manifest.mjs']
  const binding = {schema:'df.execution-control/1',manifest_sha256,selectionDigest,profile,
    implementationDigest:sha(components.map(k => [k,hash(read(k))])),nodeVersion:process.versions.node,
    lock_sha256,script_sha256,dependency,inputDigest:hash(input),expectedDigest:manifest.outputs['exchange.jsonl'],
    sandbox_mode:process.platform === 'win32' ? 'WINDOWS_JOBOBJECT_DEGRADED' : 'DEGRADED_DEV_HOST',
    timeoutMs:runtime.timeoutMs,maxOutputBytes:runtime.maxOutputBytes,memoryMiB:runtime.memoryMiB,
    network_isolated:false,activation:false,admission:false}
  return { manifest, binding, manifestDigest:sha(binding), runtime }
}

// Only the fixed public format control is executable through this coordinator.
// A reviewed kernel binding includes the unchanged data manifest's digest.
export function describeControl(options) {
  const { manifest, binding, manifestDigest } = controlSpec(options)
  return { manifest, binding, manifestDigest }
}

export async function openControl({ path, tmpfsPath, expected, approvedDigest, ...options }) {
  const { binding, manifestDigest, runtime } = controlSpec(options)
  need(approvedDigest === manifestDigest && (!existsSync(path) || !!expected))
  const config = {path,expected,manifestDigest}
  const db = tmpfsPath === undefined ? openJournal(config) : await openTmpfsJournal({...config,tmpfsPath})
  const key = sha(['check',manifestDigest])
  const started = { id:'begin.'+key,payload:{binding} }
  const expectedPayload = { status:'checked',manifestDigest,outputDigest:binding.expectedDigest,admission:false }
  let busy = false
  function idle() { need(!busy) }
  async function run() {
    idle()
    busy = true
    try {
      const previous = db.lookup(key)
      const reservation = db.lookup(started.id)
      if (reservation) {
        need(canonical(reservation.payload) === canonical(started.payload))
        if (!previous) return {status:'interrupted',duplicate:true}
        if (previous.payload.status === 'checked') need(canonical(previous.payload) === canonical(expectedPayload))
        else need(previous.payload.status === 'held' && previous.payload.manifestDigest === manifestDigest)
        return {status:previous.payload.status,duplicate:true}
      }
      need(!previous)
      db.append(started)
      await db.checkpoint()
      let payload
      try {
        const result = await runTrustedPython(runtime)
        const verified = result.ok && result.sandbox_mode === binding.sandbox_mode &&
          hash(result.stdout) === binding.expectedDigest && result.stdout.equals(canonicalFile(runtime.input))
        payload = verified ? expectedPayload : {status:'held',manifestDigest,reason:result.reason ?? 'mismatch',admission:false}
      } catch { payload = {status:'held',manifestDigest,reason:'host-held',admission:false} }
      db.append({ id:key,payload })
      await db.checkpoint()
      return {status:payload.status,duplicate:false}
    } finally { busy = false }
  }
  function recordRemote(task,receipt,trusted) {
    idle()
    need(canonical(db.lookup(key)?.payload ?? null) === canonical(expectedPayload))
    const event = verifyRemoteReceipt(task,receipt,trusted,new Set())
    need(event.payload.manifestDigest === manifestDigest)
    return db.append(event)
  }
  return Object.freeze({run,recordRemote,verify:db.verify,
    checkpoint() { idle(); return db.checkpoint() },close() { idle(); return db.close() }})
}
