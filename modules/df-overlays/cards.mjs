// Data-only overlays. A trusted coordinator supplies the independently sealed context.
import { canonical, parse, sha } from '../df-kernel/engine/jcs.mjs'

const BASE = {
  framework:'fw-2026-12-09-r2', commit:'ea91f118396c79199bc4e954ff6f593dbc3d37f8',
  pool:'51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0',
  governance:'66a9b87e96540764f25c4d5e3bd238c6be50a6431691c7f2604061f40a91f052',
  methods:'5c6e9b99441b095d6cdee638492d9bb1ef3df403eda08447cad7bc530dca972d'
}
const NATIVE_TITLES = 'b571b00b681d78ef3451fc4e927e38e0a28e8b47400844c7b526295482c5c78f'
const MATH = 'a751b376fb5bc39774a25b674fc4aeda65baca90f2a4a42c145d19bb858a5e26'
const CLASS = {
  ENUM:'exact_match', ALG:'exact_match', DP:'exact_match', SIEVE:'exact_match',
  OPT:'hybrid_bound_exact', GRAPHON:'statistic_bearing', SIM:'statistic_bearing',
  SDP:'statistic_bearing', QEC:'statistic_bearing', TDA:'statistic_bearing'
}
const SLOTS = {
  M1:'exact-evaluator', M2:'lookup-only', M3:'deferred', M4:'independent-filter',
  M5:'held-out-data', M7:'exact-evaluator'
}
const requireThat = (ok, reason) => { if (!ok) throw new TypeError(reason) }
const record = x => x !== null && typeof x === 'object' && !Array.isArray(x)
const wire = x => parse(typeof x === 'string' ? x : canonical(x))
const shape = (x,keys) => requireThat(record(x) && Object.keys(x).length === keys.length &&
  keys.every(k=>Object.hasOwn(x,k)), 'fields')
const match = (v, re) => typeof v === 'string' && re.test(v)
const pin = v => requireThat(match(v,/^[a-f0-9]{64}$/) && new Set(v).size > 1, 'digest')
const token = x => requireThat(match(x,/^H_[a-f0-9]{32}$/), 'handle')
const count = n => Number.isSafeInteger(n) && n > 0

function verifyParent(c) {
  shape(c,['schema','phase','cycle','synthetic','parent','roster','approval'])
  requireThat(c.schema === 'df.overlay-context/1' && c.phase === 'closed' &&
    typeof c.synthetic === 'boolean','cycle')
  pin(c.cycle)
  const p = c.parent
  shape(p,[...Object.keys(BASE),'domain','registry','assumptions','profile','family','metric_class'])
  requireThat(Object.keys(BASE).every(k=>p[k] === BASE[k]),'base')
  for (const k of ['domain','registry','assumptions','profile']) pin(p[k])
  requireThat(match(p.family,/^[A-Z][A-Z0-9_]{0,31}$/) &&
    ['exact_match','hybrid_bound_exact','statistic_bearing'].includes(p.metric_class),'metric')
  if (p.domain === MATH) requireThat(CLASS[p.family] === p.metric_class,'math family')
  const a = c.approval
  shape(a,['producer','reviewer','manifest','controls','evidence','rights','attribution','safety'])
  for (const key of ['producer','reviewer','manifest','controls','evidence']) pin(a[key])
  requireThat(a.producer !== a.reviewer && a.rights === 'cleared' &&
    a.attribution === 'checked' && a.safety === 'cleared','review')
}

function verifyPair(pair,synthetic) {
  shape(pair,['positive','negative'])
  for (const [key,outcome] of [['positive','PASS'],['negative','CONTROL_FAIL']]) {
    const obs = pair[key]
    shape(obs,['fixture','observed','evidence'])
    pin(obs.fixture); pin(obs.evidence)
    requireThat(obs.observed === outcome,'smoke')
  }
  requireThat(pair.positive.fixture !== pair.negative.fixture &&
    pair.positive.evidence !== pair.negative.evidence,'reused control')
  const known = storageControl()
  if (synthetic) requireThat(sha(pair) === sha(known),'generated control')
  else for (const key of ['positive','negative'])
    requireThat(pair[key].fixture !== known[key].fixture && pair[key].evidence !== known[key].evidence,'generated control')
}

function shard(rows, controls, c) {
  shape(controls,['subject','pair','checks'])
  shape(c.roster,['native','extra'])
  const {native,extra} = c.roster
  requireThat(Array.isArray(native) && native.length > 0 && Array.isArray(extra),'roster')
  if (!c.synthetic) requireThat(native.length === 600 &&
    sha(native.toSorted()) === NATIVE_TITLES,'native roster')
  verifyPair(controls.pair,c.synthetic)
  const seen = new Set(), handles = new Set(), evidence = new Set()
  for (const key of [...native,...extra]) {
    pin(key); requireThat(!seen.has(key),'duplicate roster'); seen.add(key)
  }
  requireThat(Array.isArray(rows) && rows.length > 0 && rows.length <= 1000 &&
    Array.isArray(controls.checks) && controls.checks.length === rows.length,'row count')
  let oeis = 0
  for (const [i,row] of rows.entries()) {
    shape(row,['id','statementHash'])
    token(row.id); pin(row.statementHash)
    requireThat(!handles.has(row.id) && !seen.has(row.statementHash),'duplicate row')
    handles.add(row.id); seen.add(row.statementHash)
    const r = controls.checks[i]
    shape(r,['row','source','oeis','fidelity','translation','novelty','probe','elapsed_ms','evidence'])
    pin(r.source); pin(r.evidence)
    requireThat(r.row === sha(row) && !evidence.has(r.evidence) && typeof r.oeis === 'boolean' &&
      r.fidelity === 'signed' && r.translation === 'round-trip' && r.novelty === 'reviewed','row review')
    requireThat(count(r.elapsed_ms) && r.elapsed_ms <= 2000 && r.probe === 'no-counterexample','G0')
    evidence.add(r.evidence)
    if (r.oeis) oeis++
  }
  requireThat(20 * oeis < 3 * rows.length,'OEIS share')
  return {count:rows.length,oeis}
}

// A tiny closed, deterministic storage model. The cap clips overflow before the next tick.
// A planted bad trace preserves the final state but corrupts an intermediate step.
export function storageControl() {
  const ticks = [3,4,-2,-8,1], trace = [2]
  for (const tick of ticks) trace.push(Math.max(0,Math.min(6,trace.at(-1)+tick)))
  const observe = expected => ({
    fixture:sha({ticks,expected}),
    observed:canonical(trace) === canonical(expected) ? 'PASS' : 'CONTROL_FAIL',
    evidence:sha({ticks,expected,trace})
  })
  return {positive:observe([2,5,6,4,0,1]),negative:observe([2,5,7,4,0,1])}
}

function checkReading(reading, mode) {
  const stats = mode === 'statistic'
  shape(reading, ['coverage','certificate','scope','outcome',...(stats ? ['statistic','threshold'] : [])])
  pin(reading.scope); pin(reading.outcome)
  if (reading.coverage === 'sampled') requireThat(reading.certificate === null,'sample certificate')
  else {
    requireThat(!stats && ['bound','sieve'].includes(reading.coverage),'coverage')
    pin(reading.certificate)
  }
  if (stats) {
    const {statistic,threshold} = reading
    requireThat(Number.isFinite(statistic) && Number.isFinite(threshold),'margin pair')
    // Keep signed or zero measurements intact. No artificial epsilon.
    const margin_orders = statistic > 0 && threshold > 0
      ? Math.abs(Math.log10(statistic)-Math.log10(threshold)) : null
    return {coverage:reading.coverage,statistic,threshold,margin_orders}
  }
  return {coverage:reading.coverage}
}

function card(spec, controls, c, kind) {
  requireThat(c.roster === null,'card roster')
  shape(spec,['slot','guard','metric_class','mode','wrapper','lock','smoke'])
  const {slot,guard,metric_class,mode} = spec
  requireThat(typeof slot === 'string' && Object.hasOwn(SLOTS,slot) && SLOTS[slot] === guard,'parent slot')
  requireThat(metric_class === c.parent.metric_class,'metric mismatch')
  shape(controls,['subject','host','pair','reading','guard_evidence'])
  if (slot === 'M2' || slot === 'M3') {
    requireThat(kind === 'method' && mode === 'descriptor' &&
      [spec.wrapper,spec.lock,spec.smoke,controls.host,controls.pair,controls.reading,
       controls.guard_evidence].every(v=>v === null),'restricted slot')
    return {slot,guard,descriptor:true}
  }
  for (const key of ['wrapper','lock','smoke']) pin(spec[key])
  pin(controls.guard_evidence)
  requireThat(['exact','statistic'].includes(mode) &&
    (metric_class === 'hybrid_bound_exact' || metric_class === (mode === 'exact' ? 'exact_match' : 'statistic_bearing')) &&
    (guard !== 'exact-evaluator' || mode === 'exact'),'measurement')
  const h = controls.host
  shape(h,['sandbox','network','threads','runtime','attestation','wrapper','lock','smoke'])
  pin(h.runtime); pin(h.attestation)
  requireThat(h.sandbox === (c.synthetic ? 'generated' : 'isolated') && h.network === false &&
    h.threads === 1 && h.wrapper === spec.wrapper && h.lock === spec.lock && h.smoke === spec.smoke,'host')
  verifyPair(controls.pair,c.synthetic)
  return {slot,guard,...checkReading(controls.reading,mode)}
}

export function inspect(bundle, context) {
  bundle = wire(bundle)
  const {manifest:m,payload,controls} = bundle
  const c = wire(context)
  shape(bundle,['manifest','payload','controls'])
  verifyParent(c)
  shape(m,['schema','kind','id','source_commit','synthetic','parent','cycle','roster','payload'])
  token(m.id)
  requireThat(m.schema === 'df.overlay/1' && ['shard','method','simulator'].includes(m.kind) &&
    match(m.source_commit,/^[a-f0-9]{40}$/) && new Set(m.source_commit).size > 1,'manifest')
  const manifest = sha(m)
  requireThat(m.synthetic === c.synthetic && m.parent === sha(c.parent) && m.cycle === c.cycle && m.roster === sha(c.roster) &&
    m.payload === sha(payload) && manifest === c.approval.manifest && record(controls) &&
    controls.subject === manifest && sha(controls) === c.approval.controls,'binding')
  const detail = m.kind === 'shard' ? shard(payload,controls,c) : card(payload,controls,c,m.kind)
  return {schema:'df.overlay-review/1',kind:m.kind,state:detail.descriptor ? 'descriptor-only' : 'review-only',
    synthetic:c.synthetic,overlay_sha256:sha(bundle),context_sha256:sha(c),parent_sha256:m.parent,
    ...detail,nativeComparable:false,dispatch:false,admission:false,activation:false,jobs:0,score:null}
}

export function fixture(kind='shard', size=7) {
  requireThat(['shard','method','simulator'].includes(kind) && count(size) && size <= 1000,'fixture')
  const batch = kind === 'shard'
  const handle = x => 'H_'+sha(x).slice(0,32)
  const parent = {...BASE,domain:MATH,registry:sha('registry'),profile:sha('profile'),
    assumptions:sha('premise'),family:'ENUM',metric_class:'exact_match'}
  const cycle = sha('generated boundary')
  const roster = batch ? {native:[sha('generated parent')],extra:[]} : null
  const payload = batch ? Array.from({length:size},(_,i)=>({id:handle(i),statementHash:sha(['case',i])})) :
    {slot:'M1',guard:'exact-evaluator',metric_class:parent.metric_class,mode:'exact',
     wrapper:sha('wrapper'),lock:sha('lock'),smoke:sha('smoke')}
  const manifest = {schema:'df.overlay/1',kind,synthetic:true,id:handle(kind),source_commit:sha('generated snapshot').slice(0,40),
    parent:sha(parent),cycle,roster:sha(roster),payload:sha(payload)}
  const subject = sha(manifest), pair = storageControl()
  const controls = batch ? {subject,pair,checks:payload.map((row,i)=>({
    row:sha(row),source:sha(['source',i]),oeis:i === 0 && size >= 7,fidelity:'signed',
    translation:'round-trip',novelty:'reviewed',probe:'no-counterexample',elapsed_ms:2,evidence:sha(['proof',i])
  }))} : {subject,pair,guard_evidence:sha('guard'),host:{
    sandbox:'generated',network:false,threads:1,runtime:sha('runtime'),attestation:sha('host'),
    wrapper:payload.wrapper,lock:payload.lock,smoke:payload.smoke
  },reading:{coverage:'sampled',scope:sha('ticks'),certificate:null,outcome:sha(pair)}}
  const approval = {producer:sha('maker'),reviewer:sha('checker'),manifest:subject,controls:sha(controls),
    evidence:sha('review'),rights:'cleared',attribution:'checked',safety:'cleared'}
  const context = {schema:'df.overlay-context/1',phase:'closed',cycle,synthetic:true,parent,roster,approval}
  return {bundle:{manifest,payload,controls},context}
}

export function example() {
  return Object.fromEntries(['shard','method','simulator'].map(kind=>{
    const {bundle,context} = fixture(kind)
    return [kind,inspect(bundle,context)]
  }))
}
