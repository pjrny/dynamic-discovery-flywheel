import {checkedBytes,digest,integer,requireThat,shape,originalHash,pin} from './core.mjs'
import {readFileSync} from 'node:fs'

// Scoped, authored from native public definitions only. A field match does not imply a run match.
export const mappings=[
  ['clusters.family','evaluator_family','overlap','Routing may change before execution.','docs/cluster-map.md'],
  ['run.evaluator_family','evaluator_family','exact','Same verified producing family and edition only.','docs/ledger-exchange.md'],
  ['result.q','q','exact','A scored numeric deliverable grade on the same event and rubric.','docs/risk-reward-layer.md'],
  ['result.completeness','completeness_tag','exact','A recorded tag on the same event and certificate only.','docs/governance-v2-enacted.md'],
  ['result.gate','gate-ledger.gate','conflict','Stage and gate identity refer to different things.','docs/risk-reward-layer.md'],
  ['legacy.KILL','verdict.RETIRED','narrower','Historical spelling for an evidenced retirement. Preserve the original.','docs/governance-v2-enacted.md'],
  ['pool.sectors','sector','broader','A list may contain more than one sector.','pool/README.md'],
  ['missing','reading.FLAT','unknown','Absence supplies no reading.','docs/ledger-exchange.md'],
  ['family.predicate','proposition.axiom','conflict','An evaluator regularity cannot establish a proposition.','docs/governance-v2-enacted.md']
].map(([source,target,relation,reason,reference])=>({source,target,relation,reason,reference,confidence:null,apply:false}))
export const registry={namespace:'native.public.review',version:'1.0.0',binding:originalHash,
  crosswalk:'native.public.to.exchange/1',rules:mappings}
export const registryId=pin(registry)
export function translate(source,target,binding){
  requireThat(binding===registryId && pin(registry)===registryId,'registry')
  return mappings.find(r=>r.source===source && r.target===target) ??
    {relation:'unknown',confidence:null,apply:false}
}
const columns=['pool_id','verdict','q','completeness_tag','margin_statistic','margin_threshold',
  'evaluator_family','framework_version','artefact_ref']
export function inspectRow(row,mode) {
  requireThat(['historical-read-only','prospective-strict'].includes(mode),'mode')
  const strict=mode==='prospective-strict'
  const issues=[]
  const check=(ok,code)=>{if(!ok)issues.push(code)}
  try{ shape(row,Object.hasOwn(row,'run_count')?[...columns,'run_count']:columns) }
  catch {issues.push('shape')}
  if(!issues.length){
    check(typeof row.pool_id==='string' && /^[A-Za-z0-9-]{1,48}$/.test(row.pool_id),'id')
    check(row.framework_version==='fw-2026-12-09-r2','edition')
    check(['CONTINUE','PARK','RETIRED','DESK','PRIOR'].includes(row.verdict),'verdict')
    check(['bound','sieve','sampled','n/a'].includes(row.completeness_tag),'tag')
    check(['ENUM','SIEVE','ALG','OPT','SIM','SDP','DP','DESK','GRAPHON','QEC','TDA','OTHER'].includes(row.evaluator_family),'family')
    if (row.verdict==='DESK') check(row.q===null && row.completeness_tag==='n/a','unscored')
    else check([0,0.25,0.5,0.8,1].includes(row.q) && row.completeness_tag!=='n/a','grade')
    const {margin_statistic:m,margin_threshold:t}=row
    const empty=m==='' && t===''
    check(empty || (Number.isFinite(m)&&Number.isFinite(t)),'paired-margin')
    if(['ENUM','SIEVE','ALG','DP','DESK'].includes(row.evaluator_family)) check(empty,'exact-margin')
    if (row.evaluator_family==='DESK') check(row.verdict==='DESK','desk')
    check(typeof row.artefact_ref==='string' && row.artefact_ref.trim().length>0,'reference')
    if(Object.hasOwn(row,'run_count'))check(Number.isSafeInteger(row.run_count)&&row.run_count>=0,'effort')
  }
  if(strict) requireThat(!issues.length,'invalid-exchange')
  return {status:issues.length?'hold':'shape-only',issues,write:false,admit:false}
}

export function design(x){
  shape(x,['version','design','quality','controls','blind','paired','unlocked'])
  requireThat(x.version==='review/1','unknown-or-legacy')
  const ok=x.design==='prospective-blind' && x.quality==='verified-measurement' &&
    x.controls==='pass' && x.blind===true && x.paired===true && x.unlocked===true
  return {eligibleForReview:ok,claim:false,activation:false}
}
export function intake(x) {
  const keys=['rights','novelty','safety','cycle','governance','originality','controls']
  shape(x,keys)
  return {missing:keys.filter(k=>x[k]!=='verified'),admitted:false}
}

// Read previously published evidence only. No evaluator search or input from protected arms.
export function verifyReport() {
  const load=(key,h)=>{
    const b=readFileSync(new URL('../../'+key,import.meta.url))
    return JSON.parse(checkedBytes(b,h))
  }
  const report=load('ledger/research-44/finite.json','237662997c20a1137181314e7cca9593fd3ffbebed490ebcf085c114ac8f8a55')
  const context=load('packs/finite-44/context.json','9aff0b35a734e2083c8f0cf1d401330b2f4d217d25ac7e6f8184915eee3f7adb')
  const result=['360','398'].map(id=>{
    const rows=id==='360'? report[id].red_coefficients : report[id].top_by_negatives.flat()
    const sum=rows.reduce((n,x)=>{integer(x);return n+x},0)
    requireThat(sum===report[id].total && report.q===null,'total')
    return {id,scope:context.assumptions[id],controls:context.controls[id],reported:sum,grade:null}
  })
  return {class:'historical-report-consistency',result,independent:false}
}

// Commitments reference a predeclared contract and a separate trusted admission decision.
// This interface does not unseal data or authenticate authors.
export function closure(freeze,receipts) {
  shape(freeze,['context','contract','arms','authority'])
  for (const v of [freeze.context,freeze.contract,freeze.authority]) digest(v)
  requireThat(Array.isArray(freeze.arms) && freeze.arms.length>=2 &&
    new Set(freeze.arms).size===freeze.arms.length,'arms')
  freeze.arms.forEach(digest)
  const got=new Set(),roots=new Set()
  for (const r of receipts) {
    shape(r,['arm','context','contract','attestor','state','independent','root','control'])
    digest(r.root)
    requireThat(r.attestor===freeze.authority && r.attestor!==r.arm &&
      freeze.arms.includes(r.arm) && r.context===freeze.context && r.contract===freeze.contract &&
      !got.has(r.arm) && !roots.has(r.root) && r.state==='committed' &&
      r.control==='pass' && r.independent===true,'unmatched')
    got.add(r.arm);roots.add(r.root)
  }
  return {missing:freeze.arms.length-got.size,readyForCustodyReview:got.size===freeze.arms.length,
    unlocked:false,admitted:false}
}
