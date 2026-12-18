// Five peripheral checks. Time the whole file on a specific host before setting a limit.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { sha } from '../../df-kernel/engine/jcs.mjs'
import { nativeShard, telemetryPages, readPages, tilePlan, exposureHead, diagnoseTiles } from '../exchange.mjs'
import { project, premiseFixture, vocabulary } from '../premise.mjs'
import { fixture, review } from '../review.mjs'

const runId=sha('sample')
test('per-run contribution and byte-bounded retry-safe pages',()=>{
  const pool='51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0'
  const row={pool_id:'Z1',verdict:'DESK',q:null,completeness_tag:'n/a',margin_statistic:'',
    margin_threshold:'',evaluator_family:'DESK',framework_version:'fw-2026-12-09-r2',
    artefact_ref:'artifacts/'+sha('example')+'.json'}
  const contribution=nonce=>nativeShard({nonce,pool,context:sha('generated'),rows:[row]})
  assert.notEqual(contribution(runId).path,contribution(sha('other')).path)
  assert.equal(contribution(runId).admission,false)
  const rows=Array.from({length:191},(_,i)=>({family:'ENUM',batch:i+1,checked:1,held:0,
    withdrawn:0,controlsFailed:0,deferred:0,total:1}))
  const {pages,report}=telemetryPages({runId,rows})
  for (const page of pages) {
    assert(Buffer.byteLength(page.body)<=4096)
    assert(JSON.parse(page.body).rows.length<=32)
  }
  assert.deepEqual(readPages([pages[1],...pages],report).rows,rows)
})

test('tile-specific exposure never grants an independent unlock',()=>{
  const group={runId,members:Array.from({length:191},(_,i)=>({unit:sha(i),family:i%2?'ENUM':'SIM'}))}
  const {tiles,plan}=tilePlan(group)
  assert.deepEqual(tiles.map(t=>t.units.length),[24,24,24,24,24,24,24,23])
  const history=[{tile:3,status:'exposed',proof:sha('signed-receipt')}]
  const status=diagnoseTiles(group,plan,history,exposureHead(plan,history),'sealed')
  assert.equal(status.states.filter(t=>t.status==='tainted').length,1)
  assert.equal(status.study,'TAINTED_ANALYSIS_ONLY')
  assert.equal(status.nativeExchangeOpen,false)
})

test('scoped tokens survive the original premise adapter without a metadata field',()=>{
  const {overlay,report}=project(premiseFixture(),Buffer.from(sha('sample-key'),'hex'))
  assert.equal(vocabulary(overlay.invariant),'epoch48')
  assert.equal(vocabulary(overlay.object),'epoch48')
  assert.equal(report.state,'conditional-review')
  assert.equal(report.sameContext,false)
})

test('a dispatch gap blocks paired evaluation and replay progression',()=>{
  const {input,pins}=fixture()
  const id=input.plan.order[1]
  const events=input.release.arrivals
  const key=Object.keys(events[0]).find(k=>events.some(e=>e[k]===id))
  assert(key)
  input.release.arrivals=events.filter(e=>e[key]!==id)
  const out=review(input,{...pins,release:sha(input.release)})
  assert.equal(out.order.checked,1)
  assert.equal(out.order.state,'hold')
  assert.equal(out.paired.nativeThresholdMet,null)
  assert.equal(out.promotion,false)
})

test('a known edge cannot count as paired discovery',()=>{
  const {input,pins}=fixture()
  for (const row of input.release.edges) row.fixed=[...row.candidate]
  const out=review(input,{...pins,release:sha(input.release)})
  assert.equal(out.paired.stricterDirections[3],false)
  assert.equal(out.state,'hold')
  assert.equal(out.activation,false)
})
