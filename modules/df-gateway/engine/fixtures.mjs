// Generated format checks only. Never use this authority in an actual deployment.
import { sha } from '../../df-session/canonical.mjs'
import { publicControl } from './model-gateway.mjs'
import { blindFixture } from './blind-fixture.mjs'

export function generated(name) {
  const status='UNTRUSTED_PROPOSAL'
  const packetId='T_'+sha(['format',name]).slice(0,24)
  const sample=sha(['measurements',name])
  const reference=sha(['reference',name])
  if (['A','B','C'].includes(name)) {
    const x=blindFixture()
    return {input:x.context,proposal:({A:x.auditProposal,B:x.bridgeProposal,C:x.cProposal})[name]}
  }
  if (name==='blinder') return {
    input:{packetId,claim:'The interval has one element.',kind:'specification',family:'ENUM',sourcePinned:true},
    proposal:{packetId,status,blind_surface:['OBJ_'+reference.slice(0,12)],contamination:'unknown',route:'L1_AUDIT'}}
  if (name==='solver') {
    const input=publicControl()
    return {input,proposal:{status,packetId:input.packetId,contractHash:input.contractHash,posture:'logical',
      controls:'positive-negative-first',mode:'exact',plan:'plan-only'}}
  }
  if (name==='paper_forensics') return {
    input:{packetId,question:'Does the finite control cover the full interval?',scope:'One generated example',
      source:reference,registry:sha('example-registry'),evidence:[sample]},
    proposal:{packetId,status,lean:'lookup-only',analytics:true,disposition:'hold',
      phases:['sources','statement','replication','steps','uncertainty','premises','controls','transfer']
        .map((phase,i)=>({phase,state:i?'missing':'checked',reference:i?null:sample}))}}
  if (name!=='analytic_reviewer') throw Error('fixture-held')
  const directions={quality:'unknown',completeness_or_topology:'unknown',signal_or_margin:'unknown',
    bridge_or_reuse:'unknown',calibration_and_verification:'unknown'}
  return {input:{packetId,sample,eligible:0,n:0,bs_clim:0,exposure:'unknown',directions,matched:false,independent:false},
    proposal:{packetId,status,sample,directions:structuredClone(directions),recommendation:'hold',caveat:'sensitivity-only',activation:false}}
}

export function fixtureProof(challenge,at) {
  return {binding:sha(challenge),expiresMs:at+10000,cache:'isolated-fresh',byok:false,
    account:challenge.scope==='public-control'?'hard-zero-no-overage':'local-only',
    prices:{prompt:0,completion:0,request:0,image:0,cache:0,reasoning:0,other:0}}
}
export function fixtureResponse(model,proposal,overrides={}) {
  return Response.json({model,usage:{cost:0,is_byok:false},
    choices:[{finish_reason:'stop',message:{role:'assistant',content:JSON.stringify(proposal)}}],...overrides})
}
