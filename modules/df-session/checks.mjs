// Deterministic inspection of typed evidence. Data only, no expression or evaluator imports.
import {shape, digest, integer, requireThat as check} from '../df-core/core.mjs'
import {sha} from './canonical.mjs'

const yesNo=x=>check(typeof x==='boolean','flag')
function entries(xs,n=64){
  check(Array.isArray(xs) && xs.length>0 && xs.length<=n,'list')
  return xs
}
function index(x,n){integer(x);check(x<n,'slot')}
function ratio(x){check(typeof x==='number' && Number.isFinite(x) && x>=0 && x<=1,'ratio')}
function bounded(x){check(typeof x==='number' && Number.isFinite(x) && Math.abs(x)<=1000,'magnitude')}
function coefficients(xs){check(entries(xs,6).length===6);xs.forEach(ratio)}
export const controls=Object.freeze(['statement-fidelity','explicit-scope','positive-control','known-failure',
  'coverage','budget','independent-replay'])
export const checks=Object.freeze(['direct','derivative','temporal','distributional','acquired'])

// The first slot is the distinguished identity, the last is the boundary.
// A graph is a total unary transition system plus a separately perturbed copy.
export function system(x){
  shape(x,['sorts','normal','perturbed'])
  const n=entries(x.sorts).length
  check(n>2,'small')
  x.sorts.forEach(v=>index(v,8))
  for(const a of [x.normal,x.perturbed]){
    check(entries(a).length===n)
    a.forEach(v=>index(v,n))
  }
  check(x.normal.some((v,i)=>x.perturbed[i]!==v),'empty-perturbation')
  return n
}
export function audit(a){
  shape(a,['rewrite','vacuity','contamination','cycles','contradictions','missing','invariants'])
  check(['survives','collapses','unknown'].includes(a.rewrite))
  yesNo(a.vacuity)
  shape(a.contamination,checks)
  for(const v of Object.values(a.contamination))check(['clear','hit','unknown'].includes(v),'exposure')
  for(const v of [a.cycles,a.contradictions,a.missing])integer(v)
  check(Array.isArray(a.invariants)&&a.invariants.length<=64 &&
    new Set(a.invariants).size===a.invariants.length)
  a.invariants.forEach(v=>index(v,64))
  if(a.rewrite==='collapses'||a.vacuity)return 'tautology'
  if(a.cycles||a.contradictions||a.missing)return 'reingest'
  if(a.rewrite!=='survives'||Object.values(a.contamination).some(v=>v!=='clear'))return 'exposure'
  return a.invariants.length?'pass':'no-invariant'
}
export function coefficientPolicy(p){
  shape(p,['weights','beta','decay'])
  check(entries(p.weights,3).length===3)
  for(const x of [...p.weights,p.beta,p.decay]){bounded(x);check(x>=0)}
  check(p.decay>0 && p.beta>0)
}
export function relation(g){
  shape(g,['left','right','distance','need','supply','costs'])
  system(g.left);system(g.right)
  ratio(g.distance)
  coefficients(g.need);coefficients(g.supply)
  check(entries(g.costs,3).length===3)
  g.costs.forEach(bounded)
  check(g.costs[1]>=0 && g.costs[2]>=0)
}
// Directional complementarity. No coefficient is learned on the submitted pair.
export function complementarity(u,v){
  coefficients(u);coefficients(v)
  return (2*u[0]+1.5*u[2])*(v[3]+v[4]+v[5])+1.5*u[1]*(v[4]+v[5])
}
export function bridge(g,proposal,p,verdict){
  relation(g);coefficientPolicy(p)
  const reason=audit(verdict)
  if(reason!=='pass')return {state:'hold',reason}
  shape(proposal,['map','inverse','invariant'])
  check(verdict.invariants.includes(proposal.invariant),'invariant')
  const {left:a,right:b,distance:d,need,supply,costs}=g
  const n=system(a), m=system(b), map=proposal.map
  check(entries(map).length===n)
  map.forEach(y=>index(y,m))
  // Work solely on integer actions. No names or string-similarity score enter this check.
  const action=k=>map.every((y,x)=>map[a[k][x]]===b[k][y])
  const types=map.every((y,x)=>a.sorts[x]===b.sorts[y])
  const endpoints=map[0]===0 && map[n-1]===m-1
  const distinct=new Set(map).size>=3
  const commute=action('normal')
  const survives=action('perturbed') && map.some((y,x)=>map[a.normal[x]]!==map[a.perturbed[x]])
  let inverse=false
  if(proposal.inverse!==null){
    const inv=proposal.inverse
    check(entries(inv).length===m)
    inv.forEach(x=>index(x,n))
    inverse=map.every((y,x)=>inv[y]===x) && inv.every((x,y)=>map[x]===y)
    check(inverse,'inverse')
  }
  const lattice=[types,survives,endpoints,commute].filter(Boolean).length
  const C=complementarity(need,supply)
  if(!types||!commute||!distinct||lattice<3||C===0)
    return {state:'hold',reason:'mapping',lattice}
  const energy=costs.reduce((s,x,i)=>s+p.weights[i]*x,0)-
    p.beta*(lattice/4)*d*Math.exp(-p.decay*d*d)
  return {state:'candidate',lattice,direction:inverse&&lattice===4?'invertible':'one-way',
    complementarity:C,energy,model:'finite-unary/1',binding:sha({g,proposal,p,verdict})}
}

// A host must check the actual bytes and actor identity independently before submitting receipts.
export function k2(task,v){
  shape(v,['script','artifact','replay','observed','ceilingReached','controls','freeze'])
  for(const h of [v.script,v.artifact,v.replay,v.observed])digest(h)
  shape(v.controls,controls)
  yesNo(v.ceilingReached);yesNo(v.freeze)
  for(const key of controls)check(['pass','failed','unknown'].includes(v.controls[key]),'control')
  if(v.freeze)return 'freeze'
  if(v.ceilingReached)return 'incomplete'
  if(v.script===v.observed||v.script===v.artifact||v.replay!==v.observed||v.script!==task.script||
    v.observed!==task.expected||v.artifact===v.observed)return 'receipt-mismatch'
  if(Object.values(v.controls).some(x=>x!=='pass'))return 'control-hold'
  return 'pass'
}

// p/2 with exact rational snap and a trisection start. Integer arguments stay exact.
export function branch(done,total){
  integer(done);integer(total,1);check(done<=total)
  let a=BigInt(done),b=2n*BigInt(total)
  if(!done)return [1,3]
  for(const [c,d] of [[1n,6n],[1n,3n],[2n,3n]]){
    const v=40n*(a*d-c*b)
    if(-b*d<=v && v<=b*d)return [Number(c),Number(d)]
  }
  let x=a,y=b
  while(y)[x,y]=[y,x%y]
  a/=x;b/=x
  check(b<=BigInt(Number.MAX_SAFE_INTEGER),'precision')
  return [Number(a),Number(b)]
}
