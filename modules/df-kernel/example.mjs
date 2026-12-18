import { mkdtempSync, rmSync, realpathSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { resolve, join } from 'node:path'
import { spawnSync } from 'node:child_process'
import { describeControl, openControl } from './engine/manifest.mjs'
import { syntheticRemoteFixture } from './engine/remote.mjs'

export async function exerciseControl({base,selectionDigest=null,ramdiskDir=null}) {
  const dir = realpathSync.native(mkdtempSync(join(tmpdir(),'df-control-')))
  const opts = {base,selectionDigest,profile:'stdlib-strict'}
  let ram, session
  try {
    const {manifestDigest,binding} = describeControl(opts)
    if (ramdiskDir !== null) ram = mkdtempSync(join(resolve(ramdiskDir),'df-control-'))
    const config = {...opts,approvedDigest:manifestDigest,path:join(dir,'control.sqlite'),
      tmpfsPath:ram ? join(ram,'control.sqlite') : undefined}
    session = await openControl(config)
    const first = await session.run()
    if (first.status !== 'checked') throw new Error('control-held')
    const signed = syntheticRemoteFixture('hpc',manifestDigest)
    const { task,receipt,trusted } = signed
    const recorded = session.recordRemote(task,receipt,trusted)
    const expected = await session.checkpoint()
    await session.close()
    session = await openControl({...config,expected})
    const resume = await session.run()
    const retry = session.recordRemote(task,receipt,trusted)
    const final = await session.checkpoint()
    if (!resume.duplicate || resume.status !== first.status || !retry.duplicate || recorded.duplicate ||
      final.head !== expected.head || final.count !== 3) throw new Error('replay-held')
    return {schema:'df.control-example/1',manifestDigest,reference:binding.manifest_sha256,selectionDigest,
      status:first.status,events:final.count,resumed:true,duplicateSuppressed:true,
      sandbox_mode:binding.sandbox_mode,network_isolated:false,synthetic:true,remoteHardware:false,
      researchJobs:0,admission:false,activation:false}
  } finally {
    if (session) await session.close()
    if (ram) rmSync(ram,{recursive:true,force:true})
    rmSync(dir,{recursive:true,force:true})
  }
}

if (import.meta.main) {
  try {
    const args = process.argv.slice(2)
    if (args.length && !(args.length===2 && args[0]==='--ramdisk-dir' && args[1])) throw new Error()
    const probe = spawnSync(process.env.DDF_PYTHON || (process.platform==='win32'?'python':'python3'),
      ['-I','-S','-B','-X','utf8','-c','import sys; print(sys._base_executable)'],
      {encoding:'utf8',windowsHide:true,timeout:5000})
    if (probe.status !== 0) throw new Error()
    const base = realpathSync.native(probe.stdout.trim())
    console.log(JSON.stringify(await exerciseControl({base,ramdiskDir:args[1] ?? null})))
  } catch {
    console.error('{"status":"held","activation":false}')
    process.exitCode=2
  }
}
