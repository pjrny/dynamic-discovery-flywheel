import test from 'node:test'
import assert from 'node:assert/strict'
import { canonical, sha } from '../../df-kernel/engine/jcs.mjs'
import { fixture, inspect, example, storageControl } from '../cards.mjs'

// Rebuild the hashes on intentionally malformed fixtures. This reaches policy
// checks that would otherwise be masked by the first digest mismatch.
function review(x) {
  const {bundle:{manifest:m,payload,controls},context:c} = x
  m.parent = sha(c.parent)
  m.roster = sha(c.roster)
  m.payload = sha(payload)
  controls.subject = c.approval.manifest = sha(m)
  c.approval.controls = sha(controls)
  return inspect(x.bundle,c)
}
function reject(kind, edit, reason) {
  const x = fixture(kind)
  edit(x.bundle,x.context)
  assert.throws(()=>review(x),reason)
}

test('three generated drops are replayable and cannot activate a job or score',()=>{
  const out = example()
  assert.equal(new Set(Object.values(out).map(r=>r.overlay_sha256)).size,3)
  for (const [kind,r] of Object.entries(out)) {
    const {bundle,context} = fixture(kind)
    const before = canonical({bundle,context})
    assert.deepEqual(r,inspect(bundle,context))
    assert.deepEqual(r,inspect(canonical(bundle),canonical(context)))
    assert.equal(before,canonical({bundle,context}))
    assert.equal(r.state,'review-only')
    assert.equal(r.synthetic,true)
    assert.equal(r.jobs,0)
    assert.equal(r.score,null)
    for (const flag of ['activation','admission','dispatch','nativeComparable']) assert.equal(r[flag],false)
    assert.ok(!JSON.stringify(r).includes('H_'))
  }
})

test('duplicate wire keys, private annotations and extra envelope fields fail',()=>{
  const {bundle,context} = fixture()
  const wire = canonical(bundle).replace('"kind":','"kind":"method","kind":')
  assert.throws(()=>inspect(wire,context),/duplicate-key/)
  reject('shard',b=>{b.payload[0].note='generated'},/fields/)
  reject('method',b=>{b.path='example'},/fields/)
  reject('simulator',(b,c)=>{c.approval.url='example'},/fields/)
})

test('independent pins cover the register, source, payload, cycle, roster, controls and marker',()=>{
  for (const edit of [
    (b,c)=>{c.parent.registry=sha('new')},
    b=>{b.manifest.source_commit=sha('other').slice(0,40)},
    b=>{b.payload.reverse()},
    (b,c)=>{c.cycle=sha('new')},
    (b,c)=>{c.roster.extra.push(sha('extra'))},
    b=>{b.controls.checks[0].elapsed_ms++},
    (b,c)=>{c.synthetic=false}
  ]) {
    const {bundle,context} = fixture()
    edit(bundle,context)
    assert.throws(()=>inspect(bundle,context),/binding/)
  }
})

test('fixed original and cycle policy survive a re-hash',()=>{
  for (const k of ['pool','governance','methods','commit','framework'])
    reject('shard',(b,c)=>{c.parent[k]=sha('unrelated')},/base/)
  reject('method',(b,c)=>{c.phase='active'},/cycle/)
  reject('shard',(b,c)=>{b.manifest.synthetic=c.synthetic=false},/native roster/)
  reject('simulator',b=>{b.manifest.source_commit='0'.repeat(40)},/manifest/)
})

test('rights, attribution, safety, reviewer separation and per-row verification are mandatory',()=>{
  for (const k of ['rights','attribution','safety'])
    reject('shard',(b,c)=>{c.approval[k]='pending'},/review/)
  reject('simulator',(b,c)=>{c.approval.reviewer=c.approval.producer},/review/)
  for (const k of ['novelty','translation','fidelity','oeis'])
    reject('shard',b=>{b.controls.checks[0][k]='unknown'},/row review/)
})

test('roster and batch duplicates, unbound checks and exposed identifiers fail',()=>{
  reject('shard',(b,c)=>{c.roster.native[0]=b.payload[0].statementHash},/duplicate row/)
  reject('shard',(b,c)=>{c.roster.extra.push(b.payload[1].statementHash)},/duplicate row/)
  reject('shard',b=>{b.payload[1].id=b.payload[0].id},/duplicate row/)
  reject('shard',b=>{b.payload[1].statementHash=b.payload[0].statementHash},/duplicate row/)
  reject('shard',b=>{b.controls.checks.reverse()},/row review/)
  reject('shard',b=>{b.controls.checks.pop()},/row count/)
  reject('shard',b=>{b.controls.checks[1].evidence=b.controls.checks[0].evidence},/row review/)
  reject('shard',b=>{b.payload[0].id='title'},/handle/)
})

test('strict source share permits fourteen of a hundred and excludes fifteen',()=>{
  const x=fixture('shard',100)
  const checks=x.bundle.controls.checks
  checks.forEach((r,i)=>{r.oeis=i<14})
  const result=review(x)
  assert.equal(result.count,100)
  assert.equal(result.oeis,14)
  checks[14].oeis=true
  assert.throws(()=>review(x),/OEIS share/)
})

test('bounded G0 must be completed without a counterexample',()=>{
  const x=fixture('shard')
  const g=x.bundle.controls.checks[0]
  g.elapsed_ms=2000
  assert.equal(review(x).count,7)
  for (const n of [0,-1,2.5,2001]) {
    g.elapsed_ms=n
    assert.throws(()=>review(x),/G0/)
  }
  reject('shard',b=>{b.controls.checks[0].probe='counterexample'},/G0/)
})

test('storage control trips an incorrect intermediate trace even when the final state agrees',()=>{
  const pair=storageControl()
  assert.equal(pair.positive.observed,'PASS')
  assert.equal(pair.negative.observed,'CONTROL_FAIL')
  assert.equal(pair.negative.fixture,sha({ticks:[3,4,-2,-8,1],expected:[2,5,7,4,0,1]}))
  for (const kind of ['method','shard','simulator']) {
    reject(kind,b=>{b.controls.pair.positive.observed='CONTROL_FAIL'},/smoke/)
    reject(kind,b=>{b.controls.pair.negative.observed='PASS'},/smoke/)
    reject(kind,b=>{b.controls.pair.negative.fixture=b.controls.pair.positive.fixture},/reused control/)
  }
  reject('simulator',b=>{b.controls.pair.negative.evidence=sha('other')},/generated control/)
  reject('simulator',(b,c)=>{
    c.synthetic=b.manifest.synthetic=false
    b.controls.host.sandbox='isolated'
  },/generated control/)
})

test('simulator cannot change host, interpreter contract, smoke, network or thread limit',()=>{
  for (const [key,value] of Object.entries({network:true,threads:2,sandbox:'bare',wrapper:sha('wrong'),
    lock:sha('wrong'),smoke:sha('wrong'),attestation:null,runtime:0}))
    reject('simulator',b=>{b.controls.host[key]=value},/host|digest/)
  reject('method',b=>{b.payload.wrapper='run-me'},/digest/)
})

test('only known method and guard pairs can be proposed',()=>{
  for (const slot of ['M6','custom','__proto__','M4'])
    reject('method',b=>{b.payload.slot=slot},/parent slot/)
  for (const [slot,guard] of [['M1','exact-evaluator'],['M4','independent-filter'],
    ['M5','held-out-data'],['M7','exact-evaluator']]) {
    const x=fixture('method')
    Object.assign(x.bundle.payload,{slot,guard})
    assert.equal(review(x).slot,slot)
  }
})

test('M2 and M3 are descriptors with no simulator or measurement authority',()=>{
  for (const [slot,guard] of [['M2','lookup-only'],['M3','deferred']]) {
    const x=fixture('method')
    Object.assign(x.bundle.payload,{slot,guard,mode:'descriptor',wrapper:null,lock:null,smoke:null})
    assert.throws(()=>review(x),/restricted slot/)
    Object.assign(x.bundle.controls,{host:null,pair:null,reading:null,guard_evidence:null})
    assert.equal(review(x).state,'descriptor-only')
    x.bundle.manifest.kind='simulator'
    assert.throws(()=>review(x),/restricted slot/)
  }
})

test('no invented exact margin, no completeness claim without its certificate',()=>{
  reject('method',b=>{b.controls.reading.threshold=1},/fields/)
  reject('method',b=>{b.controls.reading.coverage='bound'},/digest/)
  reject('method',b=>{b.controls.reading.certificate=sha('unrelated')},/sample certificate/)
  const x=fixture('method')
  for (const coverage of ['bound','sieve']) {
    Object.assign(x.bundle.controls.reading,{coverage,certificate:sha(coverage)})
    const r=review(x)
    assert.equal(r.coverage,coverage)
    assert.ok(!('margin_orders' in r))
  }
})

function measured(family='SIM',metric_class='statistic_bearing') {
  const x=fixture('simulator')
  Object.assign(x.context.parent,{family,metric_class})
  Object.assign(x.bundle.payload,{slot:'M5',guard:'held-out-data',metric_class,mode:'statistic'})
  Object.assign(x.bundle.controls.reading,{statistic:0.01,threshold:0.001})
  return x
}

test('statistic pair is record-only, including zero statistic and hybrid family',()=>{
  for (const x of [measured(),measured('OPT','hybrid_bound_exact')]) {
    const r=review(x)
    assert.equal(r.margin_orders,1)
    assert.equal(r.score,null)
    x.bundle.controls.reading.statistic=0
    assert.equal(review(x).margin_orders,null)
    delete x.bundle.controls.reading.threshold
    assert.throws(()=>review(x),/fields/)
  }
})

test('class mismatch, desk entry, wrong guard and inflated continuous coverage fail',()=>{
  reject('method',(b,c)=>{c.parent.family='DESK'},/math family/)
  reject('method',b=>{b.payload.metric_class='statistic_bearing'},/metric mismatch/)
  const x=measured()
  x.bundle.controls.reading.coverage='sieve'
  assert.throws(()=>review(x),/coverage/)
  x.bundle.controls.reading.coverage='sampled'
  Object.assign(x.bundle.payload,{slot:'M7',guard:'exact-evaluator'})
  assert.throws(()=>review(x),/measurement/)
})
