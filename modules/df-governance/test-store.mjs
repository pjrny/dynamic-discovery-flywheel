import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync,readFileSync} from 'node:fs'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {randomBytes} from 'node:crypto'
import {DatabaseSync} from 'node:sqlite'
import {sample,demo} from './example.mjs'
import {ReviewStore,studyContext} from './engine/review-store.mjs'
import {fingerprint} from './engine/promotion-gate.mjs'
import {sha} from '../df-session/canonical.mjs'

function build(t,init=sample()){
  const dir=mkdtempSync(join(tmpdir(),'review-')),key=randomBytes(32),file=join(dir,'test.review.sqlite')
  const db=ReviewStore.create(file,key,studyContext(init.plan))
  t.after(()=>{db.close();rmSync(dir,{recursive:true})})
  return {db,key,file,init,...db.status()}
}
function entry(record,action='ADD',parents=[]){
  return {record:sha(record),action,parents:parents.map(sha),sealed:sha('opaque')}
}
test('synthetic closed example survives recovery without decision eligibility',()=>{
  assert.deepEqual(demo(),{synthetic:true,rows:32,thresholdMet:true,eligibleForDecision:false,activation:false,admission:false})
})
test('reviewer cannot switch study or resubmit a closure',t=>{
  const {db,head,context,init}=build(t)
  assert.throws(()=>db.evaluate(head,context,{...init,sampleHash:sha('mismatch')}))
  assert.throws(()=>db.evaluate(head,sha('other'),init))
  assert.throws(()=>db.evaluate(head,context,init,{plan:init.planHash,sample:init.sampleHash}))
  assert.equal(db.status().head,head)
  const done=db.evaluate(head,context,init)
  assert.throws(()=>db.evaluate(done.head,context,init))
  assert.equal(db.status().head,done.head)
})
test('synthetic substitution exercises other lane only with both external anchors',t=>{
  const init=sample()
  init.plan.synthetic=false
  init.planHash=init.sample.planHash=fingerprint(init.plan)
  init.sample.release='approved-development'
  init.sampleHash=fingerprint(init.sample)
  const {db,head,context}=build(t,init)
  const anchors={plan:init.planHash,sample:init.sampleHash}
  assert.throws(()=>db.evaluate(head,context,init))
  assert.throws(()=>db.evaluate(head,context,init,{...anchors,sample:sha('changed')}))
  const saved=db.evaluate(head,context,init,anchors)
  assert.equal(saved.eligible_for_decision,true)
  assert.equal(db.inspect(saved.head).rows.at(-1).eligible_for_decision,1)
  assert.equal(saved.activation,false)
})
test('changed original and mid-cycle results are refused',t=>{
  const {db,head,context,init}=build(t)
  assert.throws(()=>studyContext({...init.plan,context:{...init.plan.context,rubric:sha(1)}}))
  init.sample.active_cycle=true;init.sampleHash=fingerprint(init.sample)
  assert.throws(()=>db.evaluate(head,context,init))
  assert.equal(db.status().events,0)
})
test('errors are typed, only hashes accepted, stable on stale write',t=>{
  const {db,head,file,key}=build(t)
  const marker='hidden-value-in-source'
  const saved=db.issue(head,'taxonomy',sha(marker),'unknown')
  assert.throws(()=>db.issue(saved.head,'ledger',marker,'policy'))
  assert.throws(()=>db.issue(saved.head,'taxonomy',sha(marker),marker))
  assert.throws(()=>db.issue(head,'ledger',sha(marker),'policy'))
  const end=db.issue(saved.head,'ledger',sha(marker),'context')
  assert.deepEqual(db.inspect(end.head).rows.slice(1).map(r=>r.issue),['unknown','context'])
  db.close()
  assert.equal(readFileSync(file).includes(Buffer.from(marker)),false)
  assert.throws(()=>ReviewStore.resume(file,key,saved.head))
  assert.throws(()=>ReviewStore.resume(file,randomBytes(32),end.head))
  const backup=ReviewStore.resume(file,key,end.head)
  try{assert.equal(backup.status().events,2)}finally{backup.close()}
})
test('correction and exclusion append, multi-record failure rolls back',t=>{
  const {db,head}=build(t)
  const first=db.revisions(head,[entry('a'),entry('b')])
  assert.throws(()=>db.revisions(first.head,[entry('c','SUPERSEDE',['a','b']),entry('d','CORRECT',['a'])]))
  assert.equal(db.status().activeRecords,2)
  const m=db.revisions(first.head,[entry('c','SUPERSEDE',['a','b']),entry('e','EXCLUDE',['c'])])
  const v=db.inspect(m.head).versions
  assert.equal(m.activeRecords,0);assert.equal(v.size,4)
  assert.deepEqual([...v.values()].map(x=>x.status),['superseded','superseded','retracted','excluded'])
  assert.throws(()=>db.revisions(m.head,[entry('x','CORRECT',['e'])]))
})
test('branch parent must exist and child cannot be replaced',t=>{
  const {db,head}=build(t)
  const d={kind:'conditional_paper',parent:db.inspect(head).pins.assumptions,branch:sha(9),evidence:sha(8)}
  assert.throws(()=>db.branch(head,{...d,parent:sha(1)}))
  const saved=db.branch(head,d)
  assert.throws(()=>db.branch(saved.head,d))
  assert.equal(db.status().branches,1)
})
test('schema, active flags and replace bypass refused',t=>{
  const {db,file,head,init,context}=build(t)
  const saved=db.evaluate(head,context,init)
  db.close()
  const edit=new DatabaseSync(file)
  try{
    edit.exec('PRAGMA recursive_triggers=OFF')
    assert.throws(()=>edit.exec('DELETE FROM review_events'))
    assert.throws(()=>edit.exec('UPDATE promotion_evaluations SET activation=1'))
    assert.throws(()=>edit.exec('INSERT OR REPLACE INTO review_events SELECT * FROM review_events'))
    assert.throws(()=>edit.exec('INSERT OR REPLACE INTO registry_pins SELECT * FROM registry_pins'))
    assert.equal(edit.prepare('SELECT head FROM review_log ORDER BY seq DESC').get().head,saved.head)
  }finally{edit.close()}
})
test('unauthorized schema drift is detected even at a valid head',t=>{
  const {db,key,file,head}=build(t)
  db.close()
  const other=new DatabaseSync(file)
  try{other.exec('DROP TRIGGER review_events_delete')}finally{other.close()}
  assert.throws(()=>ReviewStore.resume(file,key,head))
})
