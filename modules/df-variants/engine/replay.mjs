import {sha} from '../../df-session/canonical.mjs'
import {digest,integer,requireThat as need,shape} from '../../df-core/core.mjs'
import * as fixed from '../adapters/dfv1-fixed.mjs'
import * as adaptive from '../adapters/fdf-adaptive.mjs'

// Historical ranges are inclusive. Source authentication is the caller's job.
// Keep the policy state across case boundaries within each recorded campaign.
function audit(mode,runs){
  need(Array.isArray(runs)&&runs.length>0&&runs.length<=600)
  let width=mode.initial,total=0
  const ids=new Set()
  const rows=runs.map(r=>{
    shape(r,['id','lo','hi','digest','segments'])
    digest(r.id);digest(r.digest)
    need(!ids.has(r.id));ids.add(r.id)
    integer(r.lo);integer(r.hi)
    need(r.lo<=r.hi&&r.hi<Number.MAX_SAFE_INTEGER&&Array.isArray(r.segments))
    let cursor=r.lo
    const ordered=[]
    for(const [seq,s] of r.segments.entries()){
      shape(s,['lo','hi','seq','width','next','health','hits'])
      need(++total<=100000&&s.seq===seq&&s.width===width&&s.lo===cursor&&cursor<=r.hi&&
        s.hi===Math.min(cursor+width-1,r.hi),'partition')
      const {controls,timeout,elapsedMs}=s.health
      shape(s.health,['controls','timeout','elapsedMs'])
      need(controls===true&&timeout===false&&typeof elapsedMs==='string'&&
        /^(0|[1-9][0-9]{0,8})(\.[0-9]{1,24})?$/.test(elapsedMs),'health')
      width=mode.nextWidth(width,{controls,timeout,elapsedMs:Number(elapsedMs)})
      need(width===s.next,'feedback')
      need(Array.isArray(s.hits)&&s.hits.length<=s.hi-s.lo+1)
      for(const h of s.hits){
        integer(h,s.lo);need(h<=s.hi&&(!ordered.length||h>ordered.at(-1)),'order')
        ordered.push(h)
      }
      cursor=s.hi+1
    }
    need(cursor===r.hi+1&&sha(ordered)===r.digest,'coverage or output')
    return {id:r.id,lo:r.lo,hi:r.hi,digest:r.digest,count:ordered.length,ranges:r.segments.length}
  })
  return {total,rows}
}
export function replay(packet,anchor){
  digest(anchor)
  need(sha(packet)===anchor,'packet changed')
  shape(packet,['fixed','adaptive'])
  const a=audit(fixed,packet.fixed),b=audit(adaptive,packet.adaptive)
  need(a.rows.length===b.rows.length)
  const checks=a.rows.map((x,i)=>{
    const y=b.rows[i]
    need(x.id===y.id&&x.lo===y.lo&&x.hi===y.hi,'scope or order')
    return {ranges:[x.ranges,y.ranges],hits:[x.count,y.count],match:x.digest===y.digest}
  })
  return {kind:'recorded-policy-replay',checks,ranges:[a.total,b.total],match:checks.every(x=>x.match),
    admit:false,independent:false,q:null,dispatch:false}
}
