// Entirely synthetic. An in-memory host supplies identities, no keys or data are exported.
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {randomBytes} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {create,preview} from '../df-domain/domain.mjs'
import {sha,canonical} from './canonical.mjs'
import {controls,checks} from './checks.mjs'
import {Review} from './review.mjs'

const profile={variant:'dfv1-fixed',placement:'local',transport:'portable',cadence:'manual'}
const pins=keys=>Object.fromEntries(keys.split(' ').map(k=>[k,sha('fixture/'+k)]))
export function design(domain){
  const {manifest,settings}=preview(domain,profile)
  return {wave:sha('example'),class:'synthetic',domain:manifest,profile:{...profile},
    selection:settings,actors:pins('curator evidence audit match broker historian'),
    capacity:3,weights:{beta:1,decay:2,weights:[1,1,1]},blocked:[]}
}
export function entry(n=1){
  const graph={sorts:[0,1,0],normal:[0,2,2],perturbed:[0,0,2]}
  return {id:'fixture-'+n,root:sha(['root',n]),revision:sha(['version',n]),
    pins:pins('registry assumptions axioms scope controls evaluator policy runtime measurement'),
    method:'M1',statement:'specification',scopeCleared:true,fidelity:'pass',script:sha('code'),
    expected:sha('control'),graph:{left:graph,right:structuredClone(graph),distance:0.5,
      need:[1,0.2,0.3,0,0,0],supply:[0,0,0,0.25,1,1],costs:[0.1,0.2,0.3]}}
}
export function replies(){
  return {evidence:{script:sha('code'),artifact:sha('report'),replay:sha('control'),
      observed:sha('control'),controls:Object.fromEntries(controls.map(k=>[k,'pass'])),
      freeze:false,ceilingReached:false},
    audit:{rewrite:'survives',vacuity:false,contamination:Object.fromEntries(checks.map(k=>[k,'clear'])),
      cycles:0,contradictions:0,missing:0,invariants:[0]},
    match:{map:[0,1,2],inverse:[0,1,2],invariant:0},
    broker:{trades:[{depth:1,kind:'premise',count:1,falsifier:sha('negative'),control:sha('test')}]}}
}
export function temp(fn){
  const folder=mkdtempSync(join(tmpdir(),'review-fixture-'))
  const key=randomBytes(32)
  const domain=join(folder,'domain'),file=join(folder,'fixture.session.sqlite')
  try{
    create(domain)
    return fn({key,domain,file,config:design(domain)})
  }finally{
    key.fill(0)
    rmSync(folder,{recursive:true,force:true})
  }
}
export function demo(){
  return temp(({key,domain,file,config})=>{
    const {actors}=config
    let db=new Review(file,key,domain,config)
    try{
      let current=db.record(db.status().head,actors.curator,'enroll',entry())
      const id=current.case
      for(const [role,body] of Object.entries(replies())){
        const {packet,binding}=db.packet(current.head,actors[role],id)
        db.close()
        db=new Review(file,key,domain,null,current.head)
        current=db.record(current.head,actors[role],'return',{case:id,token:packet.token,packet:binding,body})
      }
      current=db.record(current.head,actors.curator,'close',{})
      const item=db.review(current.head,actors.historian).items[0]
      return {type:current.class,closed:current.interwave,events:current.events,disposition:item.state,
        checks:item.support.lattice,activation:item.activation,grade:item.grade,jobs:0}
    } finally { db.close() }
  })
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href)
  console.log(canonical(demo()))
