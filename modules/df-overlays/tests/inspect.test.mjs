import { test } from 'node:test'
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { mkdtempDisposableSync, writeFileSync } from 'node:fs'
import { fixture as card } from '../cards.mjs'
import { fixture as review } from '../review.mjs'
import { project, premiseFixture } from '../premise.mjs'
import { sha } from '../../df-kernel/engine/jcs.mjs'

function call(t, ...args) {
  const folder=mkdtempDisposableSync(join(tmpdir(),'df-in-'))
  t.after(()=>folder.remove())
  const cmd=fileURLToPath(new URL('../inspect.mjs',import.meta.url))
  const files=args.slice(1).map((x,i)=>{
    const p=join(folder.path,i+'.json')
    writeFileSync(p,typeof x==='string'?x:JSON.stringify(x))
    return p
  })
  const p=spawnSync(process.execPath,[cmd,args[0],...files],{encoding:'utf8',timeout:15000})
  if (p.status===0) return JSON.parse(p.stdout)
  assert.equal(p.status,2)
  assert.equal(p.stdout,'')
  assert.deepEqual(JSON.parse(p.stderr),{state:'held',dispatch:false,admission:false,activation:false})
  return null
}

test('offline demonstration binds inputs without a job',t=>{
  const x=call(t,'example')
  assert.equal(x.cards.shard.count,100)
  assert.equal(x.jobs,0)
  assert.equal(x.admission||x.activation||x.dispatch,false)
  assert.equal(x.review.stages,6)
})
test('read two files for all three inspectors without credentials',t=>{
  const {bundle,context}=card('simulator')
  assert.equal(call(t,'card',bundle,context).state,'review-only')
  const {input,pins}=review()
  assert.equal(call(t,'review',input,pins).state,'review-only')
  const {overlay,pins:p}=project(premiseFixture(),Buffer.from(sha('test-only'),'hex'))
  assert.equal(call(t,'premise',overlay,p).state,'conditional-review')
})
test('refuse malformed, repeated or unexpected input without echoing it',t=>{
  assert.equal(call(t,'card','{"sample":true,"sample":false}',{}),null)
  assert.equal(call(t,'activate',{},{}),null)
  assert.equal(call(t,'example',{}),null)
  assert.equal(call(t,'review',{value:'do-not-echo'},{}),null)
  assert.equal(call(t,'card','x'.repeat(1048577),{}),null)
})
