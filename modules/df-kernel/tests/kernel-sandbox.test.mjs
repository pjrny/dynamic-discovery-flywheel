import { test } from 'node:test'
import assert from 'node:assert/strict'
import { randomUUID, createHash } from 'node:crypto'
import { spawnSync } from 'node:child_process'
import { existsSync, mkdtempSync, readFileSync, realpathSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { setTimeout as wait } from 'node:timers/promises'
import { canonical, canonicalFile, parse, parseCanonical } from '../engine/jcs.mjs'
import { describePython, runTrustedPython } from '../engine/python-runner.mjs'
import { describeControl, openControl } from '../engine/manifest.mjs'
import { syntheticRemoteFixture } from '../engine/remote.mjs'
import { runSandboxedPython } from '../engine/sandbox-transport.mjs'
import { openJournal } from '../engine/journal.mjs'
import { sha } from '../../df-session/canonical.mjs'
import { exerciseControl } from '../example.mjs'

const harness = fileURLToPath(new URL('../harness/jcs.py',import.meta.url))
const win = process.platform === 'win32'
const py = process.env.DDF_PYTHON || (win ? 'python' : 'python3')
const flags = ['-I','-S','-B','-X','utf8']
const base = realpathSync.native(spawnSync(py,[...flags,'-c','import sys;print(sys._base_executable)'],{encoding:'utf8'}).stdout.trim())
const hash = file => createHash('sha256').update(readFileSync(file)).digest('hex')
const strict = {base,profile:'stdlib-strict'}
function cleanup(t) {
  const path = realpathSync.native(mkdtempSync(join(tmpdir(),'df-kernel-')))
  t.after(() => rmSync(path,{recursive:true,force:true,maxRetries:5,retryDelay:100}))
  return path
}
function setup(t,code,withSite = false) {
  const root = cleanup(t)
  const script = join(root,'probe.py')
  writeFileSync(script,code)
  const opts = {...strict}
  if (withSite) {
    opts.profile = 'venv-pinned'
    opts.venv = join(root,'venv')
    const v = spawnSync(base,[...flags,'-m','venv','--without-pip','--copies',opts.venv],{timeout:15000})
    assert.equal(v.status,0)
  }
  return { ...opts, script, script_sha256:hash(script), trust:'reviewed-host-tool',
    lock_sha256:describePython(opts).lock_sha256 }
}

test('T-JCS-01 binary64, nested UTF-16 keys, newline framing, negative zero and numeric boundaries',() => {
  const input = Buffer.from('{\r\n "\\ue000":[-0.0,1E30,1e-6,1e-7,5e-324],"😀":{"2":0,"10":-0}}\r\n')
  assert.equal(canonicalFile(input).toString(),'{"😀":{"10":0,"2":0},"\ue000":[0,1e+30,0.000001,1e-7,5e-324]}\n')
  const values = []
  for (let i=0;i<4096;i++) {
    const number = createHash('sha256').update('df/binary64/'+i).digest().readDoubleBE(0)
    if (Number.isFinite(number)) values.push(number)
  }
  for (const bytes of [input,Buffer.from(JSON.stringify(values)),Buffer.from('[{"{\\\\\\"}":"x:y","😀":"β"}]')]) {
    const r = spawnSync(base,[...flags,harness],{input:bytes})
    assert.equal(r.status,0)
    assert.deepEqual(r.stdout,canonicalFile(bytes))
  }
  assert.equal(canonical(parse('[ -0 ]')),'[0]')
  assert.throws(() => parseCanonical('[ -0 ]'))
})

test('both parsers reject duplicates even under escapes, BOM, invalid UTF-8 and overflow',() => {
  for (const s of ['{"a":[{"x":1,"\\u0078":2}]}','{"x":0,"x":0}', '"\\ud800"', 'NaN', '1e999',
    '\ufeff{}', Buffer.from([34,0xff,34]), '['.repeat(129)+'0'+']'.repeat(129)]) {
    const input = Buffer.from(s)
    assert.throws(() => canonicalFile(input))
    const r = spawnSync(base,[...flags,harness],{input})
    assert.equal(r.status,2)
    assert.equal(r.stdout.length,0)
  }
})

const probe = String.raw`import os,sys,json
print(json.dumps([sys.flags.no_site,sys.flags.isolated,sys.flags.dont_write_bytecode,
                  sys.flags.utf8_mode,sys.prefix!=sys.base_prefix,sys.stdin.read(),
                  all(os.environ.get(k)=="1" for k in ("OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS",
                      "OMP_NUM_THREADS","MKL_NUM_THREADS")),"UNRELATED_SENTINEL" in os.environ]))
`
for (const withSite of [false,true]) {
  test('trusted isolated launch with '+(withSite ? 'pinned venv' : 'site disabled'),async t => {
    const opts = setup(t,probe,withSite)
    const before = process.env.UNRELATED_SENTINEL
    process.env.UNRELATED_SENTINEL = 'omitted'
    try {
      const result = await runTrustedPython({...opts,input:Buffer.from('λ')})
      assert.equal(result.ok,true,result.reason)
      assert.deepEqual(JSON.parse(result.stdout),[withSite ? 0 : 1,1,1,1,withSite,'λ',true,false])
      assert.equal(result.network_isolated,false)
      assert.equal(result.admission,false)
      assert.equal(result.sandbox_mode,win ? 'WINDOWS_JOBOBJECT_DEGRADED' : 'DEGRADED_DEV_HOST')
    } finally {
      if (before === undefined) delete process.env.UNRELATED_SENTINEL
      else process.env.UNRELATED_SENTINEL = before
    }
  })
}

test('site policy, directory extras, startup hooks, moved root and changed script are held before launch',async t => {
  const o = setup(t,'raise SystemExit(0)',true)
  const cfg = join(o.venv,'pyvenv.cfg'), text = readFileSync(cfg,'utf8')
  for (const value of [text.replace(/= false/i,'= true'),text+'\ninclude-system-site-packages = false']) {
    writeFileSync(cfg,value)
    await assert.rejects(runTrustedPython(o),/profile-held/)
  }
  writeFileSync(cfg,text)
  const extra = join(o.venv,'extra.txt')
  writeFileSync(extra,'x')
  await assert.rejects(runTrustedPython(o),/profile-held/)
  const hook = join(o.venv,'startup.pth')
  renameSync(extra,hook)
  assert.throws(() => describePython(o),/profile-held/)
  rmSync(hook)
  writeFileSync(o.script,'print(123)')
  await assert.rejects(runTrustedPython(o),/script-held/)
  const other = join(dirname(o.venv),'moved')
  renameSync(o.venv,other)
  await assert.rejects(runTrustedPython({...o,venv:other}),/profile-held/)
})

test('refuse untrusted code, alternate profile, unauthenticated runtime and over-budget arguments',async t => {
  const o = setup(t,'print(1)')
  for (const patch of [{trust:'proposed'}, {trust:undefined},{profile:'unlocked'}, {timeoutMs:0},
    {maxOutputBytes:2**32}, {input:Buffer.alloc(1048577)}, {lock_sha256:hash(o.script)}]) {
    await assert.rejects(runTrustedPython({...o,...patch}),/profile-held/)
  }
})

test('bounded output, stderr and crashes cannot release partial bytes',async t => {
  for (const [code,reason] of [['print("x"*80)','output-limit'],['import sys;print("x"*80,file=sys.stderr)','output-limit'],
    ['print(2);raise SystemExit(3)','script-failed']]) {
    const r = await runTrustedPython({...setup(t,code),maxOutputBytes:48})
    assert.equal(r.reason,reason)
    assert.equal(r.stdout.length,0)
  }
})

test('timeout closes the actual child tree before a delayed marker can be written',async t => {
  const dir = cleanup(t)
  const ready = join(dir,'ready'), late = join(dir,randomUUID())
  const child = 'import time,pathlib;pathlib.Path('+JSON.stringify(ready)+').touch();time.sleep(2);pathlib.Path('+JSON.stringify(late)+').touch()'
  const script = 'import sys,time,subprocess\nsubprocess.Popen([sys.executable,"-I","-S","-B","-c",'+JSON.stringify(child)+'])\ntime.sleep(6)'
  const r = await runTrustedPython({...setup(t,script),timeoutMs:1200})
  assert.equal(r.reason,'timeout')
  assert.equal(existsSync(ready),true)
  await wait(1200)
  assert.equal(existsSync(late),false)
})


test('no network isolation proof without an approved runtime and no native fallback',async () => {
  const entry = 'probe.py', data = Buffer.from('raise SystemExit(22)')
  const r = await runSandboxedPython({entry, files:{[entry]:data},
    digests:{[entry]:createHash('sha256').update(data).digest('hex')}})
  assert.equal(r.ok,false)
  assert.equal(r.reason,'unavailable')
  assert.equal(r.network_isolated,false)
  assert.equal(r.exitCode,null)
})

test('standard synthetic context survives checkpoint, real close and duplicate return',async () => {
  const r = await exerciseControl({base})
  assert.equal(r.events,3)
  assert.equal(r.resumed,true)
  assert.equal(r.duplicateSuppressed,true)
  assert.equal(r.admission,false)
  assert.equal(r.activation,false)
  assert.equal(r.researchJobs,0)
  assert.equal(r.reference,'1e49db85c09d45d2ae6d6afbba39578fe23f945c6d50cfc6f2c0a6a75ed116bd')
})

test('runtime and pack identity are bound separately from the original manifest',async t => {
  const path = join(cleanup(t),'proof.sqlite')
  const venv = setup(t,'print(0)',true)
  const original = describeControl(strict), other = describeControl(venv)
  const selected = describeControl({...strict,selectionDigest:sha('selected')})
  assert.equal(original.manifest.commit_sha,'ea91f118396c79199bc4e954ff6f593dbc3d37f8')
  assert.equal(original.binding.manifest_sha256,other.binding.manifest_sha256)
  assert.equal(original.binding.manifest_sha256,selected.binding.manifest_sha256)
  assert.equal(new Set([original,other,selected].map(x=>x.manifestDigest)).size,3)
  await assert.rejects(openControl({...strict,path,approvedDigest:other.manifestDigest}))
  assert.equal(existsSync(path),false)
  const settings = {...venv,path,approvedDigest:other.manifestDigest}
  const j = await openControl(settings)
  const foreign = syntheticRemoteFixture('gpu',original.manifestDigest)
  const early = syntheticRemoteFixture('gpu',other.manifestDigest)
  let expected
  try {
    assert.throws(() => j.recordRemote(early.task,early.receipt,early.trusted))
    const pending = j.run()
    await assert.rejects(j.run())
    assert.equal((await pending).status,'checked')
    assert.throws(() => j.recordRemote(foreign.task,foreign.receipt,foreign.trusted))
    assert.equal(j.verify().count,2)
    expected = await j.checkpoint()
  } finally { await j.close() }
  await assert.rejects(openControl(settings))
  await assert.rejects(openControl({...settings,expected:{...expected,head:sha('bad')}}))
  const reopened = await openControl({...settings,expected})
  try { assert.equal((await reopened.run()).duplicate,true) } finally { await reopened.close() }
})

test('an interrupted reservation remains held after restart and no script runs twice',async t => {
  const path = join(cleanup(t),'proof.sqlite')
  const {manifestDigest,binding} = describeControl(strict)
  const raw = openJournal({path,manifestDigest})
  raw.append({id:'begin.'+sha(['check',manifestDigest]),payload:{binding}})
  const expected = await raw.checkpoint()
  await raw.close()
  const restored = await openControl({...strict,path,expected,approvedDigest:manifestDigest})
  try {
    assert.deepEqual(await restored.run(),{status:'interrupted',duplicate:true})
    assert.deepEqual(restored.verify(),expected)
  } finally { await restored.close() }
})
