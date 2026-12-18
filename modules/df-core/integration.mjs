// Exercise CLI file boundaries in a temporary directory using generated records only.
import {spawnSync} from 'node:child_process'
import {mkdtempSync,rmSync} from 'node:fs'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import test from 'node:test'
import {pin,canonical,originalHash} from './core.mjs'
const cwd=fileURLToPath(new URL('.',import.meta.url))

test('single-writer CLI survives separate processes and blocks stale or withdrawn handoffs',()=>{
  const dir=mkdtempSync(join(tmpdir(),'df-review-'))
  try {
    const db=join(dir,'test.review.sqlite')
    function call(mode,payload,expected=0) {
      const r=spawnSync(process.execPath,['ddf.mjs',mode,db],
        {cwd,input:payload===undefined?'':canonical(payload),encoding:'utf8'})
      assert.equal(r.status,expected,r.stderr)
      return JSON.parse(r.stdout)
    }
    const start=call('init')
    call('init',undefined,2)
    const request={lane:'3A',history:0,control:'pass',state:'open',intent:'review',relation:'requires',
      evidence:pin('artificial'),policy:originalHash,revoked:false,deadline:Date.now()+120000}
    const issued=call('issue',{request,anchor:start.head})
    const address=issued.result.address
    call('issue',{request,anchor:start.head},2)
    call('issue',{request,anchor:issued.head},2)
    call('lease',{address,anchor:issued.head,request,ttl:12000,score:1},2)
    const leased=call('lease',{address,anchor:issued.head,request,ttl:12000})
    const withdrawn=call('withdraw',{address,anchor:leased.head})
    call('ack',{address,lease:leased.result.lease,request,anchor:withdrawn.head},2)
    assert.equal(call('status').summary.totals.withdraw,1)
    assert.equal(call('status').head,withdrawn.head)
  } finally {rmSync(dir,{recursive:true,force:true})}
})
test('offline walkthrough',()=>{
  const r=spawnSync(process.execPath,['demo.mjs'],{cwd,encoding:'utf8'})
  assert.equal(r.status,0,r.stderr)
  const out=JSON.parse(r.stdout)
  assert.equal(out.summary.dispatches,0)
  assert.equal(out.readiness.unlocked,false)
  assert.equal(out.cooperation.after,2)
  assert.equal(out.baseline.cases,600)
  assert.equal(out.stop,'budget-stop')
})

test('static graph projection has no private references or active assets',()=>{
  const run=()=>spawnSync(process.execPath,['view.mjs'],{cwd,encoding:'utf8'})
  const a=run(),b=run()
  assert.equal(a.status,0)
  assert.equal(a.stdout,b.stdout)
  assert.match(a.stdout,/default-src 'none'/)
  assert.match(a.stdout,/<em>requires<\/em>/)
  assert.doesNotMatch(a.stdout,/https?:|<script|<iframe|<img|<form|url\(|[a-f0-9]{32}|file:|fetch\(/i)
})
test('default-deny reader, anonymous, false headers, direct and asset routes',async()=>{
  const {default:worker,fixtureReader}=await import('./worker.mjs')
  const counts={schema:'review-counts/1',admissions:0,dispatches:0,events:0,
    totals:{issue:0,lease:0,ack:0,withdraw:0,feedback:0}}
  const grant={verifiedByHost:true,audience:'offline-fixture',principal:'owner-fixture',
    method:'GET',path:'/review',direct:false}
  const make=(host='fixture.invalid',page='/review',method='GET')=>
    new Request('https://'+host+page,{method,headers:{owner:'true'}})
  const reader=fixtureReader(async()=>grant,counts)
  assert.equal((await reader(make())).status,200)
  for (const req of [make('direct.invalid'),make('fixture.invalid','/file'),make('fixture.invalid','/review','POST')])
    assert.equal((await reader(req)).status,404)
  for(const verify of [async()=>null,async()=>{throw Error()},async()=>({...grant,principal:'other'})])
    assert.equal((await fixtureReader(verify,counts)(make())).status,404)
  assert.equal((await worker.fetch(make())).status,404)
})
