// The only callback input is operational health, shared with the adaptive interface.
import {shape,requireThat as need} from '../../df-core/core.mjs'
export const variant='dfv1-fixed'
export const initial=32
export function nextWidth(width,health){
  shape(health,['controls','timeout','elapsedMs'])
  need(typeof health.controls==='boolean'&&typeof health.timeout==='boolean'&&
    Number.isFinite(health.elapsedMs)&&health.elapsedMs>=0&&width===32,'fixed health')
  return initial
}
