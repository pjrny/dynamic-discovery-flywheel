import { test } from 'node:test'
import assert from 'node:assert/strict'
import { sha } from '../../df-kernel/engine/jcs.mjs'
import { handles, inspectPremise, project, premiseFixture, vocabulary } from '../premise.mjs'

const key=Buffer.from(sha('example-only'),'hex')
const draft=premiseFixture()
test('finite conditional scope is checked, no admission or unconditional comparison',()=>{
  const {overlay,pins,report}=project(draft,key)
  assert.equal(report.tested,4)
  assert.equal(report.excluded,1)
  assert.equal(report.state,'conditional-review')
  assert.notEqual(report.parent,report.profile)
  assert.deepEqual(inspectPremise(JSON.stringify(overlay),pins),report)
  assert.equal(report.score,null)
  assert.equal(report.sameContext||report.dispatch||report.activation||report.admission,false)
  for(const privateValue of [draft.source,draft.object,draft.invariant,key.toString('hex')])
    assert(!JSON.stringify(overlay).includes(privateValue))
})
test('historical labels parse for display only, new assignments are scoped',()=>{
  for(const v of ['OBJ_1','INV_64','MAP_9']) assert.equal(vocabulary(v),'legacy64')
  for(const v of ['OBJ_0','OBJ_65','INV_01','MAP_aabb','INV_00000000000G']) assert.throws(()=>vocabulary(v))
  const {overlay,pins}=project(draft,key)
  assert.equal(vocabulary(overlay.object),'epoch48')
  overlay.object='OBJ_1'
  assert.throws(()=>inspectPremise(overlay,{...pins,overlay:sha(overlay)}))
  assert.throws(()=>handles(Buffer.alloc(32),draft.epoch,[{kind:'OBJ',id:draft.object}]))
})
test('ten thousand distinct generated labels, stable duplicates and separate epochs',()=>{
  const items=Array.from({length:10000},(_,k)=>({kind:'OBJ',id:sha(['generated',k])}))
  const a=handles(key,draft.epoch,items)
  assert.equal(new Set(a).size,items.length)
  assert.deepEqual(handles(key,draft.epoch,[items[1],items[1]]),[a[1],a[1]])
  assert.notEqual(handles(key,sha('new'),[items[1]])[0],a[1])
})
test('stale approvals, identities, different scope and malformed expressions stop',()=>{
  const {overlay,pins}=project(draft,key)
  for(const k of Object.keys(pins))assert.throws(()=>inspectPremise(overlay,{...pins,[k]:sha(k)}))
  for(const bad of [{...draft,author:'X'},{...draft,premises:[['eval','x',0]]}])
    assert.throws(()=>project(bad,key))
  const bad={...overlay,title:'unapproved'}
  assert.throws(()=>inspectPremise(bad,{...pins,overlay:sha(bad)}))
  overlay.task.domain.pop()
  assert.throws(()=>inspectPremise(overlay,pins))
})
test('negative controls must trip and counterexamples remain visible',()=>{
  const d=premiseFixture()
  d.controls[0].consequence=false
  assert.equal(project(d,key).report.reason,'control-failed')
  const e=premiseFixture()
  e.consequence=['<=',['*','x','x'],9]
  assert.equal(project(e,key).report.state,'counterexample-review')
  e.controls.pop()
  assert.equal(project(e,key).report.reason,'incomplete-controls')
})
