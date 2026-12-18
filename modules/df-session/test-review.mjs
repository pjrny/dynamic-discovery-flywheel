import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,existsSync} from 'node:fs'
import {randomBytes} from 'node:crypto'
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {DatabaseSync} from 'node:sqlite'
import {demo,entry,temp,replies} from './example.mjs'
import {Review} from './review.mjs'
import {canonical,sha} from './canonical.mjs'
import {controls,checks,k2,bridge,complementarity,branch,audit} from './checks.mjs'

function fixture(fn,change=()=>{}){
  temp(x=>{
    const {file,key,domain,config}=x, actors=config.actors
    change(config)
    const db=new Review(file,key,domain,config)
    try{
      const enroll=(inp=entry())=>db.record(db.status().head,actors.curator,'enroll',inp).case
      const send=(id,role,patch={})=>{
        const actor=actors[role],head=db.status().head
        const {packet,binding}=db.packet(head,actor,id)
        return db.record(head,actor,'return',{case:id,token:packet.token,packet:binding,body:{...replies()[role],...patch}})
      }
      const close=()=>db.record(db.status().head,actors.curator,'close',{})
      fn({...x,db,enroll,send,close,actors})
    } finally {db.close()}
  })
}

test('resumes every stage, never admits',()=>{
  assert.deepEqual(demo(),{type:'synthetic',closed:true,events:6,disposition:'review',checks:4,activation:false,grade:null,jobs:0})
})
test('typed eligibility holds',()=>fixture(({enroll,db,close,actors})=>{
  enroll({...entry(1),method:'M6'});enroll({...entry(2),scopeCleared:false});enroll({...entry(3),statement:'interpretation'})
  assert.equal(db.status().counters.held,3)
  const {head}=close()
  assert.deepEqual(db.review(head,actors.historian).items.map(i=>i.reason),['method','scope','narrative'])
}))
test('native membership and hard stops apply even with passing form fields',()=>fixture(({enroll,close,db,actors,domain})=>{
  assert.throws(()=>enroll())
  const desk=readFileSync(domain+'/clusters.jsonl','utf8').trim().split('\n').map(JSON.parse)
    .find(v=>v.family==='DESK'&&!['328','K3'].includes(String(v.id)))
  enroll({...entry(),id:String(desk.id)})
  enroll({...entry(2),id:'K3'})
  const rows=db.review(close().head,actors.historian).items
  assert.equal(rows[0].reason,'desk')
  assert.ok(['fidelity','desk'].includes(rows[1].reason))
},c=>c.class='advisory'))
test('blocks unknowns, aliasing, duplicates, overrun and old roots',()=>fixture(({db,enroll})=>{
  const initial=db.status()
  assert.throws(()=>enroll({...entry(),root:sha('used')}))
  assert.throws(()=>enroll({...entry(),script:entry().expected}))
  assert.throws(()=>enroll({...entry(),history:'narrative'}))
  assert.throws(()=>enroll({...entry(),id:'328'}))
  assert.equal(db.status().head,initial.head)
  enroll()
  assert.throws(()=>enroll({...entry(2),id:'fixture-1',method:'M5'}))
  assert.throws(()=>enroll({...entry(2),root:entry().root}))
  enroll(entry(2))
  assert.throws(()=>enroll(entry(3)))
},c=>{c.blocked=[sha('used')];c.capacity=2}))
test('role separation, zero history, no old results or replay',()=>fixture(({db,enroll,actors,send,close})=>{
  const id=enroll(),{head}=db.status()
  assert.throws(()=>db.packet(head,actors.match,id))
  assert.throws(()=>db.review(head,actors.historian))
  assert.throws(close)
  const {packet,binding}=db.packet(head,actors.evidence,id)
  const data={case:id,packet:binding,token:packet.token,body:replies().evidence}
  assert.throws(()=>db.record(head,actors.evidence,'return',{...data,token:'1'.repeat(32)}))
  send(id,'evidence')
  assert.throws(()=>db.record(head,actors.evidence,'return',data))
  const a=db.packet(db.status().head,actors.audit,id)
  assert.notEqual(a.packet.token,packet.token)
  assert.deepEqual(Object.keys(a.packet).sort(),['history_turns','left','right','role','schema','token'])
  assert.equal(a.packet.history_turns,0)
  assert.ok(!canonical(a).includes(entry().id))
  send(id,'audit')
  const m=db.packet(db.status().head,actors.match,id)
  assert.ok(!canonical(m).includes('contamination'))
  assert.throws(()=>send(id,'match',{extra:'text'}))
  send(id,'match')
  assert.throws(()=>send(id,'broker',{trades:[{...replies().broker.trades[0],depth:2}]}))
  send(id,'broker',{trades:[]})
  assert.equal(close().counters.abstained,1)
}))
test('failed, unknown, ceiling and disagreement are separate',()=>{
  assert.throws(()=>controls.pop());assert.throws(()=>checks.pop())
  const row=replies().evidence
  for(const key of controls)assert.equal(k2(entry(),{...row,controls:{...row.controls,[key]:'failed'}}),'control-hold')
  assert.equal(k2(entry(),{...row,ceilingReached:true}),'incomplete')
  assert.equal(k2(entry(),{...row,replay:sha('disagree')}),'receipt-mismatch')
  assert.equal(k2(entry(),{...row,script:row.observed}),'receipt-mismatch')
  assert.throws(()=>k2(entry(),{...row,controls:{}}))
})
test('portfolio freeze suppresses an earlier proposal',()=>fixture(({enroll,send,db,actors,close})=>{
  const first=enroll(),second=enroll(entry(2))
  for(const key of Object.keys(replies()))send(first,key)
  assert.equal(db.status().counters.review,1)
  assert.equal(send(second,'evidence',{freeze:true}).counters.held,2)
  assert.throws(()=>enroll(entry(3)))
  assert.ok(db.review(close().head,actors.historian).items.every(x=>!x.proposal && x.reason==='freeze'))
}))
test('inter-wave routing, withdrawal and invalidation',()=>fixture(({db,actors,enroll,send,close})=>{
  const id=enroll(),r={case:id,request:sha('r'),route:sha('t')}
  const log=()=>db.record(db.status().head,actors.curator,'resource',r)
  assert.throws(log)
  send(id,'evidence',{ceilingReached:true})
  close()
  assert.equal(log().requests,1)
  assert.throws(log)
  const old=db.status().head
  const update=db.record(old,actors.curator,'withdraw',{case:id})
  assert.equal(update.requests,0)
  assert.throws(()=>db.review(old,actors.historian))
  assert.deepEqual(db.review(update.head,actors.historian).items,[])
  assert.throws(log)
}))
test('adjudication holds vacuity, exposure and loops',()=>{
  const a=replies().audit
  assert.equal(audit({...a,vacuity:true}),'tautology')
  assert.equal(audit({...a,contamination:{...a.contamination,temporal:'unknown'}}),'exposure')
  assert.equal(audit({...a,cycles:1}),'reingest')
  assert.equal(audit({...a,missing:1}),'reingest')
  assert.equal(audit({...a,invariants:[]}),'no-invariant')
})
test('finite operations, asymmetric fit, counterexample',()=>{
  const g=entry().graph,p={weights:[1,1,1],decay:2,beta:1}
  const {match,audit:a}=replies()
  const v=bridge(g,match,p,a)
  assert.equal(v.complementarity,complementarity(g.need,g.supply))
  assert.equal(complementarity(g.supply,g.need),0)
  assert.ok(Math.abs(v.energy-(0.6-0.5*Math.exp(-0.5)))<1e-12)
  assert.equal(v.direction,'invertible')
  assert.throws(()=>bridge(g,{...match,inverse:[1,1,2]},p,a))
  assert.throws(()=>bridge(g,{...match,score:1},p,a))
  assert.equal(bridge(g,{...match,map:[1,0,2],inverse:null},p,a).state,'hold')
  assert.equal(bridge(g,match,p,{...a,vacuity:true}).state,'hold')
  assert.equal(bridge({...g,need:Array(6).fill(0)},match,p,a).state,'hold')
  assert.throws(()=>bridge({...g,left:{...g.left,normal:[0,0,2]}},match,p,a))
})
test('rational splitter preserves boundaries',()=>{
  assert.deepEqual(branch(0,8),[1,3])
  assert.deepEqual(branch(2,3),[1,3])
  assert.deepEqual(branch(1,3),[1,6])
  assert.deepEqual(branch(1,1),[1,2])
  assert.deepEqual(branch(37,60),[1,3])
  assert.deepEqual(branch(36,60),[3,10])
  assert.throws(()=>branch(2,1))
})
test('stale writer and wrong key, history never written in clear',()=>fixture(({db,file,key,domain,actors,enroll})=>{
  const {head}=db.status()
  const other=new Review(file,key,domain,null,head)
  try{
    enroll()
    assert.throws(()=>other.record(head,actors.curator,'enroll',entry(2)))
    assert.throws(()=>new Review(file,key,domain,null,head))
    assert.throws(()=>new Review(file,key,domain))
    assert.throws(()=>new Review(file,randomBytes(32),domain,null,db.status().head))
    for(const path of [file,file+'-wal'])if(existsSync(path)){
      const raw=readFileSync(path)
      for(const secret of [actors.curator,entry().id,entry().root,key])assert.ok(!raw.includes(secret))
    }
  }finally{other.close()}
}))
test('schema substitution and direct writes are rejected',()=>fixture(({db,file,enroll})=>{
  enroll()
  const bypass=new DatabaseSync(file)
  try{
    assert.throws(()=>bypass.exec('DELETE FROM records WHERE seq=1'))
    assert.throws(()=>bypass.exec("UPDATE records SET ciphertext='x'"))
    bypass.exec('DROP TRIGGER immutable')
    assert.throws(()=>db.status())
  }finally{bypass.close()}
}))
test('binary local CLI and bounded errors',()=>temp(({file,key,domain,config})=>{
  const invoke=(obj,k=key)=>spawnSync(process.execPath,['--disable-warning=ExperimentalWarning',
    fileURLToPath(new URL('ddf.mjs',import.meta.url)),file,domain],{
    input:Buffer.concat([k,Buffer.from(canonical(obj))]),timeout:20000,encoding:'utf8'})
  const r=invoke({action:'init',config})
  assert.equal(r.status,0,r.stderr)
  const {head}=JSON.parse(r.stdout)
  const status=invoke({action:'status',head})
  assert.equal(JSON.parse(status.stdout).head,head)
  const bad=invoke({action:'status',head},randomBytes(32))
  assert.equal(bad.status,2)
  assert.equal(bad.stdout,'')
  assert.deepEqual(JSON.parse(bad.stderr),{state:'hold',activation:false})
}))
