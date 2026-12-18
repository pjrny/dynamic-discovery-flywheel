// Host-only launch for separately authenticated, trusted scripts. No fallback for sandbox tasks.
import { createHash } from 'node:crypto'
import { spawn } from 'node:child_process'
import { closeSync, fstatSync, lstatSync, mkdtempSync, openSync, readFileSync, readSync,
  readdirSync, realpathSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { basename, dirname, isAbsolute, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { sha } from '../../df-session/canonical.mjs'

const win = process.platform === 'win32'
const supervisor = fileURLToPath(new URL('../harness/windows_job.py', import.meta.url))
const sum = data => createHash('sha256').update(data).digest('hex')
const fixed = ['-I','-S','-B','-X','utf8']
const guard = String.raw`
import os,sys,runpy
expected,root,path = sys.argv[1:]
def require(ok):
    if not ok: raise SystemExit(120)
f=sys.flags
require(sys.implementation.name=="cpython" and sys.version_info>=(3,11))
require(f.isolated and f.ignore_environment and f.no_user_site and f.utf8_mode and f.dont_write_bytecode)
require("" not in sys.path and os.getcwd() not in sys.path)
if expected=="stdlib-strict":
    require(f.no_site and "site" not in sys.modules)
else:
    import site
    require(not f.no_site and not site.ENABLE_USER_SITE and sys.prefix!=sys.base_prefix)
    require(os.path.samefile(sys.prefix,root))
    prefix=os.path.normcase(os.path.realpath(root))+os.sep
    require(any(os.path.isdir(p) and p in sys.path for p in site.getsitepackages() if os.path.basename(p)=="site-packages"))
    for p in sys.path:
        if "site-packages" in p.lower() or "dist-packages" in p.lower():
            require(os.path.normcase(os.path.realpath(p)).startswith(prefix))
sys.argv=[path]
runpy.run_path(path, run_name="__main__")
`

function need(ok) {
  if (!ok) throw new Error('python-profile-held')
}

function location(path, directory = false) {
  need(typeof path === 'string' && isAbsolute(path) && resolve(path) === path)
  const stat = lstatSync(path)
  const equal = (a,b) => win ? a.toLowerCase() === b.toLowerCase() : a === b
  need(!stat.isSymbolicLink() && equal(realpathSync.native(path), path))
  need(directory ? stat.isDirectory() : stat.isFile())
  return path
}

function fileHash(path) {
  const fd = openSync(location(path),'r')
  try {
    const before = fstatSync(fd)
    need(before.isFile() && before.size <= 2**31)
    const hash = createHash('sha256'), buffer = Buffer.alloc(65536)
    let n, count = 0
    while ((n = readSync(fd,buffer,0,buffer.length,null))) {
      hash.update(buffer.subarray(0,n))
      count += n
    }
    const after = fstatSync(fd)
    need(count === before.size && count === after.size && before.ctimeMs === after.ctimeMs)
    return hash.digest('hex')
  } finally {
    closeSync(fd)
  }
}

function inventory(root, base) {
  location(root,true)
  const config = location(join(root,'pyvenv.cfg'))
  need(lstatSync(config).size < 16384)
  const fields = new Map()
  for (const line of readFileSync(config,'utf8').split(/\r?\n/)) {
    if (!line.trim()) continue
    const i = line.indexOf('='), key = line.slice(0,i).trim().toLowerCase()
    need(i > 0 && !fields.has(key))
    fields.set(key,line.slice(i+1).trim())
  }
  need(fields.get('include-system-site-packages') === 'false')
  need(isAbsolute(fields.get('home')) && realpathSync.native(fields.get('home')) === dirname(base))
  if (fields.has('executable')) need(realpathSync.native(fields.get('executable')) === base)
  const list = []
  let bytes = 0
  function visit(dir, depth) {
    need(depth < 48)
    for (const name of readdirSync(dir).sort()) {
      const path = join(dir,name), stat = lstatSync(path)
      need(!stat.isSymbolicLink() && !/^(?:sitecustomize|usercustomize)(?:\.|$)|\.(?:pth|_pth|egg-link)$/i.test(name))
      need(list.length < 100000 && (bytes += stat.size) <= 8 * 2**30)
      const rel = path.slice(root.length+1).replaceAll('\\','/')
      if (stat.isDirectory()) {
        list.push([rel,'folder'])
        visit(location(path,true),depth+1)
      } else {
        need(stat.isFile() && stat.nlink === 1)
        list.push([rel,fileHash(path)])
      }
    }
  }
  visit(root,0)
  return list
}

// Generate a candidate runtime lock on a provisioned host. Compare its digest to a
// previously approved copy held outside the environment before permitting a launch.
export function describePython({ base, profile, venv = null }) {
  try {
    location(base)
    need(profile === 'stdlib-strict' ? venv === null : profile === 'venv-pinned' && !!venv)
    const files = venv ? inventory(venv,base) : []
    const exe = venv ? join(venv,...(win ? ['Scripts','python.exe'] : ['bin','python'])) : base
    const runtime = { schema:'ddf-python/v1', platform:process.platform, arch:process.arch, profile,
      base_sha256:fileHash(base), executable_sha256:fileHash(exe), location_sha256:sha([base,venv]),
      supervisor_sha256:win ? fileHash(supervisor) : null, guard_sha256:sum(guard),
      environment_sha256:sha(files), entries:files.length }
    return { runtime, lock_sha256:sha(runtime) }
  } catch { throw new Error('python-profile-held') }
}

function run(exe, args, cwd, input, timeoutMs, byteLimit) {
  const env = { OPENBLAS_NUM_THREADS:'1', OMP_NUM_THREADS:'1', MKL_NUM_THREADS:'1', NUMEXPR_NUM_THREADS:'1' }
  if (win) env.SystemRoot = process.env.SystemRoot
  return new Promise((done,reject) => {
    const child = spawn(exe,args,{cwd,env,detached:!win,stdio:'pipe',windowsHide:true})
    const chunks = []
    let bytes = 0, reason = null, closed = false, killTimer = null
    function signal(how) {
      try {
        if (win) child.kill(how)
        else if (child.pid) process.kill(-child.pid,how)
      } catch (e) { if (e.code !== 'ESRCH') reason = 'cleanup-failed' }
    }
    function stop(why) {
      if (reason) return
      reason = why
      if (win) signal('SIGKILL')
      else {
        signal('SIGTERM')
        killTimer = setTimeout(() => { signal('SIGKILL'); killTimer = null; if (closed) finish(null) },1500)
      }
    }
    const deadline = setTimeout(() => stop('timeout'),timeoutMs)
    child.on('error',() => { reason = 'launch-failed' })
    child.stdin.on('error',e => { if (e.code !== 'EPIPE') stop('input-failed') })
    child.stdin.end(input)
    for (const stream of [child.stdout,child.stderr]) {
      stream.on('data',data => {
        if ((bytes += data.length) > byteLimit) stop('output-limit')
        else if (!reason && stream === child.stdout) chunks.push(data)
      })
      stream.on('error',() => stop('output-failed'))
    }
    function finish(code) {
      clearTimeout(deadline)
      if (reason === 'cleanup-failed') return reject(new Error('python-cleanup-held'))
      if (!reason && code !== 0) reason = code === 120 ? 'guard-rejected' : code === 121 ? 'resource-limit' : 'script-failed'
      done({ok:!reason, reason, stdout:reason ? Buffer.alloc(0) : Buffer.concat(chunks)})
    }
    child.on('close',code => {
      closed = true
      if (!killTimer) finish(code)
    })
  })
}

export async function runTrustedPython({ base, profile, venv = null, lock_sha256, script,
  script_sha256, trust, input = Buffer.alloc(0), timeoutMs = 5000, memoryMiB = 256, maxOutputBytes = 65536 }) {
  need(trust === 'reviewed-host-tool' && Buffer.isBuffer(input) && input.length <= 1048576)
  for (const [value,min,max] of [[timeoutMs,100,60000],[memoryMiB,128,2048],[maxOutputBytes,1,1048576]]) {
    need(Number.isSafeInteger(value) && value >= min && value <= max)
  }
  need(describePython({base,profile,venv}).lock_sha256 === lock_sha256)
  try {
    need(/^[\w.-]+\.py$/.test(basename(script)) && fileHash(script) === script_sha256)
  } catch { throw new Error('python-script-held') }
  const exe = venv ? join(venv,...(win ? ['Scripts','python.exe'] : ['bin','python'])) : base
  const flags = venv ? ['-I','-B','-X','utf8'] : fixed
  const args = [...flags,'-c',guard,profile,venv || '-',script]
  const cwd = mkdtempSync(join(tmpdir(),'df-trusted-'))
  try {
    const result = await run(win ? base : exe,win ? [...fixed,supervisor,String(memoryMiB),exe,...args] : args,
      cwd,input,timeoutMs,maxOutputBytes)
    return {...result, profile, lock_sha256, script_sha256,
      sandbox_mode:win ? 'WINDOWS_JOBOBJECT_DEGRADED' : 'DEGRADED_DEV_HOST',
      network_isolated:false, admission:false }
  } finally {
    rmSync(cwd,{recursive:true,force:true})
  }
}
