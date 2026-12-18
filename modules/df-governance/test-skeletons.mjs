import test from 'node:test'
import assert from 'node:assert/strict'
import {sha} from '../df-session/canonical.mjs'
import {barrier} from '../df-variants/adapters/v2-loo-eb-canary.mjs'
import {REGISTRY_SHA256, registry, fixture, register, inspect, demo} from './engine/skeletons.mjs'

const {plan,receipt} = fixture()
const reason = changes => register({...plan,...changes}).reason
const observed = changes => inspect(plan,receipt.plan_sha256,{...receipt,...changes})

test('registry is immutable, pinned and inert across all method scopes', () => {
  const r = registry()
  assert.deepEqual(r.methods.map(m => m.id),['M1','M2','M3','M4','M5','M6','M7'])
  assert.equal(r.tier1.length,8)
  assert.equal(r.tier2.length,3)
  assert.equal(r.components.find(c => c.id === 'EBBI').beta_quantile_gamma,0.025)
  assert.ok(Object.values(r.locks).every(x => x === false))
  assert.throws(() => { r.methods[5].scope = 'proposal' })
  assert.throws(() => register({...plan,registry_sha256:sha('other')}))
  assert.equal(demo().registry_sha256,REGISTRY_SHA256)
  for (const method of ['M1','M4','M5']) assert.equal(reason({method}),null)
  for (const [method,why] of [['M2','lookup-only'],['M3','deferred'],['M6','locked'],['unknown','unknown-method']]) {
    assert.equal(reason({method}),why)
  }
  for (const family of ['DESK','OTHER','unknown']) assert.equal(reason({family}),'no-family-guard')
  assert.equal(reason({stage:'G3'}),'scope')
})

test('evaluator-only synthesis, fixed transcription, distinct reviewers and independent peers', () => {
  assert.equal(reason({method:'M7'}),'scope')
  const m7 = {...plan,method:'M7',scope:'evaluator-only'}
  assert.equal(register(m7).reason,'component-scope')
  const components = [...plan.components,'equality-saturation','GE-DSL-transcription']
  assert.equal(register({...m7,components}).required_check,'exact-evaluator')
  assert.equal(reason({components:['predictor-actor','MAP-Elites']}),'component-scope')
  assert.equal(reason({predictor:plan.actor}),'role-overlap')
  assert.equal(reason({components:['predictor-actor','disagreement-detector'],peer:plan.evaluator}),
    'dependent-evaluators')
  assert.throws(() => register({...plan,execute:true}))
})

test('solver scope includes PSD restrictions, shadow limits and LP/MILP roles', () => {
  function check(id,version,form,purpose='record',family='SDP',stage='G0') {
    return reason({family,stage,solver:{id,version,form,purpose,revision:sha(id),
      interface:id === 'HiGHS' ? 'local' : 'direct'},
      components:['predictor-actor','disagreement-detector'],peer:sha('peer')})
  }
  assert.equal(reason({family:'SDP'}),'solver-scope')
  assert.equal(check('Clarabel','0.11.1','psd'),null)
  assert.equal(check('Clarabel','0.11.1','bootstrap-shadow','record','SDP','G1'),'solver-scope')
  assert.equal(check('Clarabel','0.11.0','psd'),'solver-scope')
  assert.equal(check('SCS','3.3.2','non-psd','cross-check'),null)
  assert.equal(check('SCS','3.3.2','psd','cross-check'),'solver-scope')
  assert.equal(check('SCS','3.3.2','non-psd'),'solver-scope')
  assert.equal(check('HiGHS','0.0.1','milp','record','OPT'),null)
  assert.equal(check('HiGHS','0.0.1','lp','cross-check'),null)
  assert.equal(check('HiGHS','0.0.1','lp'),'solver-scope')
  assert.equal(check('HiGHS','0.0.1','psd','cross-check'),'solver-scope')
})

test('blind and timing failures disqualify even perfect matches', () => {
  assert.equal(reason({exposure:'unknown'}),'non-blind')
  for (const changes of [{started:10},{started:9},{exposure:'exposed'},{exposure:'unknown'},
    {controls:'failed'},{verified_check:'unverified'},{disagreement:true},{external_micros:1},
    {information:sha('extra')},{units:sha('other')},{actor:plan.predictor}]) {
    const result = observed({...changes,observed:50})
    assert.equal(result.band_eligible,false)
    assert.equal(result.inside,null)
  }
  const edited = {...plan,band:{...plan.band,half_width:4}}
  assert.equal(inspect(edited,receipt.plan_sha256,receipt).reason,'plan-drift')
})

test('boundary is inclusive. A miss remains visible and earns no score', () => {
  for (const x of [47,53,54,46]) {
    const result = observed({observed:x})
    assert.equal(result.band_eligible,true)
    assert.equal(result.inside,x === 47 || x === 53)
    assert.equal(result.q,null)
    assert.equal(result.admission,false)
    assert.equal(result.activation,false)
  }
})

test('a development barrier checks generated family and meta descriptors by byte digest', () => {
  const {guards} = register(plan)
  const scope = {run:plan.run,context:plan.context,stage:plan.stage,lane:'development'}
  const cache = guards.map(({guard,tier,text}) => ({guard,tier,text,scope}))
  const nodes = [{id:'input',kind:'INTAKE',scope,state:'passed',controls:'pass',depends:[]},
    ...guards.map(({guard:id,tier,digest}) => ({id,kind:tier === 1 ? 'FAM' : 'MC',
      digest,scope,state:'passed',controls:'pass',depends:[tier === 1 ? 'input' : guards[0].guard]})),
    {id:'fixture',kind:'WORK',scope,state:'pending',depends:[guards[1].guard]}]
  const check = () => barrier({scope,nodes,cache,waitedMs:1})
  assert.equal(check().tasks[0].state,'ready')
  cache[0].text += ' '
  assert.equal(check().state,'hold')
})
