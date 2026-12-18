import {readFileSync} from 'node:fs'
import {sha as bytes,original} from '../../df-core/core.mjs'
import {sha,canonical,parse} from '../../df-session/canonical.mjs'
import {shape,integer,requireThat as need,digest,originalHash} from '../../df-core/core.mjs'
import {SealedLog} from '../../df-session/sealed-log.mjs'
import * as fixed from '../adapters/dfv1-fixed.mjs'
import * as adaptive from '../adapters/fdf-adaptive.mjs'
import {ADAPTER_API_VERSION,validateMetadata} from '../adapters/custom-plugin-loader.mjs'
import {split} from './rational-splitter.mjs'

export {ADAPTER_API_VERSION}
const runners=new Map([fixed,adaptive].map(m=>[m.variant,m]))
export const DOM='e4b674eb5039c172e7956b70c5a28fb9615113ba51668a10a6b1f5e5e1959c21'
export const fields=Object.freeze(['framework','governance','registry','taxonomy','assumptions','axioms',
  'statement','method','evaluation','controlSet','scope','coverage','runtime','rubric','metric','units','exposure'])
const originalFile=readFileSync(new URL('../../df-core/original.json',import.meta.url))
need(bytes(originalFile)===originalHash)
const release=JSON.parse(originalFile)
export const nativePins=Object.freeze({framework:bytes(release.commit),
  governance:release.files['docs/governance-v2-enacted.md'],rubric:release.files['docs/risk-reward-layer.md']})
export function implementation(variant){
  need(runners.has(variant))
  return sha(['variant-engine-1',...['variant-adapter.mjs','rational-splitter.mjs',
    '../adapters/custom-plugin-loader.mjs','../adapters/'+variant+'.mjs','../../df-core/core.mjs',
    '../../df-session/sealed-log.mjs','../../df-session/canonical.mjs','../../df-session/vault.mjs']
    .map(file=>bytes(readFileSync(new URL(file,import.meta.url))))])
}
const implementations=new Map([...runners.keys()].map(k=>[k,implementation(k)]))
const token=v=>{digest(v);return v}
const distinct=xs=>need(new Set(xs).size===xs.length,'alias')
function makeConfig(c){
  shape(c,['api','variant','implementation','domain','binding','pins','case','run','positive','negative',
    'lo','hi','windowMs','reserveMs','excluded','evidence'])
  need(c.domain===DOM&&c.binding===originalHash&&runners.has(c.variant),'unsupported')
  need(['control','archive'].includes(c.evidence),'evidence')
  validateMetadata({api:c.api,name:c.variant,version:'1.0.0',implementation:c.implementation,
    declared_evidence_classes:[c.evidence],helpers:[]})
  need(c.implementation===implementations.get(c.variant),'implementation')
  shape(c.pins,fields)
  for(const [k,v] of Object.entries(nativePins))need(c.pins[k]===v,'original')
  Object.values(c.pins).forEach(token)
  distinct([c.positive,c.negative,c.case,c.run].map(token))
  need(Array.isArray(c.excluded)&&c.excluded.length<=600,'exclusions')
  c.excluded.forEach(token);distinct(c.excluded)
  need(!c.excluded.includes(c.case),'already completed')
  for(const i of [c.windowMs,c.reserveMs,c.hi])integer(i,1)
  integer(c.lo)
  need(c.hi<=Math.floor(Number.MAX_SAFE_INTEGER/3)&&c.hi>c.lo&&c.hi-c.lo<=1000000&&c.reserveMs<=c.windowMs&&c.windowMs<=300000,'bounds')
  return c
}
export function initial(c){
  const config=makeConfig(parse(canonical(c)))
  const {variant,implementation,run,...shared}=config
  const context=sha(shared)
  return {config,identity:sha(config),context,width:runners.get(variant).initial,seq:0,active:null,
    cursor:c.lo,frontier:[],attempts:0,failures:0,elapsed:0,reserved:0,executed:0,
    root:sha(['ordered-outcomes',context]),suspended:null,state:'pending',reason:null,priority:null,
    coverage:'sampled',probe:false,freeze:false}
}

function next(s){
  if(s.state!=='pending')return null
  const {config:c,cursor:lo}=s
  const upper=s.frontier[0]?.hi??c.hi
  const hi=s.frontier.length?upper:lo+Math.min(s.width,upper-lo)
  need(hi>lo&&hi-lo<=256&&hi<=c.hi,'cursor')
  const task={session:s.identity,seq:s.seq+1,lo,hi,width:s.width,depth:s.frontier[0]?.depth??0,
    reserveMs:c.reserveMs}
  return {...task,job:sha(task)}
}
function stop(s,priority,reason,state='held'){
  s.state=state;s.reason=reason;s.priority=priority
}
function ready(s){
  if(s.cursor===s.config.hi){s.coverage='range-complete';s.state='ready';return}
  if(s.elapsed+s.config.reserveMs>s.config.windowMs)stop(s,3,'budget','paused')
  else s.state='pending'
}
function receive(s,r){
  shape(r,['job','elapsedMs','externalMicros','status','positive','negative','outputs','replay','signal'])
  const a=s.active
  need(s.state==='reserved'&&a&&r.job===a.job,'wrong reservation')
  integer(r.elapsedMs);integer(r.externalMicros)
  need(r.externalMicros===0&&r.elapsedMs<=3600000,'local-only')
  const status=r.status
  need(['checked','timeout','oom','control-fail','disagreement','unexpected-witness','policy-stop'].includes(status))
  need(['none','freeze','revoke','probe','disagreement'].includes(r.signal))
  const len=a.hi-a.lo
  need(Array.isArray(r.outputs)&&r.outputs.length<=len)
  r.outputs.forEach(token)
  for(const h of [r.positive,r.negative,r.replay])if(h!==null)digest(h)
  s.active=null;s.reserved=0;s.elapsed+=r.elapsedMs;s.attempts++
  const checked=status==='checked',limited=status==='timeout'||status==='oom'
  if(r.signal==='freeze')s.freeze=true
  if(status==='disagreement'||status==='unexpected-witness'||status==='policy-stop')
    return stop(s,0,status)
  if(limited&&(r.positive===null||r.negative===null)){
    if(s.freeze)return stop(s,1,'confirmed')
    return stop(s,3,status+'-unverified','paused')
  }
  if(status==='control-fail'||r.positive!==s.config.positive||r.negative!==s.config.negative){
    s.failures++
    if(s.freeze)return stop(s,0,'failed-controls-frozen')
    if(s.failures>=3)return stop(s,0,'three-control-failures')
    if(r.elapsedMs>a.reserveMs||s.elapsed+s.config.reserveMs>s.config.windowMs)return stop(s,3,'budget','paused')
    return stop(s,0,'failed-controls','retry-review')
  }
  need(checked?r.outputs.length===len:limited&&r.outputs.length<len,'prefix')
  if(r.replay!==sha({job:a.job,lo:a.lo,outputs:r.outputs}))return stop(s,0,'replay-mismatch')
  if(s.frontier.length)s.frontier.shift()
  for(const h of r.outputs){
    s.root=sha([s.root,s.cursor,h])
    s.cursor++
  }
  s.executed+=r.outputs.length
  if(r.signal==='freeze'){s.freeze=true;return stop(s,1,'confirmed')}
  if(r.signal!=='none'){s.probe=r.signal==='probe';return stop(s,2,r.signal)}
  if(limited){
    const division=split({lo:a.lo,hi:a.hi,depth:a.depth,done:r.outputs.length})
    if(division.state!=='split'){
      s.suspended=division
      return stop(s,3,division.state)
    }
    s.frontier.unshift(...division.parts)
  }
  s.width=runners.get(s.config.variant).nextWidth(a.width,
      {elapsedMs:r.elapsedMs,controls:true,timeout:limited})
  if(r.elapsedMs>a.reserveMs||s.elapsed>s.config.windowMs)return stop(s,3,'overrun','paused')
  ready(s)
}

export function loopStop(x){
  shape(x,['loops','horizon','flat','dampeningG2'])
  integer(x.horizon,1)
  for(const k of ['loops','flat','dampeningG2'])integer(x[k])
  need(x.flat<=x.loops && x.dampeningG2<=x.loops)
  return x.dampeningG2>=2?'dampening':x.flat>=4?'stagnation':x.loops>=x.horizon?'horizon':null
}

function apply(s,event){
  shape(event,['kind','data'])
  const x=event.data
  if(!s){
    need(event.kind==='init')
    return initial(x)
  }
  switch(event.kind){
    case 'reserve':{
      const task=next(s)
      need(task&&task.job===x.job&&canonical(task)===canonical(x),'stale or duplicate task')
      need(s.elapsed+x.reserveMs<=s.config.windowMs)
      s.active=x;s.seq=x.seq;s.reserved=x.reserveMs;s.state='reserved'
      break
    }
    case 'acknowledge':{
      shape(x,['checkpoint','repair'])
      need(s.state==='retry-review' && x.checkpoint===s.seq)
      token(x.repair);s.state='pending';s.reason=null;s.priority=null
      break
    }
    case 'return':receive(s,x);break
    case 'close':
      need(s.state==='ready'&&s.cursor===s.config.hi&&s.executed===s.config.hi-s.config.lo&&!s.frontier.length)
      s.reason=loopStop(x);s.state='closed';s.priority=s.reason?4:null
      break
    default:throw Error('event')
  }
  return s
}
function receipt(record){
  const {head,events,state:s}=record
  return {head,events,api:ADAPTER_API_VERSION,run:s.config.run,identity:s.identity,context:s.context,variant:s.config.variant,
    implementation:s.config.implementation,state:s.state,attempts:s.attempts,priority:s.priority,reason:s.reason,
    reserved:s.reserved,elapsed:s.elapsed,remainingMs:Math.max(0,s.config.windowMs-s.elapsed-s.reserved),
    pendingJob:s.active?.job??null,coverage:s.coverage,checked:s.executed,remaining:s.config.hi-s.cursor,
    next:s.cursor,root:s.root,probeSuggested:s.probe,freeze:s.freeze,refinement:s.suspended,
    evidence:s.config.evidence,dispatch:false,independent:false,admit:false,q:null}
}

// Pure state reduction is deterministic. Only this trusted coordinator owns the journal.
export class Kernel{
  #store
  static init(file,key,config){
    initial(config)
    return new Kernel(file,key,{config})
  }
  static resume(file,key,head){
    token(head)
    return new Kernel(file,key,{head})
  }
  constructor(file,key,spec){
    original()
    shape(spec,spec.config?['config']:['head'])
    if(!spec.config)token(spec.head)
    try{
      this.#store=new SealedLog(file,key,apply,spec.config??null)
      this.#store.read(spec.head??null)
    }catch(e){this.#store?.close();throw e}
  }
  status(){return receipt(this.#store.read())}
  static compare(left,leftHead,right,rightHead){
    distinct([token(leftHead),token(rightHead)])
    return compare(receipt(left.#store.read(leftHead)),receipt(right.#store.read(rightHead)))
  }
  planNext(head){return next(this.#store.read(token(head)).state)}
  prepareTask(head,task){return receipt(this.#store.append(head,{kind:'reserve',data:task}))}
  onExecutionEvent(head,value){return receipt(this.#store.append(head,{kind:'return',data:value}))}
  acknowledge(head,checkpoint,repair){return receipt(this.#store.append(head,{kind:'acknowledge',data:{checkpoint,repair}}))}
  closeLoop(head,stats){return receipt(this.#store.append(head,{kind:'close',data:stats}))}
  close(){this.#store.close()}
}
function compare(a,b){
  const result={admission:false,independent:false,scientific:false,q:null}
  for(const x of [a,b]){
    need(x.state==='closed'&&x.evidence===a.evidence&&x.context===a.context&&x.api===ADAPTER_API_VERSION &&
      x.coverage==='range-complete'&&x.remaining===0&&x.checked===a.checked&&x.checked>0&&x.admit===false&&x.q===null,'not comparable')
    need(x.implementation===implementations.get(x.variant)&&['control','archive'].includes(x.evidence),'implementation')
    for (const d of [x.run,x.head,x.context,x.root,x.implementation])token(d)
  }
  need(a.variant===fixed.variant&&b.variant===adaptive.variant,'selectors')
  distinct([a.run,b.run]);distinct([a.implementation,b.implementation])
  return {...result,kind:'operational-consistency',checked:a.checked,match:a.root===b.root,
    status:a.root===b.root?'same-output':'divergence-hold',ranges:[a.attempts,b.attempts]}
}
