import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,writeFileSync,readFileSync,linkSync,rmSync} from 'node:fs'
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {create,verify,preview,pair,reference} from './domain.mjs'
import {sha} from '../df-core/core.mjs'

const expected='e4b674eb5039c172e7956b70c5a28fb9615113ba51668a10a6b1f5e5e1959c21'
const fixed={variant:'dfv1-fixed',transport:'portable',placement:'local',cadence:'manual'}
const adaptive={...fixed,variant:'fdf-adaptive'}
const checker=fileURLToPath(new URL('verify.py',import.meta.url))
const py=p=>spawnSync(process.env.DDF_PYTHON || 'python',['-I','-B','-S',checker,p],
    {encoding:'utf8',timeout:15000})
function sample(fn){
  const dir=mkdtempSync(join(tmpdir(),'df-domain-'))
  try {
    const path=join(dir,'reference')
    fn(path,create(path))
  } finally {
    rmSync(dir,{recursive:true,force:true})
  }
}
function reject(path){
  assert.throws(()=>verify(path))
  const result=py(path)
  assert.equal(result.status,2)
  assert.deepEqual(JSON.parse(result.stderr),{state:'hold',dispatch:false})
}
test('native manifest, no outcome or executable payload',()=>{
  const data=reference()
  assert.equal(sha(data['pack.json']),expected)
  assert.deepEqual(Object.keys(data).sort(),['assumptions.json','backprop_spec.json','clusters.jsonl',
    'controls/index.json','evaluators/index.json','pack.json','pool.jsonl'])
  assert.equal(JSON.parse(data['assumptions.json']).defaultPremise,null)
  assert.deepEqual(JSON.parse(data['evaluators/index.json']).allowed,[])
  assert.deepEqual(JSON.parse(data['controls/index.json']).certified,[])
  assert.equal(JSON.parse(data['backprop_spec.json']).automatic,false)
})
test('same receipt on Python and Node',()=>sample((path,r)=>{
  assert.deepEqual(verify(path),r)
  const other=py(path)
  assert.equal(other.status,0)
  assert.deepEqual(JSON.parse(other.stdout),r)
  assert.equal(r.summary.cases,600)
  assert.equal(r.summary.family.DESK,177)
  assert.equal(Object.keys(r.summary.family).length,12)
  assert.deepEqual(r.summary.tier,{A:86,B:328,C:186})
  assert.equal(r.jobs+r.graded+r.executable,0)
}))
test('new folder only',()=>sample((path,r)=>{
  assert.throws(()=>create(path))
  assert.deepEqual(verify(path),r)
}))
for (const key of Object.keys(reference())){
  test('both reject changes to '+key,()=>sample(path=>{
    const p=join(path,key),x=readFileSync(p)
    x[Math.floor(x.length/2)]^=1
    writeFileSync(p,x)
    reject(path)
  }))
}
test('extra file',()=>sample(path=>{writeFileSync(join(path,'evaluators','extra.txt'),'');reject(path)}))
test('hard link',()=>sample(path=>{linkSync(join(path,'pack.json'),path+'.link');reject(path)}))
test('variant-only pair stays sealed',()=>sample(path=>{
  const r=pair(path,fixed,adaptive,expected)
  assert.equal(new Set(r.arms).size,2)
  assert.equal(r.dispatch||r.unlocked,false)
  assert.equal(r.observations+r.comparisons,0)
  assert.throws(()=>pair(path,fixed,adaptive,sha('other')))
  assert.throws(()=>pair(path,adaptive,fixed,expected))
  for(const patch of [{placement:'hybrid'},{transport:'api'},{cadence:'batch'}])
    assert.throws(()=>pair(path,fixed,{...adaptive,...patch},expected))
}))
test('only bounded settings',()=>sample(path=>{
  for(const variant of ['dfv1-fixed','fdf-adaptive','paper-axiom-conditional','family-foundation-backprop','v2-loo-eb-canary'])
    assert.equal(preview(path,{...fixed,variant}).dispatch,false)
  for(const settings of [{variant:'custom-plugin'},{variant:'unknown'},{dispatch:true},{cadence:'hour'}])
    assert.throws(()=>preview(path,{...fixed,...settings}))
}))
