import { mkdtempSync, mkdirSync, readFileSync, rmSync, realpathSync } from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import { sha } from '../df-session/canonical.mjs'
import { providers } from './engine/provider-schema.mjs'
import { openGateway } from './engine/model-gateway.mjs'
import { blindFixture } from './engine/blind-fixture.mjs'
import { scoreBridge,scoreReceipt } from './engine/blind.mjs'
import { generated,fixtureProof,fixtureResponse } from './engine/fixtures.mjs'

export async function exerciseRoles(contextDigest=sha('synthetic-context')) {
  const value=readFileSync(new URL('./config/providers.example.json',import.meta.url),'utf8')
  const {configDigest}=providers(value)
  const dir=realpathSync.native(mkdtempSync(join(tmpdir(),'roles-')))
  const directory=join(dir,'counters')
  mkdirSync(directory,{mode:0o700})
  let selected,calls=0,g
  const now=()=>1700000000000
  const opts={contextDigest,path:join(dir,'state.sqlite'),directory,value,approvedDigest:configDigest,now,
    authorize(challenge) {
      selected=challenge.name
      return fixtureProof(challenge,now())
    },
    transport:async(_,req)=>{
      const {model}=JSON.parse(req.body)
      calls++
      return fixtureResponse(model,generated(selected).proposal)
    }}
  try {
    g=openGateway(opts)
    const proposals={},digests={}
    const step=async(name,gate=null)=>{
      const r=await g.propose({name,id:sha(['sample',name]),input:generated(name).input,gate})
      if (r.status!=='proposal' || r.activation || r.admission) throw Error('example-held')
      proposals[name]=r.proposal
      digests[name]=r.promptDigest
    }
    for (const name of ['blinder','solver','A','B']) await step(name)
    const fixture=blindFixture()
    const token=scoreBridge(fixture.context,proposals.A,proposals.B,fixture.policy)
    await step('C',token)
    await step('paper_forensics')
    await step('analytic_reviewer')
    const expected=await g.close()
    g=null
    g=openGateway({...opts,expected})
    const repeat=await g.propose({name:'solver',id:sha(['sample','solver']),input:generated('solver').input})
    const s=g.snapshot()
    if (repeat.reason!=='duplicate'||calls!==7||s.attempts!==7||s.settled!==7||s.circuitOpen) throw Error('resume-held')
    return {schema:'df.gateway-example/1',contextDigest,configDigest,synthetic:true,prompts:digests,score:scoreReceipt(token),
      analyticDisposition:proposals.analytic_reviewer.recommendation,paperDisposition:proposals.paper_forensics.disposition,
      injectedResponses:calls,duplicateSuppressed:true,externalCalls:0,spendMicroUsd:s.spentMicroUsd,admission:false,activation:false}
  } finally {
    if (g) await g.close()
    rmSync(dir,{force:true,recursive:true})
  }
}

if (import.meta.main) console.log(JSON.stringify(await exerciseRoles()))
