// A narrow record and outbox reader for the Python rebuild. No model or database.
import {canonical,parse,sha} from '../df-kernel/engine/jcs.mjs'

const need=ok=>{if(!ok)throw Error('record-held')}
const exact=(x,fields)=>need(x && typeof x==='object' && !Array.isArray(x) &&
  Object.keys(x).length===fields.length && fields.every(name=>Object.hasOwn(x,name)))
const fields='schema_version record_type record_id occurred_at framework_version run_contract_digest information_set_root parent_ids artifact_refs evidence_class payload supersedes record_hash'.split(' ')
const classes='CANONICAL_RECOMPUTATION PROSPECTIVE_BLIND HISTORIC_LEDGER_REPLAY EXPOSED_COMPARISON CLAIMED_LIVE_UNVERIFIED DETERMINISTIC_DRY_RUN SYNTHETIC_CONTRACT_TEST REPORTED_PRE_H2H_BASELINE DESIGN_CONTRACT'.split(' ')
const pin=x=>typeof x==='string' && /^[a-f0-9]{64}$/.test(x)
const label=x=>typeof x==='string' && /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,159}$/.test(x)

function portable(x,depth=0){
  need(depth<=20)
  if(typeof x==='number')need(Number.isSafeInteger(x))
  if(typeof x==='string')need(/^[ -~]*$/.test(x))
  if(x && typeof x==='object'){
    for(const [k,v] of Object.entries(x)){
      need(/^[ -~]+$/.test(k))
      portable(v,depth+1)
    }
  }
}

// Raw JSON must be canonical. Otherwise a 1.0 could silently become 1 in JS.
function snapshot(value){
  if(typeof value==='string'){
    const x=parse(value)
    need(canonical(x)===value)
    return x
  }
  return parse(canonical(value))
}

function verify(x){
  if(x && !Object.hasOwn(x,'supersedes'))x.supersedes=null
  exact(x,fields)
  portable(x)
  const {record_hash:hash,...body}=x
  need(x.schema_version==='df-record/v1' && x.framework_version==='df-rebuild-0.1.0' &&
    classes.includes(x.evidence_class) && label(x.record_id) && label(x.record_type) &&
    pin(x.run_contract_digest) && pin(x.information_set_root) &&
    typeof x.occurred_at==='string' && /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(x.occurred_at) &&
    Number.isFinite(Date.parse(x.occurred_at)) && new Date(x.occurred_at).toISOString()===x.occurred_at &&
    (x.supersedes===null || (label(x.supersedes) && x.supersedes!==x.record_id)) &&
    x.payload && !Array.isArray(x.payload) && typeof x.payload==='object')
  for(const list of [x.parent_ids,x.artifact_refs]){
    need(Array.isArray(list) && list.length<=256 && list.every(label) && new Set(list).size===list.length)
  }
  need(sha(body)===hash)
  return x
}

export function identity(raw){
  const {record_type,occurred_at,payload,parent_ids,supersedes}=verify(snapshot(raw))
  return 'rec_'+sha({record_type,occurred_at,payload,parent_ids,supersedes}).slice(0,24)
}

// This optional profile expects a full, externally pinned, single-partition replay.
// Mixed contracts, implicit event type changes and remote references are outside it.
export function readChain(input,expected){
  const events=snapshot(input), pins=snapshot(expected)
  exact(pins,['head','partition','contract','knowledge','evidence'])
  need(pin(pins.head)&&label(pins.partition)&&pin(pins.contract)&&pin(pins.knowledge)&&classes.includes(pins.evidence))
  need(Array.isArray(events)&&events.length>0&&events.length<=1024)
  const ids=new Set()
  let previous='0'.repeat(64),revisions=0
  for(const [i,event] of events.entries()){
    exact(event,['event_id','partition_name','event_type','previous_event_hash','event_hash','record_id','record_hash','record'])
    const r=verify(event.record)
    need(!ids.has(r.record_id) && event.record_id===r.record_id && event.record_hash===r.record_hash &&
      r.run_contract_digest===pins.contract && r.information_set_root===pins.knowledge &&
      r.evidence_class===pins.evidence && r.parent_ids.every(id=>ids.has(id)))
    if(r.supersedes!==null){need(ids.has(r.supersedes));revisions++}
    need(event.event_id===i+1 && event.previous_event_hash===previous && event.partition_name===pins.partition &&
      event.event_type===r.record_type && event.event_hash===sha({previous_event_hash:previous,
        record_hash:r.record_hash,partition_name:pins.partition,event_type:event.event_type}))
    ids.add(r.record_id)
    previous=event.event_hash
  }
  need(previous===pins.head)
  return {schema:'df.record-review/1',records:ids.size,revisions,head:previous,evidence:pins.evidence,
    status:'format-verified',admission:false,dispatch:false,comparison:false,score:null}
}
