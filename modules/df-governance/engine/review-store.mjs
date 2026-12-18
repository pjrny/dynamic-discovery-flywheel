// One trusted, offline coordinator. No activation or scientific admission interface.
import {DatabaseSync} from 'node:sqlite'
import {randomBytes} from 'node:crypto'
import {readFileSync,openSync,closeSync,lstatSync} from 'node:fs'
import {resolve} from 'node:path'
import {shape,requireThat as need,sha as bytes,digest,integer,original,originalHash} from '../../df-core/core.mjs'
import {canonical,parse,sha} from '../../df-session/canonical.mjs'
import {seal,unseal} from '../../df-session/vault.mjs'
import {nativePins} from '../../df-variants/engine/variant-adapter.mjs'
import {evaluate,evaluateDevelopment,fingerprint} from './promotion-gate.mjs'

const file=readFileSync(new URL('../registry/schema.sql',import.meta.url))
export const schemaPin='2d47aa2863152469c77d86102642be317d2b07452204d04b8ead18441e03edd2'
need(bytes(file)===schemaPin,'schema')
const sql=file.toString('utf8')
const definition=db=>sha(db.prepare('SELECT type,name,sql FROM sqlite_schema WHERE sql IS NOT NULL ORDER BY name').all().map(x=>({...x})))
function expected(){
  const db=new DatabaseSync(':memory:')
  try{db.exec(sql);return definition(db)}finally{db.close()}
}
const schema=expected()
const genesis=sha(['df.review-log/1',schemaPin])
const tables=['registry_pins','taxonomy_errors','ledger_errors','assumption_branches','record_revisions','promotion_evaluations']
const aad=(seq,prev,kind)=>sha([genesis,seq,prev,kind])
const recordDigest=v=>{digest(v);return v}
const normalized=x=>parse(canonical(x))

function binding(x){
  shape(x,['framework','governance','rubric','registry','taxonomy','architecture','assumptions','method','evaluator','controls','profile','scope','study'])
  Object.entries(x).forEach(([k,v])=>{if(k!=='study'||v!==null)recordDigest(v)})
  for(const [k,h] of Object.entries(nativePins))need(x[k]===h,'original context')
  return {context_hash:sha(x),original_hash:originalHash,registry_hash:x.registry,
    governance_hash:x.governance,rubric_hash:x.rubric}
}
export function studyContext(plan){
  for(const k of ['framework','governance','rubric'])need(plan.context[k]===nativePins[k],'native revision')
  const pins={...nativePins,registry:plan.context.registry,taxonomy:plan.context.taxonomy,controls:plan.context.controls,
    profile:plan.context.stamina,architecture:sha([plan.fixed,plan.candidate]),study:fingerprint(plan)}
  for(const k of ['method','evaluator','assumptions','scope'])pins[k]=sha(plan.cases.map(c=>[c.id,c.pins[k]]))
  binding(pins)
  return pins
}
function decision(d){
  shape(d,['study','sample','evaluation','synthetic','directions','controls','clean','reviewers','closed','protocol'])
  need(typeof d.synthetic==='boolean'&&d.closed===true&&typeof d.protocol==='boolean'&&typeof d.clean==='boolean'&&typeof d.controls==='boolean')
  integer(d.reviewers)
  need(Array.isArray(d.directions)&&d.directions.length===5&&d.directions.every(x=>typeof x==='boolean'))
  const flags=Object.fromEntries(d.directions.map((v,i)=>['d'+(i+1),+v]))
  return {study_hash:recordDigest(d.study),sample_hash:recordDigest(d.sample),evaluation_hash:recordDigest(d.evaluation),synthetic:+d.synthetic,...flags,controls_all_pass:+d.controls,e7_clean:+d.clean,
    reviewer_count:d.reviewers,closed:1,protocol_clear:+d.protocol}
}
// Reconstruct each indexed row from the authenticated event. Old records are immutable.
function derive(state,kind,data){
  need(tables.includes(kind))
  if(kind==='registry_pins'){
    need(state.pins===null)
    shape(data,['salt','context'])
    recordDigest(data.salt)
    state.pins=data.context
    state.branches.add(data.context.assumptions)
    return binding(data.context)
  }
  need(state.pins!==null)
  if(kind==='taxonomy_errors'||kind==='ledger_errors'){
    shape(data,['input','code'])
    return {input_hash:recordDigest(data.input),code:data.code}
  }
  if(kind==='assumption_branches'){
    shape(data,['parent','kind','branch','evidence'])
    need(state.branches.has(data.parent)&&!state.branches.has(data.branch),'branch')
    recordDigest(data.evidence)
    state.branches.add(data.branch)
    return {branch_hash:recordDigest(data.branch),parent_hash:data.parent,kind:data.kind}
  }
  if(kind==='promotion_evaluations'){need(data.study===state.pins.study);return decision(data)}
  shape(data,['record','parents','action','sealed'])
  const {record,parents,action,sealed}=data
  recordDigest(record)
  need(typeof sealed==='string'&&sealed.length>=64&&sealed.length<=48000,'sealed')
  need(Array.isArray(parents)&&parents.length<=16&&new Set(parents).size===parents.length)
  need(!state.versions.has(record)&&((action==='ADD')===(parents.length===0)),'ancestry')
  for(const h of parents){
    const p=state.versions.get(recordDigest(h))
    need(p?.status==='current','parent')
    p.status=action==='EXCLUDE'?'retracted':'superseded'
  }
  state.versions.set(record,{status:action==='EXCLUDE'?'excluded':'current',sealed,parents,action})
  return {record_hash:record,action,parents_hash:sha(parents)}
}

function open(file,key,init){
  need(typeof file==='string'&&file.endsWith('.review.sqlite')&&Buffer.isBuffer(key)&&key.length===32)
  const path=resolve(file)
  if(init)closeSync(openSync(path,'wx',0o600))
  const st=lstatSync(path)
  need(st.isFile()&&!st.isSymbolicLink()&&st.nlink===1)
  const db=new DatabaseSync(path,{allowExtension:false})
  try{
    db.exec('PRAGMA busy_timeout=4000; PRAGMA trusted_schema=OFF; PRAGMA foreign_keys=ON; PRAGMA recursive_triggers=ON; PRAGMA synchronous=FULL;')
    if(init)db.exec(sql)
    need(db.prepare('PRAGMA journal_mode').get().journal_mode==='wal'&&definition(db)===schema,'schema')
    return db
  }catch(e){db.close();throw e}
}
export class ReviewStore {
  #key
  #db
  static create(path,key,context){return new ReviewStore(path,key,{context})}
  static resume(path,key,head){return new ReviewStore(path,key,{head})}
  constructor(path,key,options){
    original()
    const init=Object.hasOwn(options,'context')
    shape(options,[init?'context':'head'])
    if(init)binding(normalized(options.context))
    else digest(options.head)
    this.#db=open(path,key,init)
    this.#key=Buffer.from(key)
    try{
      if(init){
        const event={kind:'registry_pins',data:{salt:randomBytes(32).toString('hex'),context:options.context}}
        this.#write(genesis,[event],true)
      }else this.status(options.head)
    }catch(e){this.close();throw e}
  }
  close(){try{this.#db?.close()}finally{this.#key.fill(0);this.#db=null}}
  #transaction(write,fn){
    this.#db.exec(write?'BEGIN IMMEDIATE':'BEGIN')
    try{
      const value=fn()
      this.#db.exec('COMMIT')
      return value
    }catch(error){this.#db.exec('ROLLBACK');throw error}
  }
  #read(head,empty=false){
    const db=this.#db
    need(definition(db)===schema,'schema')
    const state={head:genesis,count:0,pins:null,branches:new Set(),versions:new Map()}
    const expected=new Map(tables.map(t=>[t,0]))
    for(const r of db.prepare('SELECT * FROM review_events ORDER BY seq').iterate()){
      const {seq,kind,prev,payload,head:current,activation}=r
      need(tables.includes(kind)&&seq===state.count&&prev===state.head&&!activation&&current===sha([seq,kind,prev,payload]),'journal')
      const item=unseal(this.#key,payload,aad(seq,prev,kind))
      const row=derive(state,kind,item)
      const stored=db.prepare('SELECT * FROM '+kind+' WHERE seq=?').get(seq)
      need(stored&&stored.activation===0&&Object.keys(row).every(k=>row[k]===stored[k]),'projection')
      expected.set(kind,expected.get(kind)+1)
      state.count++;state.head=current
    }
    for(const [name,n] of expected)
      need(db.prepare('SELECT count(*) n FROM '+name).get().n===n,'extra projection')
    need((empty?state.count===0:state.count>0)&&(head===null||head===state.head),'stale')
    return state
  }
  #write(head,events,empty=false){
    digest(head)
    need(Array.isArray(events)&&events.length>0&&events.length<=256)
    return this.#transaction(true,()=>{
      const state=this.#read(head,empty)
      for(const event of normalized(events)){
        shape(event,['kind','data'])
        const {kind,data}=event
        const seq=state.count,prev=state.head
        const indexed=derive(state,kind,data)
        const payload=seal(this.#key,data,aad(seq,prev,kind))
        const id=sha([seq,kind,prev,payload])
        this.#db.prepare('INSERT INTO review_events(seq,kind,prev,payload,head) VALUES (?,?,?,?,?)').run(seq,kind,prev,payload,id)
        const cols=Object.keys(indexed)
        this.#db.prepare('INSERT INTO '+kind+'(seq,'+cols.join(',')+') VALUES (?,'+cols.map(()=>'?').join(',')+')')
          .run(seq,...Object.values(indexed))
        state.count++;state.head=id
      }
      return this.#summary(this.#read(state.head))
    })
  }
  #summary(s){
    return {head:s.head,context:sha(s.pins),events:s.count-1,versions:s.versions.size,
      activeRecords:[...s.versions.values()].filter(x=>x.status==='current').length,
      branches:s.branches.size-1,dispatch:false,activation:false,admission:false}
  }
  status(head=null){return this.#transaction(false,()=>this.#summary(this.#read(head)))}
  // Trusted custodian only. Neither identifiers nor envelopes belong in worker messages.
  inspect(head){
    digest(head)
    return this.#transaction(false,()=>{
      const s=this.#read(head)
      return {...this.#summary(s),pins:s.pins,versions:s.versions,
        rows:this.#db.prepare('SELECT * FROM review_log ORDER BY seq').all().map(x=>({...x}))}
    })
  }
  issue(head,area,input,code){
    need(['taxonomy','ledger'].includes(area))
    return this.#write(head,[{kind:area+'_errors',data:{input,code}}])
  }
  branch(head,d){return this.#write(head,[{kind:'assumption_branches',data:d}])}
  revisions(head,records){
    need(Array.isArray(records))
    return this.#write(head,records.map(data=>({kind:'record_revisions',data})))
  }
  evaluate(head,context,input,anchors=null){
    const status=this.status(recordDigest(head))
    need(status.context===context,'context')
    const data=normalized(input)
    need(sha(studyContext(data.plan))===context&&fingerprint(data.plan)===data.planHash&&
      fingerprint(data.sample)===data.sampleHash,'frozen inputs')
    if(anchors!==null){
      shape(anchors,['plan','sample'])
      need(anchors.plan===data.planHash&&anchors.sample===data.sampleHash,'external pins')
    }
    const result=anchors===null?evaluate(data):evaluateDevelopment(data,anchors.plan,anchors.sample)
    need(data.plan.synthetic===result.synthetic,'evidence lane')
    need(result.activation===false&&result.active_cycle===false,'closed only')
    const summary={study:data.planHash,sample:data.sampleHash,evaluation:sha(result),synthetic:data.plan.synthetic,directions:result.directions,
      controls:result.controls_all_pass,clean:result.e7_clean,reviewers:result.reviewer_count,
      closed:true,protocol:result.eligible_for_decision}
    const saved=this.#write(head,[{kind:'promotion_evaluations',data:summary}])
    return {...saved,study:summary.study,synthetic:summary.synthetic,threshold:summary.protocol,eligible_for_decision:summary.protocol&&!summary.synthetic}
  }
}
