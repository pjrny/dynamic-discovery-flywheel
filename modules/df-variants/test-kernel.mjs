import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {randomBytes} from 'node:crypto'
import {sha} from '../df-session/canonical.mjs'
import {sample,returned,pair,finish} from './variants.mjs'
import {split,covered,ratio,trisect} from './engine/rational-splitter.mjs'
import {Kernel,initial,loopStop,ADAPTER_API_VERSION} from './engine/variant-adapter.mjs'
import {replay} from './engine/replay.mjs'
import {nextWidth} from './adapters/fdf-adaptive.mjs'
import {inspect} from './adapters/custom-plugin-loader.mjs'
const [df,fdf]=pair
const build=(t,c=sample(fdf))=>{
  const p=mkdtempSync(join(tmpdir(),'variants-')),key=randomBytes(32),file=join(p,'a.session.sqlite')
  const k=Kernel.init(file,key,c)
  let closed=false
  const end=()=>{if(!closed)k.close();closed=true}
  t.after(()=>{end();rmSync(p,{recursive:true})})
  const reserve=()=>{
    const {head}=k.status(),job=k.planNext(head)
    return [job,k.prepareTask(head,job).head]
  }
  function send(changes={},n){
    const [job,head]=reserve()
    return k.onExecutionEvent(head,{...returned(c,job,changes.status,n),...changes})
  }
  return {file,key,k,c,end,reserve,send}
}
test('fixed and adaptive compare with independently anchored journals',t=>{
  const [a,b]=pair.map(x=>build(t,sample(x)))
  const x=finish(a.k,a.c),y=finish(b.k,b.c)
  const cmp=Kernel.compare(a.k,x.head,b.k,y.head)
  assert.deepEqual(cmp.ranges,[4,3]);assert.equal(cmp.match,true);assert.equal(cmp.q,null)
  assert.throws(()=>Kernel.compare(x,x.head,y,y.head))
  assert.throws(()=>Kernel.compare(a.k,x.head,b.k,x.head))
  assert.throws(()=>Kernel.compare(a.k,x.head,b.k,sha('stale')))
  assert.equal(a.k.planNext(x.head),null)
})
test('all scientific and operational pins bind context',t=>{
  const cfg=sample(df),a=initial(cfg)
  for(const key of Object.keys(cfg.pins)){
    const b=structuredClone(cfg);b.pins[key]=sha('unapproved')
    if(['governance','framework','rubric'].includes(key))assert.throws(()=>initial(b))
    else assert.notEqual(initial(b).context,a.context)
  }
  for(const o of [{excluded:[cfg.case]},{implementation:sha('oops')},{api:'v2'},{hi:Number.MAX_SAFE_INTEGER,lo:Number.MAX_SAFE_INTEGER-1}])
    assert.throws(()=>initial({...cfg,...o}))
})
test('stale, duplicate, unsolicited, and paid work refused',t=>{
  const {k,c,reserve}=build(t)
  const start=k.status().head,[j,h]=reserve(),r=returned(c,j)
  assert.throws(()=>k.prepareTask(start,j))
  assert.throws(()=>k.prepareTask(h,j))
  for(const o of [{externalMicros:1},{job:sha('foreign')},{label:'oops'},{outputs:[]}]){
    assert.throws(()=>k.onExecutionEvent(h,{...r,...o}));assert.equal(k.status().head,h)
  }
  const done=k.onExecutionEvent(h,r)
  assert.throws(()=>k.onExecutionEvent(done.head,r))
  assert.equal(done.checked,32)
})
test('crash after reserve cannot open duplicate job',t=>{
  const {k,c,file,key,reserve,end}=build(t)
  const before=k.status().head,[j,h]=reserve();end()
  assert.throws(()=>Kernel.resume(file,key,before))
  assert.throws(()=>Kernel.resume(file,randomBytes(32),h))
  const resumed=Kernel.resume(file,key,h)
  try{
    assert.equal(resumed.planNext(h),null)
    assert.equal(resumed.onExecutionEvent(h,returned(c,j)).next,32)
  }finally{resumed.close()}
})
test('checked prefix retained, exact suffix union required',t=>{
  const {k,c,send}=build(t)
  const r=send({status:'timeout'},7)
  assert.equal(r.checked,7);assert.equal(k.planNext(r.head).lo,7)
  const a=finish(k,c),b=build(t,sample(df))
  assert.equal(a.root,finish(b.k,b.c).root)
})
test('partial, failed and absent controls have different accounting',t=>{
  for(const status of ['timeout','oom']){
    const r=build(t).send({status,positive:null},5)
    assert.equal(r.checked,0);assert.equal(r.reason,status+'-unverified');assert.equal(r.state,'paused')
  }
  const {k,send}=build(t)
  for(let i=1;i<=3;i++){
    const r=send({status:'control-fail'})
    assert.equal(r.checked,0)
    if(i<3)k.acknowledge(r.head,i,sha('repair'))
    else assert.equal(r.reason,'three-control-failures')
  }
})
test('ordered stop precedence blocks new work',t=>{
  for(const [o,p,n] of [[{status:'policy-stop'},0,0],[{replay:null},0,0],[{signal:'freeze'},1,32],
    [{signal:'probe'},2,32],[{signal:'revoke'},2,32],[{elapsedMs:101},3,32],
    [{signal:'freeze',positive:null},0,0]]){
    const {k,send}=build(t),r=send(o)
    assert.equal(r.priority,p);assert.equal(r.checked,n);assert.equal(k.planNext(r.head),null)
    if(o.signal==='freeze')assert.equal(r.freeze,true)
  }
  assert.equal(build(t,{...sample(df),windowMs:100}).send().reason,'budget')
})
test('loop limits never imply admission',()=>{
  for(const [flat,dampeningG2,horizon,want] of [[1,2,4,'dampening'],[4,0,8,'stagnation'],[0,0,4,'horizon'],[1,0,5,null]])
    assert.equal(loopStop({flat,dampeningG2,horizon,loops:4}),want)
})
test('split arithmetic over 2080 prefixes',()=>{
  for(let hi=2;hi<=65;hi++)for(let done=0;done<=hi-2;done++){
    const d=split({lo:0,hi,done,depth:0})
    assert.ok(covered(done,hi,d.parts));assert.equal(d.parts.length,2)
    assert.throws(()=>covered(done,hi,d.parts.slice().reverse()))
  }
  assert.deepEqual(ratio(0,11),[1,3]);assert.deepEqual(ratio(34,100),[1,6])
  assert.deepEqual(ratio(6,10),[3,10]);assert.deepEqual(ratio(67,100),[1,3])
  assert.deepEqual(trisect([0,1],[1,1])[1].lo,[1,3])
  assert.equal(split({lo:3,hi:8,done:0,depth:4}).state,'DESK_MAX_DEPTH')
})
test('indivisible suffix never counted three times',t=>{
  const r=build(t).send({status:'oom'},31)
  assert.equal(r.reason,'requires-refinement');assert.equal(r.refinement.parts.length,3);assert.equal(r.checked,31)
})
test('strict width thresholds, clamps, outcome blindness',()=>{
  const h=elapsedMs=>({controls:true,timeout:false,elapsedMs})
  assert.deepEqual([9,10,50,51].map(x=>nextWidth(32,h(x))),[64,32,32,16])
  assert.equal(nextWidth(16,h(51)),16);assert.equal(nextWidth(256,h(2)),256)
  assert.throws(()=>nextWidth(32,{...h(0),result:1}))
})
test('undeclared evidence class and arbitrary loader rejected',()=>{
  const meta={api:ADAPTER_API_VERSION,name:'overlay',implementation:sha('code'),version:'0.2.0',
    helpers:[{name:'read',requires:['archive']}],declared_evidence_classes:['control']}
  assert.throws(()=>inspect(meta))
  meta.declared_evidence_classes.push('archive')
  assert.equal(inspect(meta).imported,false)
  assert.throws(()=>inspect({...meta,path:'user-code'}))
})

test('closed-interval archive binds outputs, order, width, health and prior packet',()=>{
  const run=(id,width,next)=>({id:sha(id),lo:1,hi:5,digest:sha([3]),segments:[{
    seq:0,lo:1,hi:5,width,next,health:{elapsedMs:'9.75',controls:true,timeout:false},hits:[3]}]})
  const x={fixed:[run(1,32,32),run(2,32,32)],adaptive:[run(1,32,64),run(2,64,128)]}
  assert.equal(replay(x,sha(x)).match,true)
  assert.throws(()=>replay(x,sha('other')))
  for(const patch of [{width:32},{next:64},{lo:2},{seq:1},{hits:[2]},{hits:[1,1]},{hi:4}]){
    const y=structuredClone(x)
    Object.assign(y.adaptive[1].segments[0],patch)
    assert.throws(()=>replay(y,sha(y)))
  }
  x.adaptive[0].segments[0].hits=[2];x.adaptive[0].digest=sha([2])
  assert.equal(replay(x,sha(x)).match,false)
  x.fixed.reverse();assert.throws(()=>replay(x,sha(x)))
})
