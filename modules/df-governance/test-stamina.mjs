import test from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {randomBytes} from 'node:crypto'
import {sha} from '../df-session/canonical.mjs'
import {sample,finish} from '../df-variants/variants.mjs'
import {Kernel} from '../df-variants/engine/variant-adapter.mjs'
import {makeProfile,verifyProfile,fixture as base,demo as defaults} from './engine/stamina-profile.mjs'
import {decide,fixture} from './engine/stopping-matrix.mjs'
import {exposurePin,startExposure,appendExposure,compareV2} from './engine/compare-v2.mjs'

const p = defaults(), pin = p.profile_sha256
const event = fixture(p)
const decideOn = changes => decide(p,pin,{...event,...changes})
const signal = {verified:true,nontrivial:true,variance:0.01,relative_error:0.001}
const flat = {informative:false,g2Dampening:false}
const loops = Array(4).fill(flat)
const start = startExposure(sha('study'),{proof:sha('first'),status:'sealed'})

test('frozen invariants survive every allowed stamina edit', () => {
  const edit = {cohort_subset:[1,4],loop_horizon:6,stagnation_window_sec72:5,
    compute_budget:{budgetMs:2000,budget_usd:0},ebbi_epsilon_floor:0.2,
    conditional_paper_premises:[sha('premise')]}
  for (const [k,v] of Object.entries(edit)) {
    const fork = makeProfile(base(),{[k]:v})
    assert.notEqual(fork.profile_sha256,pin)
    assert.equal(fork.verification_sha256,p.verification_sha256)
    assert.equal(fork.tags[0],'CROSS-VERSION')
    assert.throws(() => verifyProfile(fork,pin))
    assert.deepEqual(verifyProfile(fork,fork.profile_sha256),fork)
  }
  const fork = makeProfile(base(),edit)
  assert.equal(fork.tags[1],'ASSUMPTION-DIVERGENCE')
  assert.notEqual(fork.assumption_profile_sha256,p.assumption_profile_sha256)
  assert.throws(() => { fork.verification.q_grades[0] = 0.1 })
  assert.throws(() => verifyProfile({...p,verification:{...p.verification,lean:true}},pin))
  for (const bad of [{cohort_subset:[0,0]},{cohort_subset:[100]},{cohort_subset:[2,1]},
    {compute_budget:{budgetMs:10001,budget_usd:0}},{compute_budget:{budgetMs:10,budget_usd:1}},
    {m6:true},{controls_first:false},{stagnation_window_sec72:0},{ebbi_epsilon_floor:0.36},
    {conditional_paper_premises:[sha(1),sha(2),sha(3)]}]) assert.throws(() => makeProfile(base(),bad))
})

test('P0 outranks all later stops. Failed and interrupted controls stay distinct', () => {
  for (const hard of [{m6_contract_sha256:sha('changed')},{dualDisagreement:true},{aborts:3},
    {unexpectedWitness:true},{quarantineAccess:true},{m6:true},{g3:true},{lean:true}]) {
    const r = decideOn({...hard,signal,nb2:true,interruption:'oom',loops})
    assert.equal(r.priority,0)
    assert.equal(r.action,'operator-hold')
    assert.equal(r.q,null)
  }
  assert.equal(decideOn({aborts:2,controls:'failed'}).action,'repair-hold')
  assert.equal(decideOn({controls:'unknown',interruption:'timeout'}).action,'pause')
  assert.throws(() => decideOn({profile:sha('stale')}))
})

test('P1 requires verified nontrivial movement and the pinned variance floor', () => {
  const r = decideOn({signal,nb2:true,spentMs:10000,loops})
  assert.equal(r.priority,1)
  assert.equal(r.q_hold,1)
  assert.equal(r.q,null)
  assert.equal(r.activation,false)
  assert.equal(decideOn({signal:{...signal,nontrivial:false}}).priority,null)
  assert.equal(decideOn({signal:{...signal,verified:false}}).priority,0)
  assert.equal(decideOn({signal:{...signal,variance:0}}).priority,2)
})

test('P2 exact upper stop, deterministic violation, disagreement and one small probe', () => {
  const scope = {run:event.run,context:pin,lane:'development',stage:'G0'}
  const events = ['a','b'].map(id => ({id,scope,controls:'pass',exposure:'sealed',status:'verified',
    confounded:false,source:sha(id),independent:true,violation:true,loop:1}))
  const monitor = {context:{order:['a','b'],scope,deterministic:false},events}
  assert.equal(decideOn({monitor,nb2:true,loops}).reason,'upper-bound')
  monitor.context.deterministic = true
  assert.equal(decideOn({monitor}).reason,'deterministic-violation')
  assert.equal(decideOn({nb2:true,spentMs:10000}).action,'escalate')
  const low = {...signal,relative_error:0.01}
  assert.deepEqual(decideOn({signal:low}).probe,{count:1,cost:'S',budget_hold:false})
  assert.equal(decideOn({signal:low,probeUsed:true}).priority,null)
  assert.equal(decideOn({signal:{...low,relative_error:0.011}}).priority,null)
})

test('P3 preserves verified prefixes and splits only the suffix. Checked work cannot replay as a new prefix', () => {
  const prefix = {job:event.job,outputs:[sha(1),sha(2)]}
  prefix.replay = sha({...prefix,lo:0})
  const args = {prefix,interruption:'oom',loops}
  const r = decideOn(args)
  assert.equal(r.cursor,2)
  assert.equal(r.coverage,'sampled')
  const [left,right] = r.refinement.parts
  assert.deepEqual([left.lo,left.hi,right.hi],[2,right.lo,16])
  assert.equal(decideOn({...args,range:{lo:1,hi:16,depth:0}}).reason,'replay-mismatch')
  assert.equal(decideOn({...args,job:sha('different-job')}).reason,'replay-mismatch')
  assert.equal(decideOn({...args,range:{lo:0,hi:16,depth:4}}).reason,'DESK_MAX_DEPTH')
  const one = decideOn({...args,range:{lo:0,hi:3,depth:0}})
  assert.equal(one.action,'requires-refinement')
  assert.equal(one.refinement.parts.length,3)
  for (const cap of [{externalMicros:1},{spentMs:10000},{spentMs:9990,reservedMs:10}]) {
    const pause = decideOn({...args,...cap})
    assert.equal(pause.action,'pause')
    assert.equal(pause.cursor,2)
  }
})

test('P4 requires consecutive events and a closed boundary', () => {
  const damp = {...flat,g2Dampening:true}
  assert.equal(decideOn({loops:[damp,damp]}).reason,'dampening')
  assert.equal(decideOn({loops:[damp,flat,damp]}).priority,null)
  assert.equal(decideOn({loops}).reason,'stagnation')
  assert.equal(decideOn({loops,active_cycle:true}).action,'await-boundary')
  assert.equal(decideOn({loops:[flat,{...flat,informative:true},flat,flat]}).reason,'horizon')
  assert.equal(decideOn({loops}).action,'close-loop')
})

test('exposure cannot be cleared, duplicated or rolled back against an anchored head', () => {
  for (const status of ['unknown','exposed']) {
    const exposed = appendExposure(start,start.head,{proof:sha('late'),status})
    const resealed = appendExposure(exposed,exposed.head,{proof:sha('new'),status:'sealed'})
    assert.equal(resealed.state,'TAINTED_ANALYSIS_ONLY')
    assert.throws(() => appendExposure(start,resealed.head,{proof:sha('new'),status:'sealed'}))
    assert.throws(() => appendExposure(exposed,exposed.head,{proof:sha('late'),status:'sealed'}))
  }
})

// Exercise the trusted kernel on four synthetic tokens only.
function pair(fn) {
  const dir = mkdtempSync(join(tmpdir(),'df-gates-'))
  const opened = []
  function arm(variant,profile=p,tier='single-model-stateless') {
    const c = sample(variant)
    const binding = {profile,profile_sha256:profile.profile_sha256,history:start,exposure_head:start.head,
      isolation_tier:tier,slot:0}
    c.pins.exposure = exposurePin(binding)
    c.pins.assumptions = profile.assumption_profile_sha256
    c.windowMs = profile.dials.compute_budget.budgetMs
    c.hi = 4
    const k = Kernel.init(join(dir,opened.length+'.session.sqlite'),randomBytes(32),c)
    opened.push(k)
    return [k,{config:c,binding,head:finish(k,c).head}]
  }
  try { fn(arm) } finally {
    for (const k of opened) k.close()
    rmSync(dir,{recursive:true})
  }
}

test('journal comparison rejects altered manifests and keeps exposure sticky after closing', () => pair(arm => {
  const a = arm('dfv1-fixed'), b = arm('fdf-adaptive')
  const r = compareV2(...a,...b)
  assert.equal(r.status,'same-output')
  assert.equal(r.rate,null)
  assert.equal(r.independent,false)
  assert.throws(() => compareV2(...a,b[0],{...b[1],head:sha('wrong')}))
  assert.throws(() => compareV2(...a,b[0],{...b[1],binding:{...b[1].binding,isolation_tier:'separate-operator'}}))
  const h = appendExposure(start,start.head,{status:'exposed',proof:sha('late')})
  b[1].binding = {...b[1].binding,history:h,exposure_head:h.head}
  assert.equal(compareV2(...a,...b).status,'TAINTED_ANALYSIS_ONLY')
}))

test('profile and premise forks stay separate across journals and contracts', () => pair(arm => {
  const a = arm('dfv1-fixed')
  for (const [edit,status] of [[{loop_horizon:8},'CROSS-VERSION'],
    [{conditional_paper_premises:[sha('branch')]},'ASSUMPTION-DIVERGENCE']]) {
    const b = arm('fdf-adaptive',makeProfile(base(),edit))
    assert.equal(compareV2(...a,...b).status,status)
  }
  const native = makeProfile({...base(),contract:'DFv1-native-191',cohort_sha256:sha('native')})
  for (const tier of ['single-model-stateless','multi-model-heterogeneous','separate-operator']) {
    const result = compareV2(...arm('dfv1-fixed',native,tier),...arm('fdf-adaptive',native,tier))
    assert.equal(result.rate,null)
    assert.equal(result.independent,false)
  }
}))
