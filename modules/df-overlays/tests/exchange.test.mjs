import assert from 'node:assert/strict'
import { test } from 'node:test'
import { createHash } from 'node:crypto'
import { linkSync, mkdirSync, mkdtempDisposableSync, readFileSync, readdirSync, realpathSync,
  symlinkSync, unlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { canonical, sha } from '../../df-kernel/engine/jcs.mjs'
import { diagnoseTiles, exposureHead, nativeShard, readPages, telemetryPages,
  tilePlan, writeShard } from '../exchange.mjs'

const pool = '51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0'
const runId = sha('generated-run')
const hash = s => createHash('sha256').update(s).digest('hex')
const header = 'pool_id,verdict,q,completeness_tag,margin_statistic,margin_threshold,evaluator_family,framework_version,artefact_ref'
function row(i=1) {
  return {pool_id:'Z'+i,verdict:'PARK',q:0.25,completeness_tag:'sampled',
    margin_statistic:'',margin_threshold:'',evaluator_family:'ENUM',
    framework_version:'fw-2026-12-09-r2',artefact_ref:'artifacts/'+sha(['generated',i])+'.json'}
}
const input = (rows=[row()]) => ({pool,nonce:runId,context:sha('control'),rows})
function sandbox(t) {
  const folder = mkdtempDisposableSync(join(tmpdir(),'shards-'))
  t.after(() => folder.remove())
  return realpathSync.native(folder.path)
}
test('strict native header, reproducible order and digest, zero distinct from no score', () => {
  const desk = {...row(2),verdict:'DESK',q:null,completeness_tag:'n/a',evaluator_family:'DESK'}
  const scored = {...row(),q:0}
  const r = nativeShard(input([desk,scored]))
  assert.deepEqual(r,nativeShard(input([scored,desk])))
  assert.equal(r.csv,header+'\nZ1,PARK,0,sampled,,,ENUM,fw-2026-12-09-r2,'+scored.artefact_ref+
    '\nZ2,DESK,,n/a,,,DESK,fw-2026-12-09-r2,'+desk.artefact_ref+'\n')
  assert.equal(r.sha256,hash(r.csv))
  assert.equal(r.verification,'UNVERIFIED')
  assert.equal(r.nativeExchangeOpen,false)
  assert.equal(r.admission,false)
})
test('optional effort column requires a uniform row shape', () => {
  const sample = {...row(),run_count:3,margin_statistic:-0.3,margin_threshold:0.8,evaluator_family:'SIM'}
  const rows = nativeShard(input([sample])).csv.split('\n')
  assert.equal(rows[0],header+',run_count')
  assert.ok(rows[1].endsWith(',3'))
  assert.throws(()=>nativeShard(input([sample,row(2)])))
  assert.throws(()=>nativeShard(input([row(2),sample])))
})
test('no grade drift, private columns, mismatched pins, duplicate ids, formulas or unpaired margins', () => {
  for (const v of [{pool_id:'=9'},{verdict:'KILL'},{q:null},{q:0.75},{q:'0'},{run_count:-1},
    {run_count:1.1},{verdict:'DESK'},{evaluator_family:'DESK'},{completeness_tag:'n/a'},
    {evaluator_family:'SIM',completeness_tag:'sieve'},{margin_threshold:1},
    {margin_statistic:1,margin_threshold:2},{framework_version:'other'},{cost:1},{note:'hidden'},
    {artefact_ref:'../vault'},{artefact_ref:'artifacts/'+runId+'.json\n'},{artefact_ref:'=cmd'},
    {artefact_ref:'https://example.invalid/record'}]) {
    assert.throws(()=>nativeShard(input([{...row(),...v}])))
  }
  assert.throws(()=>nativeShard(input([row(),row()])))
  assert.throws(()=>nativeShard({...input(),pool:runId}))
  assert.throws(()=>nativeShard({...input(),nonce:'../other'}))
  assert.throws(()=>nativeShard({...input(),status:'cleared'}))
  assert.throws(()=>nativeShard(input([])))
  const v = row()
  Object.defineProperty(v,'q',{get:()=>assert.fail('getter executed')})
  assert.throws(()=>nativeShard(input([v])), TypeError)
})
test('separate run files are immutable through the API and retries never rewrite', t => {
  const root = sandbox(t)
  const first = writeShard(root,input())
  assert.equal(first.duplicate,false)
  assert.equal(first.path,'exchange/runs/'+first.runId+'.csv')
  assert.equal(writeShard(root,input()).duplicate,true)
  assert.throws(()=>writeShard(root,input([{...row(),q:0.5}])),/conflict/)
  assert.equal(hash(readFileSync(join(root,first.path))),first.sha256)
  const second = writeShard(root,{...input(),nonce:sha('second')})
  assert.notEqual(first.runId,second.runId)
  assert.equal(readdirSync(join(root,'exchange','runs')).length,2)
})
test('reject a replaced file, relative destinations, hardlinks and redirected directories', t => {
  const root = sandbox(t)
  assert.throws(()=>writeShard('.',input()))
  const original = writeShard(root,input())
  const path = join(root,original.path)
  const alias = join(root,'alias')
  linkSync(path,alias)
  assert.throws(()=>writeShard(root,input()),/conflict/)
  unlinkSync(alias)
  writeFileSync(path,'tampered')
  assert.throws(()=>writeShard(root,input()),/conflict/)
  assert.equal(readFileSync(path,'utf8'),'tampered')
  const other = join(root,'other')
  mkdirSync(other)
  symlinkSync(join(root,'exchange'),join(other,'exchange'),process.platform==='win32'?'junction':'dir')
  assert.throws(()=>writeShard(other,input()),/unsafe-directory/)
})

function counters(n=600,u=1) {
  return {runId,rows:Array.from({length:n},(_,i)=>({batch:i+u,family:'GRAPHON',checked:u,
    held:u,deferred:u,withdrawn:u,controlsFailed:u,total:5*u}))}
}
function envelope(data) {
  const body = canonical(data)
  return {idempotencyKey:hash(body),body}
}
test('600 generated counter groups page under both independent wire limits', () => {
  for (const [u,size] of [[1,32],[100000,27]]) {
    const batch = counters(600,u)
    const r = telemetryPages(batch)
    assert.equal(JSON.parse(r.pages[0].body).rows.length,size)
    for (const p of r.pages) {
      assert.ok(Buffer.byteLength(p.body,'utf8')<=4096)
      assert.ok(JSON.parse(p.body).rows.length<=32)
      assert.equal(hash(p.body),p.idempotencyKey)
      assert.equal(canonical(JSON.parse(p.body)),p.body)
    }
    const received = readPages([...r.pages].reverse(),r.report)
    assert.deepEqual(received.rows,batch.rows)
    assert.equal(received.admission,false)
    assert.equal(received.release,'REVIEW_REQUIRED')
  }
})
test('out-of-order retries dedupe at both boundaries, conflicting totals fail', () => {
  const batch = counters(44)
  const r = telemetryPages(batch)
  const dupes = {...batch,rows:[...batch.rows,batch.rows[5]].reverse()}
  assert.deepEqual(telemetryPages(dupes),r)
  const replay = readPages([...r.pages,r.pages[0]],r.report)
  assert.equal(replay.retries,1)
  assert.deepEqual(replay.rows,batch.rows)
  dupes.rows[0] = {...dupes.rows[0],held:0,deferred:2}
  assert.throws(()=>telemetryPages(dupes), /summary-conflict/)
  const changed = JSON.parse(r.pages[0].body)
  changed.rows[0].checked++
  assert.throws(()=>readPages([...r.pages,envelope(changed)],r.report), /page-conflict/)
})
test('incomplete, oversize, id drift and rebatched pages fail even after rehashing', () => {
  const {pages,report} = telemetryPages(counters(50))
  const [a,b] = pages.map(p=>JSON.parse(p.body))
  assert.throws(()=>readPages([pages[0]],report))
  assert.throws(()=>readPages(pages,sha('different')))
  assert.throws(()=>readPages([{...pages[0],body:pages[0].body+' '}],report))
  assert.throws(()=>readPages([envelope({...a,runId:sha('fake')}),pages[1]],report))
  assert.throws(()=>readPages([envelope({...a,note:'📦'.repeat(1100)})],report),/wire-digest/)
  assert.throws(()=>readPages([envelope({...a,rows:[...a.rows,a.rows[0]]})],report),/row-count/)
  b.rows.unshift(a.rows.pop())
  assert.throws(()=>readPages([envelope(a),envelope(b)],report),/incomplete-or-changed/)
})
test('counters have no slots for notes, pool ids or incorrect accounting', () => {
  const x = counters(1)
  for (const change of [{family:'title'},{batch:'1'},{total:0},{held:-1},{q:0},{pool_id:'Z1'},
    {held:0.5,deferred:1.5},{note:'hidden'},{controlsFailed:1,dispatch:true}]) {
    assert.throws(()=>telemetryPages({runId,rows:[{...x.rows[0],...change}]}))
  }
  assert.throws(()=>telemetryPages({...x,runId:'private'}))
})

function cohort() {
  return {runId, members:Array.from({length:191},(_,i)=>({
    unit:sha(['opaque',i]),family:i<105?'ENUM':i<171?'ALG':i<190?'SIEVE':'OPT'}))}
}
test('prospective 191 layout is deterministic, family-stratified and covers every unit once', () => {
  const x = cohort()
  const result = tilePlan(x)
  assert.deepEqual(result,tilePlan({...x,members:[...x.members].reverse()}))
  assert.deepEqual(result.tiles.map(t=>t.units.length),[24,24,24,24,24,24,24,23])
  assert.deepEqual(result.tiles.flatMap(t=>t.units).sort(),x.members.map(m=>m.unit).sort())
  for (const family of new Set(x.members.map(m=>m.family))) {
    const roster = new Set(x.members.filter(m=>m.family===family).map(m=>m.unit))
    const counts = result.tiles.map(t=>t.units.filter(u=>roster.has(u)).length)
    assert.ok(Math.max(...counts)-Math.min(...counts)<=1)
  }
  assert.equal(result.nativeExchangeOpen,false)
  assert.ok(!canonical(result).includes('ENUM'))
})
test('a pilot, different treatment, extra identity or duplicate member cannot stand in for this layout', () => {
  const x = cohort()
  for (const n of [100,128,190]) assert.throws(()=>tilePlan({...x,members:x.members.slice(0,n)}))
  for (const v of [{unit:x.members[1].unit},{unit:'human'},{family:'unknown'},{identity:'owner'}]) {
    assert.throws(()=>tilePlan({...x,members:[{...x.members[0],...v},...x.members.slice(1)]}))
  }
  const {plan} = tilePlan(x)
  const y = {...x,runId:sha('other')}
  assert.notEqual(plan,tilePlan(y).plan)
  assert.throws(()=>diagnoseTiles(y,plan,[],exposureHead(plan,[]),'sealed'))
})
const observation = (tile,status,n) => ({tile,status,proof:sha(['generated',n])})
test('local exposure is sticky and separate from study-wide restrictions', () => {
  const x = cohort()
  const {plan} = tilePlan(x)
  const events = [observation(2,'exposed',1),observation(3,'sealed',2),observation(2,'sealed',3)]
  const r = diagnoseTiles(x,plan,events,exposureHead(plan,events),'sealed')
  assert.equal(r.study,'TAINTED_ANALYSIS_ONLY')
  assert.deepEqual(r.states.slice(0,3).map(s=>s.status),['unseen','tainted','sealed-observation'])
  assert.equal(r.independent,false)
  assert.equal(r.nativeExchangeOpen,false)
  assert.equal(r.admission,false)
})
test('no observations, unknown exposure, global taint and a fully sealed layout never authorize release', () => {
  const x = cohort()
  const {plan} = tilePlan(x)
  const all = Array.from({length:8},(_,i)=>observation(i+1,'sealed',i))
  for (const [events,prior,want] of [[[],'sealed','UNVERIFIED'],[all,'sealed','UNVERIFIED'],
    [all,'TAINTED_ANALYSIS_ONLY','TAINTED_ANALYSIS_ONLY'],[[observation(1,'unknown',9)],'sealed','TAINTED_ANALYSIS_ONLY']]) {
    const r = diagnoseTiles(x,plan,events,exposureHead(plan,events),prior)
    assert.equal(r.study,want)
    assert.equal(r.nativeExchangeOpen,false)
    assert.equal(r.independent,false)
  }
})
test('exposure history binds order, run and proof, rejecting deletion and replay', () => {
  const x = cohort()
  const {plan} = tilePlan(x)
  const events = [observation(2,'unknown',1),observation(3,'sealed',2)]
  const head = exposureHead(plan,events)
  for (const altered of [events.slice(1),[...events].reverse(),[...events,events[0]]]) {
    assert.throws(()=>diagnoseTiles(x,plan,altered,head,'sealed'))
  }
  assert.throws(()=>exposureHead(plan,[observation(9,'sealed',5)]))
  assert.throws(()=>diagnoseTiles(x,plan,events,head,'clear'))
})
