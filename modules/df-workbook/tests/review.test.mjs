import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { runInNewContext } from 'node:vm'
import { canonical, sha } from '../../df-kernel/engine/jcs.mjs'
import { telemetryPages, readPages } from '../../df-overlays/exchange.mjs'

const source = readFileSync(new URL('../Review.gs',import.meta.url),'utf8')
const bytes = s => createHash('sha256').update(s,'utf8').digest()
const key = s => bytes(s).toString('hex')
const pin = sha('generated-report-test')
const schema = 'df.counters/1'
const row = (batch,family='ENUM',u=1) => ({
  batch,family,checked:u,held:u,deferred:u,withdrawn:u,controlsFailed:u,total:5*u
})
const sample = n => telemetryPages({
  runId:pin,rows:Array.from({length:n},(_,i)=>row(i+1))
})
const cells = pages => pages.map(p=>[p.idempotencyKey,p.body])
const pair = body => [key(body),body]
const held = fn => assert.throws(fn,e=>e.message==='DDF_REVIEW_HELD')
const run = (range,expected) => structuredClone(formula(range,expected))
function script(digest) {
  const Utilities = Object.freeze({ Charset:{UTF_8:'UTF-8'},DigestAlgorithm:{SHA_256:'SHA-256'},
    computeDigest(algorithm,text,charset) {
      assert.equal(algorithm,'SHA-256')
      assert.equal(charset,'UTF-8')
      return digest(text)
    } })
  // Only the checked-in formula is compiled. Cell strings are ordinary arguments.
  return runInNewContext(source+'\nDDF_REVIEW_PAGES',{Utilities},{
    timeout:1000,contextCodeGeneration:{strings:false,wasm:false}
  })
}
const signed = text => Array.from(bytes(text),x=>x>127?x-256:x)
const formula = script(signed)
const header = ['scope','family','batches','checked','held','deferred','withdrawn',
  'controlsFailed','total','pages','retries','nativeExchangeOpen','admission']
const scope = 'OPERATIONAL_ONLY'
function envelope(rows,page=0,report=sha([schema,pin,rows])) {
  const body=canonical({schema,page,report,rows,runId:pin})
  return {cells:pair(body),report}
}

test('one complete report spills typed operational counts and sorted observed families',()=>{
  const data=telemetryPages({runId:pin,rows:[row(9,'SIM',2),row(2),row(2,'SIM',3),row(2)]})
  const input=cells(data.pages)
  input.forEach(Object.freeze)
  Object.freeze(input)
  assert.deepEqual(run(input,data.report),[
    header,
    [scope,'ALL',3,6,6,6,6,6,30,1,0,false,false],
    [scope,'ENUM',1,1,1,1,1,1,5,'','',false,false],
    [scope,'SIM',2,5,5,5,5,5,25,'','',false,false]
  ])
})

test('full 2048 rows agree with public decoder on reordered pages and exact retries',()=>{
  const families='ENUM SIEVE ALG OPT SIM SDP DP DESK GRAPHON QEC TDA OTHER'.split(' ')
  const rows=Array.from({length:2048},(_,i)=>row(i+1,families[i%families.length],200000))
  const {pages,report}=telemetryPages({runId:pin,rows})
  const replay=[...pages,...pages].reverse()
  const back=readPages(replay,report)
  const output=run(cells(replay),report)
  assert.equal(output.length,14)
  assert.deepEqual(output[1],[scope,'ALL',back.rows.length,409600000,409600000,409600000,
    409600000,409600000,2048000000,pages.length,back.retries,false,false])
  assert.deepEqual(output.slice(2).map(x=>x[1]),families.sort())
  for (const r of output.slice(2)) {
    assert.equal(r[header.indexOf('total')],back.rows.filter(v=>v.family===r[1]).reduce((n,x)=>n+x.total,0))
  }
})

test('4096-byte page passes, 4097 bytes or 33 rows fail even when fully rehashed',()=>{
  const rows=Array.from({length:32},(_,i)=>row(i+1000,i===10?'OTHER':'ENUM',i<10?1000:100))
  const {pages,report}=telemetryPages({runId:pin,rows})
  assert.equal(Buffer.byteLength(pages[0].body),4096)
  assert.equal(run(cells(pages),report)[1][2],32)
  rows[11].family='OTHER'
  const long=envelope(rows)
  assert.equal(Buffer.byteLength(long.cells[1]),4097)
  held(()=>formula([long.cells],long.report))
  const tooMany=envelope(Array.from({length:33},(_,i)=>row(i+1)))
  assert(tooMany.cells[1].length<4096)
  held(()=>formula([tooMany.cells],tooMany.report))
})

test('retry ceiling and 2048 row ceiling are independent',()=>{
  const {pages,report}=sample(1)
  const replay=Array(4096).fill(cells(pages)[0])
  assert.equal(run(replay,report)[1][header.indexOf('retries')],4095)
  held(()=>formula([...replay,replay[0]],report))
  const rows=Array.from({length:2049},(_,i)=>row(i+1))
  const report2=sha([schema,pin,rows])
  const ranges=Array.from({length:65},(_,i)=>envelope(rows.slice(32*i,32*i+32),i,report2).cells)
  held(()=>formula(ranges,report2))
})

test('a valid report pin cannot authorize missing, conflicting or split pages',()=>{
  const {pages,report}=sample(65)
  const input=cells(pages)
  held(()=>formula(input.slice(1),report))
  held(()=>formula(input.slice(0,-1),report))
  held(()=>formula([...input,input[0].map((v,i)=>i?v:sha('stale'))],report))
  held(()=>formula(input,sha('other')))
  held(()=>formula([[sha('wrong key'),input[0][1]],...input.slice(1)],report))
  const modified=JSON.parse(pages[0].body)
  modified.rows[0].held++
  modified.rows[0].checked--
  held(()=>formula([...input,pair(canonical(modified))],report))
  held(()=>formula([pair(canonical(modified)),...input.slice(1)],report))
  const split=[envelope([row(1)],0,report),envelope([row(2)],1,report)]
  held(()=>formula(split.map(x=>x.cells),report))
  const two=sample(2)
  held(()=>formula([envelope([row(1)],0,two.report).cells,envelope([row(2)],1,two.report).cells],two.report))
  held(()=>formula([input[0],pair(pages[1].body.replace(pin,sha('other run'))),input[2]],report))
})

test('malformed envelopes, raw fields, duplicated keys and alternate encodings are refused',()=>{
  const {pages,report}=sample(1)
  const b=pages[0].body
  for (const bad of [
    b.replace('"batch":1','"batch":1,"batch":1'),
    b.replace('"batch":1','"batch":1.0'),b.replace('ENUM','\\u0045NUM'),
    b.replace('ENUM','Ã©'),b.replace('ENUM','EXTRA'),
    b.replace('"page":0','"page":-0'),b.replace('"page":0','"page":1'),
    b.replace(schema,'df.counters/2'),b.replace('{"page":','{"note":"sample","page":'),
    ' '+b,b+'\n','{not JSON}','=1+1','<script>bad</script>','+123','-4','@data',
    JSON.stringify({...JSON.parse(b),__other__:123}), 'null','{"__proto__":{}}'
  ]) held(()=>formula([pair(bad)],report))
})

test('recomputed hashes never excuse invalid batches, statuses, order or counter data',()=>{
  for (const delta of [{batch:0},{batch:1000001},{batch:'1'},{family:'=1+1'},{family:'UNKNOWN'},
    {held:-1,checked:3},{controlsFailed:false},{held:0.5,checked:1.5},{total:9},
    {checked:1000000,total:1000004},{notes:'free text'},{q:0},{status:'pass'}]) {
    const bad=envelope([{...row(1),...delta}])
    held(()=>formula([bad.cells],bad.report))
  }
  for (const rows of [[],[row(1,'SIM'),row(1,'ALG')],[row(1),row(1)],[row(3),row(1)],[row(1,'DESK',0)]]) {
    const bad=envelope(rows)
    held(()=>formula([bad.cells],bad.report))
  }
})

test('reject malformed ranges, scalar values, getter cells and invalid digests without disclosure',()=>{
  const {pages,report}=sample(1)
  const input=cells(pages)
  const [k,v]=input[0]
  let seen=0
  const pairWithGetter=[k,v]
  Object.defineProperty(pairWithGetter,'1',{get(){seen++;return v}})
  for (const invalid of [null,'',[],input[0],new Array(1),[[k]],[[k,v,1]],[[k,null]],[[k,42]],
    [[k,'']],['=1+1'],[['',v]],[[k.toUpperCase(),v]],[[k,v],['','']],[pairWithGetter]])
    held(()=>formula(invalid,report))
  for (const invalid of [null,'',0,[report],report.toUpperCase(),report+' ',report+'\n'])
    held(()=>formula(input,invalid))
  held(()=>formula(input,report,'extra'))
  assert.equal(seen,0)
  for (const mock of [()=>[],()=>Array(32).fill(300),()=>{throw Error('sample')},()=>Array(32).fill(0)])
    held(()=>script(mock)(input,report))
})
