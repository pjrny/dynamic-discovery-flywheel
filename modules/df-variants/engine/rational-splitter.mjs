import {integer,shape,requireThat as need} from '../../df-core/core.mjs'
export const MAX_SPLIT_DEPTH=4
function fraction(n,d){
  let a=n,b=d
  while(b)[a,b]=[b,a%b]
  n/=a; d/=a
  need(n<=BigInt(Number.MAX_SAFE_INTEGER)&&d<=BigInt(Number.MAX_SAFE_INTEGER),'coordinate overflow')
  return [Number(n),Number(d)]
}
export function ratio(done,total){
  integer(done);integer(total,1);need(done<=total,'progress')
  if(!done)return [1,3]
  const p=BigInt(done),q=2n*BigInt(total)
  for(const [a,b] of [[1n,6n],[1n,3n],[2n,3n]]){
    const r=40n*(p*b-q*a)
    if(r<=b*q&&r>=-b*q)return [Number(a),Number(b)]
  }
  return fraction(p,q)
}
// The unit-interval result is exact. A discrete host may never treat three
// fractions of one indivisible observation as three observations.
export function trisect(lo,hi){
  function point(p){need(Array.isArray(p)&&p.length===2);integer(p[0]);integer(p[1],1);return p.map(BigInt)}
  const [a,b]=point(lo),[c,d]=point(hi)
  need(a*d<b*c,'order')
  const at=i=>fraction((3n-i)*a*d+i*c*b,3n*b*d)
  return [0n,1n,2n].map(i=>({lo:at(i),hi:at(i+1n),coverage:'sampled'}))
}
// Half-open intervals. 'done' counts the checked prefix of this exact parent.
export function split(x){
  shape(x,['lo','hi','done','depth'])
  const {lo,hi,done,depth}=x
  integer(lo);integer(hi,1);integer(depth);integer(done)
  need(hi>lo&&hi-lo>=done && depth<=MAX_SPLIT_DEPTH,'range')
  const start=lo+done,remaining=hi-start
  const prefix=done?{lo,hi:start}:null
  if(remaining===0)return {state:'covered',prefix,parts:[]}
  if(depth===MAX_SPLIT_DEPTH)return {state:'DESK_MAX_DEPTH',prefix,parts:[],remaining}
  if(remaining===1)return {state:'requires-refinement',prefix,remaining,
    parts:trisect([start,1],[hi,1]).map(p=>({...p,depth:depth+1}))}
  const [p,q]=ratio(done,hi-lo)
  const n=Number(BigInt(remaining)*BigInt(p)/BigInt(q))
  const mid=start+Math.max(1,Math.min(n,remaining-1))
  return {state:'split',prefix,parts:[[start,mid],[mid,hi]].map(([lo,hi])=>
    ({lo,hi,depth:depth+1,coverage:'sampled'}))}
}
export function covered(lo,hi,parts){
  integer(lo);integer(hi,1);need(lo<hi&&Array.isArray(parts))
  let cursor=lo
  for(const row of parts){
    integer(row.lo);integer(row.hi)
    need(row.lo===cursor&&row.hi>cursor&&row.hi<=hi,'gap, overlap or overflow')
    cursor=row.hi
  }
  return cursor===hi
}
