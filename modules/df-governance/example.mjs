import {randomBytes} from 'node:crypto'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {ReviewStore,studyContext} from './engine/review-store.mjs'
import {fixture,fingerprint} from './engine/promotion-gate.mjs'
import {nativePins} from '../df-variants/engine/variant-adapter.mjs'
import {demo as profile} from './engine/stamina-profile.mjs'

export function sample(){
  const x=fixture()
  Object.assign(x.plan.context,nativePins,{stamina:profile().profile_sha256})
  x.sample.planHash=x.planHash=fingerprint(x.plan)
  for(const [i,r] of x.sample.rows.entries()){
    const c=x.plan.cases[i]
    r.fixed.context=r.candidate.context=fingerprint([x.plan.context,c.id,c.pins])
  }
  x.sampleHash=fingerprint(x.sample)
  return x
}
export function demo(){
  const d=mkdtempSync(join(tmpdir(),'df-review-'))
  let store
  try{
    const input=sample(),path=join(d,'synthetic.review.sqlite'),key=randomBytes(32)
    store=ReviewStore.create(path,key,studyContext(input.plan))
    const {head,context}=store.status()
    const decision=store.evaluate(head,context,input)
    store.close()
    store=ReviewStore.resume(path,key,decision.head)
    const row=store.inspect(decision.head).rows.at(-1)
    return {synthetic:decision.synthetic,rows:input.sample.rows.length,thresholdMet:decision.threshold,
      eligibleForDecision:!!row.eligible_for_decision,activation:!!row.activation,admission:false}
  }finally{
    store?.close()
    rmSync(d,{recursive:true})
  }
}
if(import.meta.main)console.log(JSON.stringify(demo()))
