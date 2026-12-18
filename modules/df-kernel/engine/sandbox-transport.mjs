// Optional transport for a reviewed stdlib-strict bundle. No discovery or automatic dispatch.
import cp from 'node:child_process'
import { createHash, randomUUID } from 'node:crypto'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { setTimeout as delay } from 'node:timers/promises'

const strict = ['-I', '-S', '-B', '-X', 'utf8']
const threads = ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS']
const hash = bytes => createHash('sha256').update(bytes).digest('hex')
const empty = () => Buffer.alloc(0)
const MiB = 1024 * 1024

function check(ok) {
  if (!ok) throw new TypeError('invalid-sandbox-request')
}

function fields(record) {
  check(record && Object.getPrototypeOf(record) === Object.prototype)
  const keys = Reflect.ownKeys(record)
  check(keys.every(key => typeof key === 'string' && Object.prototype.propertyIsEnumerable.call(record, key) &&
    Object.hasOwn(Object.getOwnPropertyDescriptor(record, key), 'value')))
  return keys
}

function validate(options) {
  const allowed = ['files', 'digests', 'entry', 'input', 'timeoutMs', 'memoryMiB',
    'maxOutputBytes', 'backend', 'image', 'pythonSha256']
  check(fields(options).every(k => allowed.includes(k)))
  const { files, digests, entry, input = empty(), timeoutMs = 10000, memoryMiB = 256,
    maxOutputBytes = 65536, backend = 'auto', image, pythonSha256 } = options
  const names = fields(files)
  check(names.length > 0 && names.length <= 32 && fields(digests).length === names.length)
  check(typeof entry === 'string' && entry.endsWith('.py') && names.includes(entry))
  check(Buffer.isBuffer(input) && input.length <= MiB)
  const lower = new Set()
  const bundle = []
  let total = 0
  for (const name of names) {
    check(/^[A-Za-z0-9_][A-Za-z0-9_-]{0,79}\.(py|txt|json|jsonl|csv|tsv|toml)$/.test(name) &&
      !/^(con|prn|aux|nul|com\d|lpt\d)\./i.test(name) && !lower.has(name.toLowerCase()))
    lower.add(name.toLowerCase())
    check(Buffer.isBuffer(files[name]) && (total += files[name].length) <= 4 * MiB)
    const bytes = Buffer.from(files[name])
    check(Object.hasOwn(digests, name) && hash(bytes) === digests[name])
    bundle.push([name, bytes])
  }
  check(Number.isInteger(timeoutMs) && timeoutMs >= 100 && timeoutMs <= 60000)
  check(Number.isInteger(memoryMiB) && memoryMiB >= 128 && memoryMiB <= 2048)
  check(Number.isInteger(maxOutputBytes) && maxOutputBytes >= 1 && maxOutputBytes <= MiB)
  check(['auto', 'bwrap', 'docker'].includes(backend))
  check(image === undefined || (typeof image === 'string' && /^sha256:[0-9a-f]{64}$/.test(image)))
  check(pythonSha256 === undefined || (typeof pythonSha256 === 'string' && /^[0-9a-f]{64}$/.test(pythonSha256)))
  check(!(image && pythonSha256) && !(backend === 'docker' && pythonSha256) && !(backend === 'bwrap' && image))
  return { bundle, digests: JSON.stringify(digests), entry, input: Buffer.from(input),
    timeoutMs, memoryMiB, maxOutputBytes, image, pythonSha256,
    backend: backend === 'auto' ? image ? 'docker' : 'bwrap' : backend }
}

// The Docker guard runs in its private cgroup namespace. Linux checks the transient
// scope before exec'ing bwrap, so the guest never needs the host cgroup tree.
function limits(job) {
  return String.raw`
import os, pathlib
def require(ok):
    if not ok: raise SystemExit(125)
relative = next(s[3:] for s in pathlib.Path('/proc/self/cgroup').read_text().splitlines() if s.startswith('0::'))
cg = pathlib.Path('/sys/fs/cgroup') / relative.lstrip('/')
def read(name): return (cg / name).read_text().strip()
require(0 < int(read('memory.max')) <= ${job.memoryMiB * MiB})
require(int(read('memory.swap.max')) == 0)
require(0 < int(read('pids.max')) <= 64)
quota, period = map(int, read('cpu.max').split())
require(0 < quota <= period)
`
}

function guard(job, token) {
  return (job.backend === 'docker' ? limits(job) : '') + String.raw`
import os, sys, hashlib, json, socket, signal
def require(ok):
    if not ok: raise SystemExit(125)
require(os.geteuid() != 0)
require(sys.implementation.name == 'cpython' and sys.version_info >= (3, 11))
require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.flags.utf8_mode)
require(all(name == 'lo' for _, name in socket.if_nameindex()))
require(all(os.statvfs(p).f_flag & os.ST_RDONLY for p in ('/', '/work')))
with open('/proc/self/status') as f:
    status = dict(line.rstrip().split(':', 1) for line in f if ':' in line)
require(int(status['CapEff'], 16) == 0 and int(status['NoNewPrivs']) == 1)
with open('/work/.pins', 'rb') as f:
    pins = f.read()
require(hashlib.sha256(pins).hexdigest() == '${hash(job.digests)}')
for name, digest in json.loads(pins).items():
    with open(name, 'rb') as f:
        require(hashlib.sha256(f.read()).hexdigest() == digest)
signal.alarm(${Math.ceil(job.timeoutMs / 1000) + 1})
print('df-ready-${token}', flush=True)
os.execve(sys.executable, [sys.executable, '-I', '-S', '-B', '-X', 'utf8', sys.argv[1]],
          dict.fromkeys(${JSON.stringify(threads)}, '1'))
`
}

function linux(job, work, token) {
  const scope = 'df-' + token + '.scope'
  const python = '/usr/bin/python3'
  const cli = '/usr/bin/systemd-run'
  const env = { PATH: '/usr/bin', XDG_RUNTIME_DIR: '/run/user/' + process.getuid() }
  const preflight = limits(job) + String.raw`
require(cg.name == '${scope}' and 0 < int(read('memory.high')) < int(read('memory.max')))
import sys
os.execv('/usr/bin/bwrap', ['bwrap', *sys.argv[1:]])
`
  const args = ['--user', '--scope', '--quiet', '--collect', '--unit=' + scope,
    '-p', 'MemoryMax=' + job.memoryMiB + 'M', '-p', 'MemoryHigh=' + Math.floor(job.memoryMiB * 1800 / 2048) + 'M',
    '-p', 'MemorySwapMax=0', '-p', 'CPUQuota=100%', '-p', 'TasksMax=64',
    '-p', 'RuntimeMaxSec=' + (Math.ceil(job.timeoutMs / 1000) + 2), '--',
    python, ...strict, '-c', preflight, '--die-with-parent', '--new-session',
    '--unshare-user', '--unshare-net', '--unshare-pid', '--unshare-uts', '--unshare-ipc', '--unshare-cgroup',
    '--disable-userns', '--cap-drop', 'ALL', '--clearenv', ...threads.flatMap(t => ['--setenv', t, '1']),
    '--ro-bind', python, python, '--ro-bind', '/usr/lib', '/usr/lib', '--ro-bind-try', '/usr/lib64', '/usr/lib64',
    '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64', '--proc', '/proc', '--dev', '/dev',
    '--ro-bind', work, '/work', '--remount-ro', '/', '--chdir', '/work', '--',
    python, ...strict, '-c', guard(job, token), job.entry]
  function systemctl(...cmd) {
    return control('/usr/bin/systemctl', ['--user', ...cmd, scope], env)
  }
  return { cli, args, env, group: true,
    cleanup() {
      systemctl('kill', '--signal=KILL')
      const state = systemctl('show', '--property=ActiveState', '--value')
      return [0, 4].includes(state?.status) && state.stdout.trim() === 'inactive'
    } }
}

function control(cli, args, env, timeout = 2500) {
  const result = cp.spawnSync(cli, args, { env, timeout, killSignal: 'SIGKILL', shell: false,
    windowsHide: true, encoding: 'utf8', maxBuffer: 16384, stdio: ['ignore', 'pipe', 'pipe'] })
  return result
}

function docker(job, work, token, config) {
  const [cli, host] = {
    linux: ['/usr/bin/docker', 'unix:///var/run/docker.sock'],
    darwin: ['/Applications/Docker.app/Contents/Resources/bin/docker', 'unix://' + path.posix.join(os.homedir(), '.docker/run/docker.sock')],
    win32: ['C:\\Program Files\\Docker\\Docker\\resources\\bin\\docker.exe', 'npipe:////./pipe/docker_engine']
  }[process.platform]
  const env = process.platform === 'win32' ? { SystemRoot: process.env.SystemRoot } : { PATH: '/usr/bin' }
  const prefix = ['--config', config, '--host', host]
  const memory = job.memoryMiB + 'm'
  const name = 'df-' + token
  const create = [...prefix, 'create', '--name', name, '--interactive', '--pull=never',
    '--network=none', '--read-only', '--cap-drop=ALL', '--security-opt=no-new-privileges',
    '--cgroupns=private', '--ipc=none', '--log-driver=none', '--user=65534:65534',
    '--memory=' + memory, '--memory-swap=' + memory, '--pids-limit=64', '--cpus=1',
    '--mount', 'type=bind,src=' + work + ',dst=/work,readonly', '--workdir=/work',
    ...threads.flatMap(t => ['--env', t + '=1']), '--entrypoint=/usr/local/bin/python3',
    job.image, ...strict, '-c', guard(job, token), job.entry]
  let id, attempted = false
  return { cli, env, group: false,
    prepare(ms) {
      attempted = true
      const r = control(cli, create, env, ms)
      if (['ENOENT', 'EACCES'].includes(r.error?.code)) attempted = false
      if (r?.status !== 0 || !/^[a-f0-9]{64}$/.test(r.stdout.trim())) return false
      id = r.stdout.trim()
      this.args = [...prefix, 'start', '--attach', '--interactive', id]
      return true
    },
    terminate() {
      control(cli, [...prefix, 'kill', '--signal=TERM', id], env, 800)
    },
    cleanup() {
      if (!attempted) return true
      const removed = control(cli, [...prefix, 'rm', '--force', '--volumes', id ?? name], env)
      return removed?.status === 0 && removed.stdout.trim() === (id ?? name)
    } }
}

async function launch(target, job, remaining, token) {
  const marker = Buffer.from('df-ready-' + token + '\n')
  const child = cp.spawn(target.cli, target.args, { env: target.env, shell: false,
    windowsHide: true, detached: target.group, stdio: ['pipe', 'pipe', 'pipe'] })
  const stdout = [], stderr = []
  let size = 0
  let reason, timer, closed = false, exitCode = null
  const done = new Promise(resolve => {
    const stop = issue => { reason ??= issue; resolve() }
    function collect(chunks, bytes) {
      if (reason) return
      size += bytes.length
      if (size > job.maxOutputBytes + marker.length) stop('output-limit')
      else chunks.push(bytes)
    }
    child.stdout.on('data', bytes => collect(stdout, bytes))
    child.stderr.on('data', bytes => collect(stderr, bytes))
    for (const stream of [child.stdout, child.stderr, child.stdin]) stream.on('error', () => stop('pipe-error'))
    child.on('error', () => stop('unavailable'))
    child.on('close', code => { closed = true; exitCode = code; resolve() })
    child.stdin.end(job.input)
    timer = setTimeout(() => stop('timeout'), remaining)
  })
  await done
  clearTimeout(timer)
  if (reason && child.pid) {
    const kill = signal => {
      if (closed) return
      try {
        if (target.group) process.kill(-child.pid, signal)
        else child.kill(signal)
      } catch { /* Cleanup must separately prove the scope or container stopped. */ }
    }
    try { target.terminate?.() } catch { /* Forced removal still follows. */ }
    kill('SIGTERM')
    await delay(1500)
    kill('SIGKILL')
    child.stdin.destroy()
    child.stdout.destroy()
    child.stderr.destroy()
  }
  const out = Buffer.concat(stdout)
  if (!reason && !out.subarray(0, marker.length).equals(marker)) reason = 'isolation-unverified'
  if (!reason && exitCode !== 0) reason = 'nonzero-exit'
  return { reason, exitCode, stdout: out.subarray(marker.length), stderr: Buffer.concat(stderr) }
}

export async function runSandboxedPython(options) {
  const job = validate(options)
  const start = performance.now()
  const remaining = () => Math.floor(start + job.timeoutMs - performance.now())
  const token = randomUUID()
  let temp, target, result, cleanupVerified = true
  const supported = job.backend === 'bwrap'
    ? process.platform === 'linux' && job.pythonSha256 && process.getuid() !== 0
    : ['linux', 'darwin', 'win32'].includes(process.platform) && job.image
  try {
    if (supported && job.backend === 'bwrap' && hash(fs.readFileSync('/usr/bin/python3')) !== job.pythonSha256) {
      result = { reason: 'runtime-mismatch' }
    } else if (supported) {
      temp = fs.mkdtempSync(path.join(os.tmpdir(), 'df-'))
      const work = path.join(temp, 'work')
      const config = path.join(temp, 'config')
      if (/[,"\r\n]/.test(work)) throw new Error('unsafe-mount-path')
      fs.mkdirSync(config, { mode: 0o700 })
      fs.mkdirSync(work, { mode: 0o700 })
      for (const [name, bytes] of [...job.bundle, ['.pins', job.digests]]) {
        const file = path.join(work, name)
        fs.writeFileSync(file, bytes, { flag: 'wx', mode: 0o444 })
        if (process.platform !== 'win32') fs.chmodSync(file, 0o444)
      }
      if (process.platform !== 'win32') fs.chmodSync(work, 0o755)
      target = job.backend === 'bwrap' ? linux(job, work, token) : docker(job, work, token, config)
      if (remaining() <= 0) result = { reason: 'timeout' }
      else if (target.prepare && !target.prepare(Math.max(1, remaining()))) {
        result = { reason: remaining() <= 0 ? 'timeout' : 'unavailable' }
      }
      else {
        result = remaining() > 0 ? await launch(target, job, Math.max(1, remaining()), token) : { reason: 'timeout' }
        if (!result.reason && remaining() < 0) result.reason = 'timeout'
      }
    }
  } catch {
    result = { reason: 'unavailable' }
  } finally {
    try { if (target) cleanupVerified = target.cleanup() } catch { cleanupVerified = false }
    try { if (temp) fs.rmSync(temp, { recursive: true, force: true }) } catch { cleanupVerified = false }
  }
  const reason = !cleanupVerified ? 'cleanup-unverified' : result ? result.reason ?? null : 'unavailable'
  return {
    ok: reason === null, reason, cleanupVerified, admission: false, network_isolated: reason === null,
    executionReason: result?.reason ?? null,
    sandbox_mode: reason ? 'DEGRADED_DEV_HOST' : job.backend === 'bwrap' ? 'bwrap-net-off' : 'container-net-off',
    exitCode: result?.exitCode ?? null, elapsedMs: Math.ceil(performance.now() - start),
    stdout: reason ? empty() : result.stdout, stderr: reason ? empty() : result.stderr
  }
}
