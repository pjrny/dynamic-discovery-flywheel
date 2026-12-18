import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,rmSync,mkdtempSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {DatabaseSync} from 'node:sqlite'
import {runInNewContext} from 'node:vm'
import {canonical,parse,pin,checkedBytes,sha,plan,delta,split,original,originalHash,minimize,hint,preflight,membership,variants} from './core.mjs'
import {Journal} from './journal.mjs'
import {translate,registryId,inspectRow,closure,design,intake,verifyReport} from './review.mjs'
import {edgeSummary,routeView,counts} from './ports.mjs'

const cwd=fileURLToPath(new URL('.',import.meta.url))
const context=pin('fixture')
const profile={variant:'fdf-adaptive',transport:'portable',placement:'local',cadence:'manual'}
const target={start:0,end:8,width:4,depth:0,method:'M1',family:'ENUM',context}
const a=plan(profile,target), b=plan(profile,{...target,start:8,end:16})
const receipt={source:a.id,target:b.id,witness:pin('checked'),width:2,sequence:1,status:'checked',lane:'cooperative'}
const request={lane:'3A',history:0,control:'pass',intent:'check',state:'open',relation:'requires',
  evidence:pin('evidence'),policy:originalHash,deadline:40,revoked:false}
function local(t){
  const dir=mkdtempSync(join(tmpdir(),'review-'))
  const file=join(dir,'db.review.sqlite')
  t.handles=[]
  t.after(()=>{
    for (const db of t.handles) db.close()
    rmSync(dir,{recursive:true,force:true})
  })
  return file
}
function open(t,path=':memory:',expected=null) {
  const j=new Journal(path,expected)
  if(t.handles) t.handles.push(j)
  else t.after(()=>j.close())
  return j
}
test('public baseline and historical examples',()=>{
  assert.equal(original().cases,600)
  assert.equal(original().families,12)
  assert.deepEqual(verifyReport().result.map(r=>r.reported),[118784,218348])
})
test('canonical integer subset with Python reference',()=>{
  for (const x of [request,profile,{a:[true,false,null,-42,'quote " slash /']},b]) {
    const py=spawnSync(process.env.DDF_PYTHON||'python',['-I','-B','-S','adapter.py'],
      {cwd,input:canonical(x),encoding:'utf8'})
    assert.equal(py.status,0);assert.equal(py.stdout.trim(),pin(x))
  }
  for(const v of ['-0','{"x":0,"x":0}','{"a":1.5}','["\\u00aa"]','9007199254740992']) {
    assert.throws(()=>parse(v))
    assert.equal(spawnSync(process.env.DDF_PYTHON||'python',['-I','-B','-S','adapter.py'],{cwd,input:v}).status,2)
  }
})
for(const name of variants.slice(0,-1)) test('plan '+name,()=>{
  assert.equal(plan({...profile,variant:name},target).dispatch,false)
})
test('fail closed on plugin or locked methods',()=>{
  assert.throws(()=>plan({...profile,variant:'custom-plugin'},target))
  for(const method of ['M2','M3','M6','NEW']) assert.throws(()=>plan(profile,{...target,method}))
  assert.throws(()=>plan(profile,{...target,family:'DESK'}))
})
test('integer partitions conserve domain without rounding a probability',()=>{
  for(const n of [2,3])for(const end of [9,13,63,Number.MAX_SAFE_INTEGER]){
    const s=split(end-8,end,n)
    assert.equal(s[0].start,end-8);assert.equal(s.at(-1).end,end)
    s.forEach((x,i)=>{assert.deepEqual(x.mass,[1,n]);if(i)assert.equal(x.start,s[i-1].end)})
  }
  assert.throws(()=>split(0,2,3))
})
for(const field of ['axiom','scope','method'])test('one immutable delta '+field,()=>{
  const base=Object.freeze({axiom:pin('a'),scope:pin('s'),method:pin('m'),depth:0,authority:'fixed'})
  const c={field,from:base[field],to:pin('other')}
  const d=delta(base,c)
  assert.equal(d.parent,pin(base));assert.equal(d.agreement,false)
  assert.throws(()=>delta(d.profile,c));assert.throws(()=>delta(base,{...c,to:base[field]}))
  assert.throws(()=>delta(base,{...c,field:'governance'}))
})
test('hint limited to chunk, persisted once, no propagation across arms',t=>{
  const j=open(t)
  const x=j.adjust(a,b,receipt,0)
  assert.deepEqual(x.next.target,{...b.target,width:2});assert.equal(x.independent,false)
  assert.throws(()=>j.adjust(a,b,receipt,1))
  for(const r of [{width:1},{width:9},{lane:'blind'},{status:'withdrawn'},{source:b.id},{witness:null}]){
    assert.throws(()=>hint(a,b,{...receipt,...r}))
  }
  const other=plan(profile,{...b.target,context:pin('other')})
  assert.throws(()=>hint(a,other,{...receipt,target:other.id}))
  assert.equal(j.audit().count,1)
})
const ok={provider:'none',cost:0,model:null,controls:'pass',scope:'cleared',funds:0,
  frozen:false,fidelity:'pass',remaining:2,flatCycles:0}
for(const [field,v] of Object.entries({provider:'external',cost:1,funds:1,controls:'fail',
  scope:'unknown',model:'paid',frozen:true,fidelity:'missing',remaining:0,flatCycles:4}))
  test('stop for '+field,()=>assert.notEqual(preflight({...ok,[field]:v}),'preview-only'))
for(const [name,n] of [['PILOT-100-v1',100],['H2H-100-128-v1',128],['DFv1-native-191',191],['roster',600]])
  test('membership '+name,()=>{
    const ids=Array.from({length:n},(_,i)=>'fixture-'+i);const h=pin([...ids].sort())
    assert.equal(membership(name,ids,h).closed,false)
    assert.throws(()=>membership(name,ids.slice(0,98),h))
    assert.throws(()=>membership(name,ids.with(1,ids[0]),h))
    assert.throws(()=>membership(name,ids.with(1,'other'),h))
  })
test('external anchor detects stale writer',t=>{
  const f=local(t)
  const first=open(t,f),head=first.audit().head,other=open(t,f,head)
  const {address}=first.issue(request,1)
  assert.throws(()=>other.issue({...request,intent:'review'},2))
  assert.throws(()=>first.issue({...request,deadline:90},2))
  assert.throws(()=>first.lease(address,{...request,policy:pin(42)},2,5))
  assert.throws(()=>first.lease(address,request,2,40))
  const {packet,lease}=first.lease(address,request,2,5)
  assert.throws(()=>first.lease(address,request,3,2))
  assert.throws(()=>first.ack(address,'wrong',request,4))
  assert.equal(canonical(packet).includes(request.evidence),false)
  first.ack(address,lease,request,4)
  first.withdraw(address,5)
  assert.throws(()=>first.withdraw(address,6))
  assert.equal(first.summary().totals.withdraw,1)
  assert.throws(()=>new Journal(f,head))
  assert.equal(open(t,f,first.audit().head).audit().count,4)
})
test('expiry and mid-lease withdrawal',t=>{
  const j=open(t)
  const {address}=j.issue(request,1)
  const {lease}=j.lease(address,request,2,2)
  assert.throws(()=>j.ack(address,lease,request,4))
  j.withdraw(address,4)
  assert.throws(()=>j.ack(address,lease,request,5))
  assert.equal(j.audit().count,3)
})
test('chain detects tampering',t=>{
  const file=local(t),j=open(t,file)
  j.issue(request,1)
  const bypass=new DatabaseSync(file)
  try {
    assert.throws(()=>bypass.exec('DELETE FROM review_v1'))
    assert.throws(()=>bypass.exec('UPDATE review_v1 SET at=2'))
    bypass.exec('DROP TRIGGER no_change; UPDATE review_v1 SET at=2')
    assert.throws(()=>j.audit())
  } finally {bypass.close()}
})
for(const [k,v] of Object.entries({history:1,grade:0,title:'x',url:'x',control:'fail',
  state:'withdrawn',relation:'new',revoked:true,policy:'',lane:'3B'}))
  test('no handoff '+k,()=>assert.throws(()=>minimize({...request,[k]:v})))
test('projection and counts use separate allowlists',t=>{
  const j=open(t),{address}=j.issue(request,1)
  const {packet}=j.lease(address,request,2,10)
  assert.equal(routeView(packet).includes(packet.token),false)
  assert.throws(()=>routeView({...packet,name:'x'}))
  const s=j.summary()
  const grant={verifiedByHost:true,audience:'offline-fixture',principal:'owner-fixture',method:'GET',path:'/review',direct:false}
  assert.deepEqual(edgeSummary(s,grant).values,[2,0,1,0,0,0])
  for (const bad of [{direct:true},{method:'POST'},{principal:'anonymous'},{path:'/asset'},
    {audience:null},{verifiedByHost:false}]) assert.throws(()=>edgeSummary(s,{...grant,...bad}))
  const code=readFileSync(join(cwd,'sheet.gs'),'utf8')
  const f=runInNewContext(code+'\nREVIEW_TOTALS',Object.create(null),{timeout:500})
  assert.deepEqual([...f(canonical(s))[1]],counts(s))
  for(const bad of [{...s,identity:'x'},{...s,events:0},{...s,events:'=1'}]){
    assert.throws(()=>counts(bad));assert.throws(()=>f(canonical(bad)))
  }
})
test('history preserves drift and numeric zero, strict import holds',()=>{
  const row=Object.freeze({pool_id:'X',verdict:'PARK',q:0,completeness_tag:'sampled',margin_statistic:'',
    margin_threshold:'',evaluator_family:'ENUM',framework_version:'fw-2026-12-09-r2',artefact_ref:'fixture'})
  const strict=x=>inspectRow(x,'prospective-strict')
  assert.equal(strict(row).status,'shape-only')
  assert.equal(strict({...row,run_count:1}).admit,false)
  for (const change of [{q:null},{verdict:'KILL'},{q:0.75},{note:1},{margin_threshold:1},{evaluator_family:'DESK'}]){
    const bad=Object.freeze({...row,...change})
    assert.throws(()=>strict(bad))
    assert.equal(inspectRow(bad,'historical-read-only').status,'hold')
  }
  assert.equal(translate('missing','reading.FLAT',registryId).apply,false)
  assert.throws(()=>translate('result.q','q',pin('wrong')))
})
test('a named design does not confer evidence',()=>{
  const x={design:'prospective-blind',quality:'verified-measurement',version:'review/1',
    controls:'pass',paired:true,blind:true,unlocked:true}
  assert.throws(()=>design({...x,version:'0.2'}))
  assert.equal(design(x).claim,false)
  for(const k of ['paired','quality','design','controls','blind','unlocked'])
    assert.equal(design({...x,[k]:null}).eligibleForReview,false)
})
test('candidate needs seven prerequisites',()=>{
  const x={rights:'unknown',novelty:'unknown',safety:'verified',cycle:'closed',governance:null,
    originality:'unknown',controls:'verified'}
  assert.equal(intake(x).missing.length,5)
  assert.equal(intake(x).admitted,false)
})
test('no early closure, repeated root or automatic unlock',()=>{
  const freeze={arms:[pin(1),pin(2)],authority:pin(3),context,contract:pin(4)}
  const rs=freeze.arms.map((arm,i)=>({arm,context,root:pin(50+i),contract:freeze.contract,
    attestor:freeze.authority,state:'committed',independent:true,control:'pass'}))
  assert.equal(closure(freeze,rs.slice(1)).missing,1)
  assert.equal(closure(freeze,rs).unlocked,false)
  for(const change of [{root:rs[0].root},{independent:false},{state:'withdrawn'},{control:'fail'},{context:pin(11)}])
    assert.throws(()=>closure(freeze,[rs[0],{...rs[1],...change}]))
})

test('line ending conversion cannot mask source changes',()=>{
  const lf=Buffer.from('record\n')
  assert.deepEqual(checkedBytes(Buffer.from('record\r\n'),sha(lf)),lf)
  assert.throws(()=>checkedBytes(Buffer.from('other\r\n'),sha(lf)))
})
