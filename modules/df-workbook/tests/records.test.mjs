import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {identity,readChain} from '../records.mjs'
import {sha,canonical} from '../../df-kernel/engine/jcs.mjs'

const fixture=JSON.parse(readFileSync(new URL('../fixtures/record-pair.json',import.meta.url),'utf8'))
const pins={partition:'generated',head:'aecafa56598d7f928677177bfada8f49a5d0b0931cb253a649cb5b0b0f8cc0dd',
  contract:'7da6cc6c62db06746da6791c868ed3c1542590ec5552d6c018c1532dacad2c51',
  knowledge:'6e4a7fbca5bcfb4cd8962e5a46fdc9c494404a1a0edab396c0041632c38bb539',
  evidence:'SYNTHETIC_CONTRACT_TEST'}
const rows=()=>structuredClone(fixture.events)
const rehash=({record_hash,...record})=>({...record,record_hash:sha(record)})
test('two generated Python records and outbox edges match in Node',()=>{
  const actual=readChain(rows(),pins)
  assert.equal(actual.records,2)
  assert.equal(actual.revisions,1)
  assert.equal(actual.head,fixture.head)
  assert.equal(actual.score,null)
  assert.equal(actual.admission||actual.dispatch||actual.comparison,false)
  for(const e of rows())assert.equal(identity(e.record),e.record_id)
  assert.deepEqual(readChain(canonical(rows()),pins),actual)
})
test('record identity cannot establish matching contracts',()=>{
  const original=rows()[0].record
  const changed=rehash({...original,run_contract_digest:sha('different')})
  assert.equal(identity(original),identity(changed))
  assert.notEqual(original.record_hash,changed.record_hash)
  for(const key of Object.keys(pins))assert.throws(()=>readChain(rows(),{...pins,[key]:sha('changed')}))
})
test('normalize omitted supersedes, reject extra properties or invalid links even after rehash',()=>{
  const rec=rows()[0].record
  delete rec.supersedes
  assert.equal(identity(rec),rec.record_id)
  const second=rows()[1].record
  for(const patch of [{parent_ids:['a','a']},{artifact_refs:['s','s']},{other:1},
    {supersedes:second.record_id},{payload:null},{occurred_at:'bad'},{evidence_class:'other'}]){
    assert.throws(()=>identity(rehash({...second,...patch})))
  }
})
test('do not silently equate a wider numeric or Unicode profile',()=>{
  const rec=rows()[0].record
  for(const v of [0.5,2**55,'\u2600'])assert.throws(()=>identity(rehash({...rec,payload:{v}})))
  assert.throws(()=>identity(canonical(rec).replace('"step":1','"step":1.0')))
  assert.throws(()=>identity(JSON.stringify(rec,null,2)))
})
test('out-of-order, truncated and duplicated events cannot pass',()=>{
  for(const events of [[],rows().reverse(),rows().slice(0,1),[...rows(),...rows()]])
    assert.throws(()=>readChain(events,pins))
  for(const patch of [{partition_name:'other'},{event_type:'changed'},{event_id:4},{previous_event_hash:sha('other')}]){
    const events=rows()
    Object.assign(events[1],patch)
    assert.throws(()=>readChain(events,pins))
  }
})
