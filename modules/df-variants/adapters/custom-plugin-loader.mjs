// Manifest-only check. No code, handlers, paths or dynamic imports are accepted.
import {shape,requireThat as need,digest} from '../../df-core/core.mjs'
export const ADAPTER_API_VERSION='ddf-variant-adapter/v1'
const tags=['control','archive','development','conditional','proposal','prospective']
export function validateMetadata(meta){
  shape(meta,['api','name','version','implementation','declared_evidence_classes','helpers'])
  need(meta.api===ADAPTER_API_VERSION&&typeof meta.name==='string'&&
    /^[a-z][a-z0-9-]{1,62}$/.test(meta.name)&&typeof meta.version==='string'&&
    /^\d{1,4}\.\d{1,4}\.\d{1,4}$/.test(meta.version),'metadata')
  digest(meta.implementation)
  const types=meta.declared_evidence_classes
  need(Array.isArray(types)&&types.length>0&&types.every(x=>tags.includes(x))&&new Set(types).size===types.length,'class')
  need(Array.isArray(meta.helpers)&&meta.helpers.length<=8,'helpers')
  const ids=new Set()
  for(const helper of meta.helpers){
    shape(helper,['name','requires'])
    need(typeof helper.name==='string'&&/^[a-z][a-z0-9-]{1,48}$/.test(helper.name)&&!ids.has(helper.name),'helper')
    ids.add(helper.name)
    need(Array.isArray(helper.requires)&&helper.requires.length>0&&
      helper.requires.every(x=>types.includes(x))&&new Set(helper.requires).size===helper.requires.length,'undeclared evidence class')
  }
  return true
}
export function inspect(meta){
  validateMetadata(meta)
  return {compatibleShape:true,state:'held-untrusted',imported:false,activation:false,dispatch:false}
}
