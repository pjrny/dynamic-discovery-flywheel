import { test } from 'node:test'
import assert from 'node:assert/strict'
import { generateKeyPairSync, randomBytes, sign } from 'node:crypto'
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, rmSync } from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'
import { canonical,sha } from '../../df-session/canonical.mjs'
import { providers,verifyIsolation,roles,rolePins } from '../engine/provider-schema.mjs'
import { prepareRole } from '../engine/role-runner.mjs'
import { openGateway } from '../engine/model-gateway.mjs'
import { generated,fixtureProof,fixtureResponse } from '../engine/fixtures.mjs'
import { exerciseRoles } from '../example.mjs'

const sample=()=>JSON.parse(readFileSync(new URL('../config/providers.example.json',import.meta.url)))
function hosted() {
  const c=sample()
  Object.assign(c.roles.solver,{kind:'openrouter',base:'https://openrouter.ai/api/v1',
    secret_ref:'keychain:FORMAT_CHECK',model:'example/format:free',endpoint:'example'})
  return c
}
const job=(name='solver',i=1)=>({name,input:generated(name).input,id:sha([name,i])})
function fixture(t,value=sample(),actions={}) {
  const root=realpathSync.native(mkdtempSync(join(tmpdir(),'df-route-')))
  const directory=join(root,'traces')
  mkdirSync(directory,{mode:0o700})
  const clock={t:1_700_000_000_000,seen:[],calls:0,lookups:0,root}
  const options={value,contextDigest:sha("context"),approvedDigest:providers(value).configDigest,directory,path:join(root,'run.sqlite'),
    now:()=>clock.t,
    authorize:proof=>{
      clock.seen.push(proof)
      if (actions.proof) return actions.proof(proof,clock.t)
      return fixtureProof(proof,clock.t)
    },
    resolveSecret:ref=>{
      clock.lookups++
      if (actions.secret) return actions.secret(ref)
      return randomBytes(32).toString('hex')
    },
    transport:async(url,init)=>{
      clock.calls++
      const {model}=JSON.parse(init.body)
      const proposal=generated(clock.seen.at(-1).name).proposal
      if (actions.request) return actions.request({url,init,proposal,model,clock})
      return fixtureResponse(model,proposal,{provider:'example'})
    }}
  clock.options=options
  clock.g=openGateway(options)
  clock.restart=async()=>{
    const expected=await clock.g.close()
    clock.g=openGateway({...options,expected})
  }
  t.after(async()=>{await clock.g.close();rmSync(root,{recursive:true,force:true})})
  return clock
}

test('the complete seven-step example produces only untrusted proposals and held reviews',async()=>{
  const r=await exerciseRoles()
  assert.equal(r.injectedResponses,7)
  assert.equal(r.spendMicroUsd+r.externalCalls,0)
  assert.equal(r.score.complementarity,'7/12')
  assert.equal(r.score.energy,'-124/105')
  assert.equal(r.analyticDisposition,'hold')
  assert.equal(r.paperDisposition,'hold')
  assert.equal(r.admission,false)
  assert.equal(r.activation,false)
  assert.equal(new Set(Object.values(r.prompts)).size,7)
  assert.equal(r.duplicateSuppressed,true)
})

test('all six provider kinds validate, role identities remain six and malformed declarations reject',()=>{
  for (const kind of ['local_ollama','local_llamacpp','local_vllm','local_sglang']) {
    const c=sample()
    c.roles.solver.kind=kind
    assert.equal(providers(c).isolation_tier,'single-model-stateless')
  }
  const c=hosted()
  assert.deepEqual(Object.keys(rolePins(c)),roles)
  const r=c.roles.solver
  Object.assign(r,{kind:'direct-api',base:'https://integrate.api.nvidia.com/v1',model:'fixture/test',endpoint:null,secret_ref:'env:EXAMPLE_ONLY'})
  assert.ok(providers(c))
  assert.throws(()=>providers('{"schema":"duplicate",'+JSON.stringify(c).slice(1)))
  for (const patch of [{secret_ref:'inline-value'}, {secret_ref:'env:A?token=secret'},
    {base:'http://127.0.0.1:8080/v1'}, {base:'https://unreviewed.invalid/v1'},
    {token:'bad'}, {model:'https://host.invalid'}, {base:'https://integrate.api.nvidia.com/v1?key=123'}]) {
    assert.throws(()=>providers({...c,roles:{...c.roles,solver:{...r,...patch}}}))
  }
  assert.throws(()=>providers({...c,roles:{...c.roles,extra:r}}))
  assert.throws(()=>providers({...c,budget_usd:0.01}))
  assert.throws(()=>providers({...c,max_requests:0}))
})

test('prohibits paid, auto, floor, fallback lists and malformed free model IDs',()=>{
  for (const model of ['example/format','example/format:floor','auto','openrouter/free','example/format:free:floor','example/format:free\n']) {
    const c=hosted()
    c.roles.solver.model=model
    assert.throws(()=>providers(c))
  }
  assert.throws(()=>providers({...hosted(),models:['alternate']}))
})

test('modified checkpoints, shared provider and ineligible roles cannot claim diversity',()=>{
  const c=sample()
  Object.assign(c.roles.solver,{must_differ_family_from:'blinder'})
  assert.throws(()=>providers(c))
  Object.assign(c.roles.solver,{family:sha('other'),provider:sha('elsewhere')})
  assert.throws(()=>providers(c))
  c.roles.solver.checkpoint=sha('other-weights')
  assert.throws(()=>providers(c))
  c.roles.solver.base='http://127.0.0.1:8100/v1'
  assert.equal(providers(c).isolation_tier,'multi-model-heterogeneous')
  for (const name of roles) {
    const cfg=sample()
    cfg.roles[name].allow_abliterated=true
    assert.throws(()=>providers(cfg))
    cfg.shadow=true
    if (['blinder','blind_matcher','analytic_reviewer'].includes(name)) assert.throws(()=>providers(cfg))
    else assert.ok(providers(cfg))
  }
  const hostedShadow=hosted()
  hostedShadow.shadow=hostedShadow.roles.solver.allow_abliterated=true
  assert.throws(()=>providers(hostedShadow))
})

test('independence requires two anchored, sealed, current signatures on the same run and config',()=>{
  const c=sample(),run=sha('synthetic-run'),authorities=[]
  function attest(i) {
    const {publicKey,privateKey}=generateKeyPairSync('ed25519')
    authorities.push(publicKey)
    const body={schema:'df.isolation/1',configDigest:providers(c).configDigest,runDigest:run,
      issuedMs:0,expiresMs:50,host:sha(['host',i]),operator:sha(['operator',i]),sealed:true,
      authority:sha(publicKey.export({format:'der',type:'spki'}).toString('base64'))}
    return {body,signature:sign(null,Buffer.from(canonical(body)),privateKey).toString('base64')}
  }
  const first=attest(0),second=attest(1),proof=[first,second]
  assert.equal(verifyIsolation(c,run,null,[],1),'single-model-stateless')
  assert.equal(verifyIsolation(c,run,proof,authorities,1),'multi-instance-independent')
  assert.throws(()=>verifyIsolation(c,run,proof,authorities,50))
  assert.throws(()=>verifyIsolation(c,sha('else'),proof,authorities,1))
  assert.throws(()=>verifyIsolation(c,run,[first,first],[authorities[0],authorities[0]],1))
  assert.throws(()=>verifyIsolation(c,run,proof,[...authorities].reverse(),1))
  second.body.host=first.body.host
  assert.throws(()=>verifyIsolation(c,run,proof,authorities,1))
})

test('reviewed free fixture has exactly one destination and two stateless messages',async t=>{
  let seen
  const f=fixture(t,hosted(),{request:({url,init,model,proposal})=>{
    const body=JSON.parse(init.body)
    seen={url,body,redirect:init.redirect,creds:init.credentials,hasAuth:!!init.headers.Authorization}
    return fixtureResponse(model,proposal,{provider:'example'})
  }})
  const r=await f.g.propose(job())
  assert.equal(r.status,'proposal')
  assert.equal(r.proposal.status,'UNTRUSTED_PROPOSAL')
  assert.equal(r.historyTurns,0)
  assert.equal(seen.redirect,'error')
  assert.equal(seen.creds,'omit')
  assert.ok(seen.hasAuth)
  assert.equal(seen.url,'https://openrouter.ai/api/v1/chat/completions')
  assert.equal(seen.body.model,'example/format:free')
  assert.equal(Object.hasOwn(seen.body,'models'),false)
  assert.deepEqual(seen.body.messages.map(v=>v.role),['system','user'])
  assert.deepEqual(seen.body.provider,{only:['example'],allow_fallbacks:false,require_parameters:true,zdr:true,
    data_collection:'deny',quantizations:['bf16','fp8'],max_price:{prompt:0,completion:0,request:0,image:0}})
  await f.restart()
  f.t+=1
  assert.equal((await f.g.propose(job())).reason,'duplicate')
  assert.equal(f.lookups,1)
  assert.equal(f.calls,1)
})

test('no hosted call for private roles, extra inputs, missing secret, changed prices or stale cache attestation',async t=>{
  const c=hosted()
  c.roles.paper_forensics=c.roles.solver
  const x=fixture(t,c)
  const changed=job()
  changed.input.statement='Unapproved text'
  for (const j of [job('paper_forensics'),changed,{...job(),input:{...job().input,note:'other'}}])
    assert.equal((await x.g.propose(j)).status,'held')
  assert.equal(x.lookups+x.calls,0)
  const missing=fixture(t,c,{secret:()=>null})
  assert.equal((await missing.g.propose(job())).status,'held')
  assert.equal(missing.calls,0)
  for (const patch of [{prices:{}},{byok:true},{cache:'unknown'},{expiresMs:0},{binding:sha('different')},{account:'unverified'}]) {
    const f=fixture(t,c,{proof:(p,m)=>({...fixtureProof(p,m),...patch})})
    assert.equal((await f.g.propose(job())).status,'held')
    assert.equal(f.calls+f.lookups,0)
  }
})

test('429 parks its own route across restart and does not reassign requests',async t=>{
  const f=fixture(t,hosted(),{request:({model,proposal,clock})=>clock.calls===1?
    new Response('',{status:429,headers:{'Retry-After':'3'}}):fixtureResponse(model,proposal,{provider:'example'})})
  assert.equal((await f.g.propose(job())).reason,'rate_limited')
  await f.restart()
  f.t+=2999
  assert.equal((await f.g.propose(job('solver',2))).reason,'cooldown')
  assert.equal((await f.g.propose(job('blinder'))).status,'proposal')
  f.t++
  assert.equal((await f.g.propose(job('solver',2))).status,'proposal')
  assert.equal(f.g.snapshot().attempts,3)
  assert.equal(f.calls,3)
})

test('unexpected or absent hosted cost and BYOK uncertainty block the campaign',async t=>{
  for (const usage of [{cost:0.0000001,is_byok:false},{cost:0,is_byok:true},{cost:0},{},null]) {
    const f=fixture(t,hosted(),{request:({model,proposal})=>fixtureResponse(model,proposal,{provider:'example',usage})})
    assert.equal((await f.g.propose(job())).status,'held')
    assert.equal(f.g.snapshot().circuitOpen,true)
    await f.g.propose(job('solver',2))
    assert.equal(f.calls,1)
  }
})

test('no secret, error content, prompt or model reply reaches persisted operational records',async t=>{
  const marker=randomBytes(32).toString('hex')
  const f=fixture(t,hosted(),{secret:()=>marker,request:()=>{throw new Error(marker)}})
  const result=await f.g.propose(job())
  assert.equal(result.status,'held')
  assert.equal(JSON.stringify(result).includes(marker),false)
  await f.g.checkpoint()
  for (const file of readdirSync(f.root,{recursive:true,withFileTypes:true})) if (file.isFile()) {
    const b=readFileSync(join(file.parentPath,file.name))
    for (const s of [marker,job().input.statement,'UNTRUSTED_PROPOSAL']) assert.ok(!b.includes(s))
  }
})

test('cancellation, oversized frames, malformed responses and provider substitution withhold proposals',async t=>{
  const c=hosted()
  c.timeout_ms=150
  for (const request of [()=>new Promise(()=>{}),()=>new Response('x'.repeat(140000),{headers:{'content-type':'application/json'}}),
    ()=>Response.json({}),()=>new Response('blocked',{status:500}),
    ({model,proposal})=>fixtureResponse(model,proposal,{provider:'other'}),
    ({model,proposal})=>fixtureResponse(model,proposal,{provider:'example',model:'wrong'})]) {
    const f=fixture(t,c,{request})
    const r=await f.g.propose(job())
    assert.equal(r.status,'held')
    assert.equal(f.calls,1)
    assert.equal(f.g.snapshot().settled,1)
  }
})

test('no extra role fields, grade, activation, prior identity, weak analytic approval or incomplete paper report',()=>{
  for (const name of ['blinder','solver','paper_forensics','analytic_reviewer','A','B']) {
    const {input,proposal}=generated(name)
    assert.throws(()=>prepareRole(name,{...input,prior:true}))
    const step=prepareRole(name,input)
    assert.equal(step.accept(JSON.stringify(proposal)).admission,false)
    for (const patch of [{activation:true},{q:1},{status:'accepted'},{name:'unapproved'}]) {
      assert.throws(()=>step.accept(JSON.stringify({...proposal,...patch})))
    }
    assert.throws(()=>step.accept('{"status":"a",'+JSON.stringify(proposal).slice(1)))
  }
  const a=generated('analytic_reviewer'),p=generated('paper_forensics')
  assert.throws(()=>prepareRole('analytic_reviewer',a.input).accept(JSON.stringify({...a.proposal,recommendation:'approve'})))
  assert.throws(()=>prepareRole('paper_forensics',p.input).accept(JSON.stringify({...p.proposal,disposition:'review'})))
  assert.throws(()=>prepareRole('C',generated('C').input,{}))
  assert.throws(()=>prepareRole('solver',{...job().input,method:'M6'}))
  assert.throws(()=>prepareRole('solver',{...job().input,family:'DESK'}))
})

test('strict XML solver envelope yields an artifact fingerprint only and rejects extra instructions',()=>{
  const s=generated('solver'),r=prepareRole('solver',s.input)
  const xml='<control_plan>positive-negative-first</control_plan><manifest_json>'+JSON.stringify(s.proposal)+
    '</manifest_json><evaluator_py><![CDATA[print("fixture")]]></evaluator_py>'
  const accepted=r.accept(xml)
  assert.match(accepted.artifactDigest,/^[a-f0-9]{64}$/)
  assert.equal(JSON.stringify(accepted).includes('fixture'),false)
  for (const changed of ['<!DOCTYPE sample>'+xml,xml+xml,xml+'extra',xml.replace('plan-only','run'),xml.replace('CDATA','DATA')])
    assert.throws(()=>r.accept(changed))
})

test('changed execution digest and another task under the same id cannot resume or dispatch',async t=>{
  const f=fixture(t)
  assert.equal((await f.g.propose(job())).status,'proposal')
  const conflict=job('blinder')
  conflict.id=job().id
  assert.equal((await f.g.propose(conflict)).status,'held')
  assert.equal((await f.g.propose({...job('solver',2),history:[]})).status,'held')
  assert.equal(f.calls,1)
  assert.equal(f.seen.length,1)
  const expected=await f.g.close()
  const opts=f.options
  assert.throws(()=>openGateway({...opts,expected,contextDigest:sha('changed')}))
  assert.throws(()=>openGateway({...opts,expected,approvedDigest:sha('other')}))
  f.g=openGateway({...opts,expected})
  assert.equal(f.g.snapshot().attempts,1)
})

test('same model, different roles require a fresh approval and omit previous output',async t=>{
  const bodies=[]
  const f=fixture(t,sample(),{request:({init,model,proposal})=>{
    bodies.push(JSON.parse(init.body))
    return fixtureResponse(model,proposal)
  }})
  for (const role of ['A','B']) assert.equal((await f.g.propose(job(role))).status,'proposal')
  assert.equal(f.seen.length,2)
  assert.notEqual(f.seen[0].nonce,f.seen[1].nonce)
  assert.equal(f.seen[0].contextDigest,f.seen[1].contextDigest)
  assert.notEqual(f.seen[0].promptDigest,f.seen[1].promptDigest)
  assert.equal(bodies[1].messages.length,2)
  assert.equal(JSON.stringify(bodies[1]).includes('survives'),false)
  assert.equal(JSON.stringify(bodies[1]).includes('policyHash'),false)
})

test('zero balance is not inferred from a shadowed decimal or missing price field', async t=>{
  const f=fixture(t,hosted(),{request:({model,proposal})=>new Response(JSON.stringify({
    model,provider:'example',usage:{cost:"tiny",is_byok:false},
    choices:[{finish_reason:'stop',message:{role:'assistant',content:JSON.stringify(proposal)}}]
  }).replace('"tiny"','1e-999'),{headers:{'Content-Type':'application/json'}})})
  assert.equal((await f.g.propose(job())).status,'held')
  assert.equal(f.g.snapshot().billingUncertain,true)
})
