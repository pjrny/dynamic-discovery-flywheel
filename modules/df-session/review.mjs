import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {randomBytes} from 'node:crypto'
import {verify as verifyDomain,preview} from '../df-domain/domain.mjs'
import {shape,digest,requireThat as need,integer,sha as bytes} from '../df-core/core.mjs'
import {canonical,parse,sha} from './canonical.mjs'
import {handoff,openHandoff} from './vault.mjs'
import {SealedLog} from './sealed-log.mjs'
import {k2,relation,coefficientPolicy,audit,bridge} from './checks.mjs'

const states=['evidence','audit','match','broker']
const closed=['held','withdrawn','review','abstained']
const methodSet=['M1','M4','M5','M7']
const names=['curator','evidence','audit','match','broker','historian']
const contextFields=['registry','assumptions','axioms','scope','controls','evaluator','policy','runtime','measurement']
function pins(x,keys){shape(x,keys);for(const h of Object.values(x))digest(h)}
function tagged(v){return typeof v==='string' && /^[a-f0-9]{32}$/.test(v)}
function unique(xs){return new Set(xs).size===xs.length}
function hold(item,reason){item.state='held';item.reason=reason}
function identity(row){return sha(row)}

function open(domain){
  const confirmed=verifyDomain(domain)
  const load=file=>readFileSync(join(domain,file))
  const pack=load('pack.json')
  need(bytes(pack)===confirmed.manifest)
  const binding=JSON.parse(pack)
  const clusters=load('clusters.jsonl')
  need(bytes(clusters)===binding.files['clusters.jsonl'])
  const rows=clusters.toString('utf8').trimEnd().split('\n').map(r=>JSON.parse(r))
  const index=new Map(rows.map(r=>[String(r.id),r]))
  return {manifest:confirmed.manifest,index}
}

function init(base,c){
  shape(c,['domain','profile','actors','class','capacity','weights','wave','selection','blocked'])
  need(c.domain===base.manifest && ['synthetic','advisory'].includes(c.class),'domain')
  digest(c.wave);digest(c.selection)
  pins(c.actors,names)
  need(unique(Object.values(c.actors)),'role separation')
  integer(c.capacity,1);need(c.capacity<=600)
  coefficientPolicy(c.weights)
  need(Array.isArray(c.blocked)&&c.blocked.length<=600&&unique(c.blocked),'exclusions')
  c.blocked.forEach(digest)
  return {config:c,records:new Map(),used:new Set(c.blocked),frozen:false,
    interwave:false,resources:new Map(),tokens:new Set()}
}
function enroll(base,s,x){
  const c=s.config
  shape(x,['id','revision','root','pins','method','statement','scopeCleared','fidelity','script','expected','graph'])
  pins(x.pins,contextFields)
  for(const h of [x.root,x.revision,x.script,x.expected])digest(h)
  need(x.script!==x.expected,'control-alias')
  need(['definition','interpretation','excluded','theorem','protocol','measurement','specification'].includes(x.statement))
  need(typeof x.scopeCleared==='boolean'&&['pass','missing','disputed'].includes(x.fidelity))
  need(!s.frozen && !s.interwave && s.records.size<c.capacity,'closed')
  const synthetic=c.class==='synthetic'
  const row=base.index.get(x.id)
  need(typeof x.id==='string' && (synthetic?/^fixture-[1-9][0-9]{0,3}$/.test(x.id):!!row),'cohort')
  const caseId=identity(x)
  const roots=[caseId,x.root,sha(['target',x.id])]
  need(unique(roots)&&roots.every(h=>!s.used.has(h)),'duplicate')
  roots.forEach(h=>s.used.add(h))
  const item={state:'evidence',task:x,artifacts:{},id:caseId}
  s.records.set(caseId,item)
  if(!x.scopeCleared)hold(item,'scope')
  else if(row?.family==='DESK'||row?.evaluator_status==='desk-only')hold(item,'desk')
  else if(x.fidelity!=='pass'||['328','K3'].includes(x.id))hold(item,'fidelity')
  else if(['definition','interpretation','excluded'].includes(x.statement))hold(item,'narrative')
  else if(!methodSet.includes(x.method))hold(item,'method')
  else if(row?.family==='OTHER')hold(item,'no-family')
  else relation(x.graph)
}

function respond(s,item,z){
  const role=item.state
  const v=z.body
  const g=item.task.graph
  need(states.includes(role),'inactive')
  if(role==='evidence'){
    const decision=k2(item.task,v)
    if(decision==='freeze'){
      s.frozen=true
      for(const r of s.records.values())if(!closed.includes(r.state)||r.state==='review')hold(r,'freeze')
    }else if(decision!=='pass')hold(item,decision)
    else item.state='audit'
  }else if(role==='audit'){
    const reason=audit(v)
    if(reason!=='pass')hold(item,reason)
    else item.state='match'
  }else if(role==='match'){
    const graded=bridge(g,v,s.config.weights,item.artifacts.audit)
    if(graded.state!=='candidate')hold(item,graded.reason)
    else {item.state='broker';item.support=graded}
  }else{
    shape(v,['trades'])
    need(Array.isArray(v.trades)&&v.trades.length<=1)
    if(!v.trades.length)item.state='abstained'
    else {
      const t=v.trades[0]
      shape(t,['depth','kind','count','falsifier','control'])
      integer(t.count,1);digest(t.falsifier);digest(t.control)
      need(t.depth===1 && (t.kind==='premise'&&t.count===1||t.kind==='parameter'&&t.count<3),'scope')
      need(unique([t.control,t.falsifier,item.task.script,item.task.expected,item.artifacts.evidence.artifact,
        item.task.pins.controls]),'reused')
      item.state='review'
    }
  }
  item.artifacts[role]=v
}

function view(s,r,role){
  const common={schema:'df.review-packet/1',role,history_turns:0,token:r.tokens[role]}
  const {left,right,distance}=r.task.graph
  if(role==='evidence')return {...common,kind:'controls-only'}
  if(role==='audit')return {...common,left,right}
  if(role==='match')return {...common,left,right,distance}
  if(role==='broker')return {...common,left,right,map:r.artifacts.match.map,depth:1}
  throw Error('role')
}

function transition(base,sessionKey,current,ev){
  const s=current
  if(s===null){
    shape(ev,['kind','data']);need(ev.kind==='init')
    return init(base,ev.data)
  }
  shape(ev,['kind','actor','data'])
  const {kind,actor,data:x}=ev
  const c=s.config,curator=actor===c.actors.curator
  if(kind==='enroll'){
    need(curator)
    shape(x,['input','tokens','bundle'])
    need(typeof x.input.method==='string' && /^M[1-9][0-9]?$/.test(x.input.method))
    enroll(base,s,x.input)
    const r=s.records.get(identity(x.input))
    const cap=sha([c.wave,r.id])
    const mapping=openHandoff(sessionKey,x.bundle.packet,x.bundle.envelope,cap)
    need(mapping.length===1 && mapping[0].type==='case' && mapping[0].id===r.task.id,'mapping')
    shape(x.tokens,states)
    for(const token of Object.values(x.tokens)){
      need(tagged(token) && !s.tokens.has(token),'token')
      s.tokens.add(token)
    }
    r.tokens=x.tokens
  }else if(kind==='close'){
    shape(x,[])
    need(curator && !s.interwave && s.records.size>0 &&
      [...s.records.values()].every(r=>closed.includes(r.state)),'unfinished')
    s.interwave=true
  }else if(kind==='resource'){
    need(curator && s.interwave && s.resources.size<600,'wave-active')
    shape(x,['case','request','route'])
    digest(x.request);digest(x.route)
    const r=s.records.get(x.case)
    need(r && r.state!=='withdrawn' && !s.resources.has(x.request),'request')
    s.resources.set(x.request,x)
  }else{
    const r=s.records.get(x.case)
    need(r && r.state!=='withdrawn','ticket')
    if(kind==='withdraw'){
      shape(x,['case'])
      need(curator)
      r.state='withdrawn'
    }else if(kind==='return'){
      shape(x,['case','body','token','packet'])
      need(!s.interwave&&!s.frozen&&states.includes(r.state)&&actor===c.actors[r.state],'stage')
      need(tagged(x.token)&&x.token===r.tokens[r.state] && x.packet===sha(view(s,r,r.state)),'wrong-packet')
      respond(s,r,x)
    }else throw Error('event')
  }
  return s
}

function status({state:s,head,events}){
  const rows=[...s.records.values()]
  const counters=Object.fromEntries([...states,...closed].map(label=>[label,rows.filter(r=>r.state===label).length]))
  return {head,events,counters,remaining:s.config.capacity-rows.length,frozen:s.frozen,
    interwave:s.interwave,requests:[...s.resources.values()].filter(x=>s.records.get(x.case).state!=='withdrawn').length,
    class:s.config.class,jobs:0,q:null,admitted:0,activation:false}
}

// Only the trusted coordinator holds this object. Caller must authenticate all actor identifiers.
export class Review {
  #log
  #key
  constructor(file,key,domain,config=null,checkpoint=null){
    if(config===null)digest(checkpoint)
    else need(checkpoint===null,'first-open')
    const base=open(domain)
    const validate=c=>{
      const x=preview(domain,c.profile)
      need(x.settings===c.selection&&x.manifest===base.manifest,'selection')
      need(c.profile.transport==='portable' && ['local','portable'].includes(c.profile.placement) &&
        ['manual','batch'].includes(c.profile.cadence),'offline')
    }
    this.#key=Buffer.from(key)
    try{
      if(config!==null)validate(config)
      this.#log=new SealedLog(file,key,(s,ev)=>transition(base,this.#key,s,ev),config)
      validate(this.#log.read(checkpoint).state.config)
    }catch(e){this.close();throw e}
  }
  close(){try{this.#log?.close()}finally{this.#key.fill(0)}}
  status(head=null){return status(this.#log.read(head))}
  record(head,actor,kind,data){
    digest(head);digest(actor)
    const clean=parse(canonical(data))
    let action=clean
    if(kind==='enroll'){
      const {state:s}=this.#log.read(head)
      const bundle=handoff(this.#key,[{type:'case',id:clean.id}],sha([s.config.wave,identity(clean)]))
      const tokens=Object.fromEntries(states.map(k=>[k,randomBytes(16).toString('hex')]))
      action={input:clean,tokens,bundle}
    }
    const next=this.#log.append(head,{kind,actor,data:action})
    return {...status(next),...(kind==='enroll'?{case:identity(clean)}:{})}
  }
  packet(head,actor,id){
    digest(head)
    const {state:s}=this.#log.read(head),r=s.records.get(id)
    need(r&&!s.frozen&&!s.interwave&&states.includes(r.state)&&actor===s.config.actors[r.state],'access')
    const out=view(s,r,r.state)
    return {packet:out,binding:sha(out)}
  }
  review(head,actor){
    digest(head)
    const {state:s}=this.#log.read(head)
    need(s.interwave && actor===s.config.actors.historian,'sealed')
    const items=[]
    for(const r of s.records.values()){
      if(r.state==='withdrawn')continue
      const pins=r.task.pins
      items.push({case:r.id,method:r.task.method,script:r.task.script,expectedControl:r.task.expected,root:r.task.root,revision:r.task.revision,pins,state:r.state,
        reason:r.reason??null,events:sha(r.artifacts),proposal:r.state==='review'?r.artifacts.broker:null,
        support:r.state==='review'?r.support:null,
        requests:[...s.resources.values()].filter(x=>x.case===r.id),
        activation:false,admission:false,grade:null})
    }
    return {schema:'df.after-wave/1',head,wave:s.config.wave,selection:s.config.selection,
      class:s.config.class,frozen:s.frozen,items}
  }
}
