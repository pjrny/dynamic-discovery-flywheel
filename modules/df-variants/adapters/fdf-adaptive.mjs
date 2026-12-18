import {shape,requireThat as need} from '../../df-core/core.mjs'
export const variant='fdf-adaptive'
export const initial=32
export function nextWidth(width,health){
  shape(health,['controls','timeout','elapsedMs'])
  need(typeof health.controls==='boolean'&&typeof health.timeout==='boolean'&&
    Number.isFinite(health.elapsedMs)&&health.elapsedMs>=0&&[16,32,64,128,256].includes(width),'adaptive health')
  if(!health.controls||health.timeout||health.elapsedMs>50)return Math.max(16,width/2)
  if(health.elapsedMs<10)return Math.min(256,width*2)
  return width
}
