// Every subprocess and signal is intercepted. Only temporary fixture bytes touch disk.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { createHash } from 'node:crypto'
import cp from 'node:child_process'
import { EventEmitter } from 'node:events'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { PassThrough } from 'node:stream'
import { runSandboxedPython } from '../engine/sandbox-transport.mjs'

const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const image = 'sha256:' + sha('fixture-image')
const container = sha('fixture-id')
const pythonSha256 = sha('fixture-python')

function request(overrides = {}) {
  const files = { 'main.py': Buffer.from('# inert transport fixture\n'), 'rows.csv': Buffer.from('a,b\n') }
  const digests = Object.fromEntries(Object.entries(files).map(([k, v]) => [k, sha(v)]))
  return { files, digests, entry: 'main.py', input: Buffer.from('fixture-input'), ...overrides }
}

function replace(t, obj, key, value) {
  const original = Object.getOwnPropertyDescriptor(obj, key)
  Object.defineProperty(obj, key, { configurable: true, value })
  t.after(() => original ? Object.defineProperty(obj, key, original) : Reflect.deleteProperty(obj, key))
}

function mockHost(t, { platform = 'linux', outcome } = {}) {
  const calls = [], signals = []
  const disk = fs.readFileSync
  const observed = { calls, signals }
  let marker
  replace(t, process, 'platform', platform)
  replace(t, process, 'getuid', () => 1000)
  t.mock.method(os, 'tmpdir', () => import.meta.dirname)
  t.mock.method(os, 'homedir', () => '/fixture')
  t.mock.method(fs, 'readFileSync', (file, ...args) =>
    file === '/usr/bin/python3' ? Buffer.from('fixture-python') : disk(file, ...args))
  t.mock.method(process, 'kill', (pid, sig) => signals.push([pid, sig]))

  function see(cli, args, opts) {
    calls.push({ cli, args, opts })
    const ready = args.join(' ').match(/df-ready-[0-9a-f-]{36}/)
    if (ready) {
      marker = ready[0] + '\n'
      const work = args.includes('--mount')
        ? args[args.indexOf('--mount') + 1].split(',')[1].slice(4)
        : args[args.indexOf('/work') - 1]
      observed.temp = path.dirname(work)
      observed.names = fs.readdirSync(work).sort()
      observed.pins = JSON.parse(disk(path.join(work, '.pins'), 'utf8'))
    }
  }

  t.mock.method(cp, 'spawnSync', (cli, args, opts) => {
    see(cli, args, opts)
    if (args.includes('create')) return outcome === 'unavailable'
      ? { status: 1, stdout: '', stderr: 'fixture' } : { status: 0, stdout: container + '\n' }
    if (args.includes('show')) return { status: 0, stdout: 'inactive\n' }
    if (args.includes('rm')) return { status: outcome === 'stuck' ? 1 : 0, stdout: args.at(-1) }
    return { status: 0, stdout: '' }
  })

  t.mock.method(cp, 'spawn', (cli, args, opts) => {
    see(cli, args, opts)
    const child = Object.assign(new EventEmitter(), {
      pid: 4321, stdin: new PassThrough(), stdout: new PassThrough(), stderr: new PassThrough(),
      kill: sig => signals.push([4321, sig])
    })
    child.stdin.on('data', buf => { observed.input = buf })
    queueMicrotask(() => {
      if (outcome === 'timeout') return
      if (outcome !== 'missing-guard') child.stdout.write(marker)
      child.stdout.end('ok')
      child.stderr.end('note')
      child.emit('close', outcome === 'failure' ? 22 : 0)
    })
    return child
  })
  t.after(() => {
    if (observed.temp) assert.equal(fs.existsSync(observed.temp), false, 'bundle cleaned up')
  })
  return observed
}

test('unsigned runtime, unsupported host and stale Python pin cannot start a subprocess', async t => {
  const host = mockHost(t)
  const blocked = await runSandboxedPython(request())
  assert.equal(blocked.sandbox_mode, 'DEGRADED_DEV_HOST')
  assert.equal(blocked.admission, false)
  assert.equal(blocked.network_isolated, false)
  assert.equal(blocked.ok, false)
  assert.equal((await runSandboxedPython(request({ pythonSha256: sha('other') }))).reason, 'runtime-mismatch')
  replace(t, process, 'platform', 'unsupported')
  assert.equal((await runSandboxedPython(request({ image }))).ok, false)
  assert.equal(host.calls.length, 0)
})

test('rejects unsafe names, drift, unbounded requests and ambient configuration before placement', async t => {
  const host = mockHost(t)
  for (const name of ['../x.py', 'x\\y.py', '/x.py', 'con.py', '--flag.py', 'x:stream.py', 'x.txt', 'a\n.py']) {
    const bytes = Buffer.from('inert')
    await assert.rejects(runSandboxedPython(request({ image, entry: name, files: { [name]: bytes },
      digests: { [name]: sha(bytes) } })), TypeError)
  }
  const collision = request()
  collision.files['MAIN.py'] = collision.files['main.py']
  collision.digests['MAIN.py'] = collision.digests['main.py']
  for (const change of [collision, { image: 'python:latest' }, { pythonSha256 }, { backend: 'host' },
    { timeoutMs: 0 }, { memoryMiB: 2049 }, { maxOutputBytes: Infinity }, { input: 'raw' },
    { digests: {} }, { entry: 'other.py' }, { env: {} }, { input: Buffer.alloc(1048577) }]) {
    await assert.rejects(runSandboxedPython(request({ image, ...change })), TypeError)
  }
  const stale = request({ image })
  stale.files['main.py'][0] = 0
  await assert.rejects(runSandboxedPython(stale), TypeError)
  assert.equal(host.calls.length, 0)
})

for (const platform of ['linux', 'darwin', 'win32']) {
  test('mock ' + platform + ' local Docker pins, resource limits and verified removal', async t => {
    const host = mockHost(t, { platform })
    const job = request({ image })
    const result = await runSandboxedPython(job)
    assert.equal(result.ok, true)
    assert.equal(result.sandbox_mode, 'container-net-off')
    assert.equal(result.stdout.toString(), 'ok')
    assert.equal(result.stderr.toString(), 'note')
    assert.equal(result.admission, false)
    assert.deepEqual(host.input, job.input)
    assert.deepEqual(host.pins, job.digests)
    assert.deepEqual(host.names, ['.pins', 'main.py', 'rows.csv'])
    const [create, start, rm] = host.calls
    assert.equal(host.calls.length, 3)
    assert.match(create.args[3], /^(unix:\/\/\/|npipe:\/\/\/\/\.)/)
    for (const flag of ['create', '--read-only', '--network=none', '--pull=never', '--cpus=1',
      '--memory=256m', '--memory-swap=256m', '--cap-drop=ALL', '--pids-limit=64', '--user=65534:65534',
      '--security-opt=no-new-privileges', '--cgroupns=private', image, '-I', '-S', '-B', 'utf8']) {
      assert.ok(create.args.includes(flag), flag)
    }
    assert.match(create.args[create.args.indexOf('--mount') + 1], /,dst=\/work,readonly$/)
    assert.match(create.args.at(-2), /socket\.if_nameindex/)
    assert.match(create.args.at(-2), /memory\.max/)
    assert.ok(host.calls.every(c => c.opts.shell === false && !('HOME' in c.opts.env) &&
      !('DOCKER_HOST' in c.opts.env) && !('PYTHONPATH' in c.opts.env)))
    assert.deepEqual(start.args.slice(-4), ['start', '--attach', '--interactive', container])
    assert.deepEqual(rm.args.slice(-4), ['rm', '--force', '--volumes', container])
  })
}

test('mock bwrap runs in a rootless transient scope and checks actual limits before exec', async t => {
  const host = mockHost(t)
  const result = await runSandboxedPython(request({ pythonSha256, memoryMiB: 2048 }))
  assert.equal(result.sandbox_mode, 'bwrap-net-off')
  const [launch, kill, show] = host.calls
  assert.equal(launch.cli, '/usr/bin/systemd-run')
  for (const flag of ['--scope', '--user', '--unshare-net', '--unshare-pid', '--ro-bind', '--clearenv',
    'MemoryHigh=1800M', 'MemoryMax=2048M', 'CPUQuota=100%', 'TasksMax=64', 'MemorySwapMax=0']) {
    assert.ok(launch.args.includes(flag), flag)
  }
  for (const key of ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS']) {
    assert.equal(launch.args[launch.args.indexOf(key) + 1], '1')
  }
  assert.ok(launch.opts.detached)
  assert.match(launch.args[launch.args.indexOf('-c') + 1], /cpu\.max/)
  assert.equal(kill.args.at(-1), show.args.at(-1))
  assert.match(show.args.at(-1), /^df-[a-f0-9-]+\.scope$/)
})

for (const [outcome, reason] of [['missing-guard', 'isolation-unverified'], ['failure', 'nonzero-exit'],
  ['stuck', 'cleanup-unverified'], ['unavailable', 'unavailable']]) {
  test('mock ' + outcome + ' discards output and never retries elsewhere', async t => {
    const host = mockHost(t, { outcome })
    const result = await runSandboxedPython(request({ image }))
    assert.equal(result.reason, reason)
    assert.equal(result.stdout.length + result.stderr.length, 0)
    assert.equal(result.cleanupVerified, outcome !== 'stuck')
    assert.equal(host.calls.filter(c => c.args.includes('start')).length, outcome === 'unavailable' ? 0 : 1)
    assert.ok(host.calls.at(-1).args.includes('rm'))
  })
}

test('mock deadline kills the whole Linux group then verifies scope cleanup', async t => {
  const host = mockHost(t, { outcome: 'timeout' })
  const result = await runSandboxedPython(request({ pythonSha256, timeoutMs: 100 }))
  assert.equal(result.reason, 'timeout')
  assert.deepEqual(host.signals, [[-4321, 'SIGTERM'], [-4321, 'SIGKILL']])
  assert.ok(host.calls.at(-1).args.includes('show'))
})

test('mock combined stream overflow terminates and forcibly removes the assigned container', async t => {
  const host = mockHost(t, { platform: 'win32' })
  const result = await runSandboxedPython(request({ image, maxOutputBytes: 5 }))
  assert.equal(result.reason, 'output-limit')
  assert.equal(result.stdout.length + result.stderr.length, 0)
  assert.ok(host.calls.at(-2).args.includes('--signal=TERM'))
  assert.deepEqual(host.calls.at(-1).args.slice(-4), ['rm', '--force', '--volumes', container])
})
