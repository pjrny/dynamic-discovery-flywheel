import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import {createHash} from 'node:crypto'
import {table,snapshotDigest} from '../snapshot.mjs'
import {sha} from '../../df-kernel/engine/jcs.mjs'
const file=name=>readFileSync(new URL('../'+name,import.meta.url),'utf8')
const text=file('fixtures/history.json')
const view=JSON.parse(text)
const Utilities={DigestAlgorithm:{SHA_256:'sha256'},Charset:{UTF_8:'utf8'},
  computeDigest:(a,x,e)=>Array.from(new Int8Array(createHash(a).update(x,e).digest()))}
const formula=runInNewContext(file('History.gs')+'\nDDF_HISTORY',{Utilities},{timeout:1000})
test('aggregate source and V8 table agree byte for byte',()=>{
  assert.equal(sha(view),snapshotDigest)
  assert.deepEqual(structuredClone(formula(text)),table(view))
  assert.deepEqual(structuredClone(formula(text.trim())),table(view))
})
test('verify each family, full triage and separate follow-up denominators',()=>{
  const [head,...rows]=table(view)
  const sum=k=>rows.reduce((s,r)=>s+r[head.indexOf(k)],0)
  assert.equal(new Set(rows.map(r=>r[0])).size,12)
  for(const row of rows){
    assert.equal(row.slice(2,9).reduce((a,b)=>a+b),row[1])
    assert.equal(row.slice(9,14).reduce((a,b)=>a+b)+row[15],row[1])
  }
  assert.equal(sum('roster'),600)
  assert.equal(sum('CONTINUE'),125)
  assert.equal(sum('PARK'),191)
  assert.equal(sum('DESK'),174)
  assert.equal(rows.find(r=>r[0]==='DESK')[1],177)
  assert.equal(sum('no_G0_row'),184)
  assert.equal(sum('G0_linked_output'),73)
  assert.equal(sum('G1_linked'),6)
  assert.equal(sum('G0_unexecuted'),54)
  assert.equal(sum('G0_scoping'),7)
  assert.equal(sum('G0_wrong_statement'),1)
  assert.equal(sum('G0_reported_only'),281)
})
test('modified snapshots and nonliteral input are denied',()=>{
  for(const invalid of [0,null,{},'','='+text,text.replace('ALG','XXX'),text+text]){
    assert.throws(()=>formula(invalid),/DDF_HISTORY_HELD/)
  }
  const copy=structuredClone(view)
  copy.rows[1].G0.linked_output++
  assert.throws(()=>table(copy))
})
