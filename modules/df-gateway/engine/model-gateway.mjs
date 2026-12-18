import { randomBytes } from 'node:crypto'
import { existsSync } from 'node:fs'
import { sha, canonical } from '../../df-session/canonical.mjs'
import { parse } from '../../df-kernel/engine/jcs.mjs'
import { need, digest, local, providers, uint, clone, keys } from './provider-schema.mjs'
import { prepareRole } from './role-runner.mjs'
import { openBudget } from './budget.mjs'
import { createThinkingStream } from './thinking-stream.mjs'
import { scrubLog } from './secret-scrubber.mjs'

// This is the entire hosted-input allowlist. Never take it from a remote job.
export function publicControl() {
  return {packetId:'T_'+sha('format-1').slice(0,24),contractHash:sha('count-format-1'),
    statement:'Review a plan for counting the integers in an inclusive interval.',family:'ENUM',method:'M5',
    controls:{positive:sha('one element'),negative:sha('empty interval')},slice:{first:1,last:3}}
}

function request(route,c,prepared) {
  const body={model:route.model,messages:prepared.messages,max_tokens:c.max_tokens,stream:false}
  if (route.kind==='openrouter') body.provider={
    only:[route.endpoint],allow_fallbacks:false,require_parameters:true,zdr:true,data_collection:'deny',
    quantizations:['bf16','fp8'],max_price:{prompt:0,completion:0,request:0,image:0}}
  return canonical(body)
}

function verifyPermit(proof,challenge,route,now) {
  const p=clone(proof)
  keys(p,['binding','expiresMs','cache','account','prices','byok'])
  need(p.binding===sha(challenge) && uint(p.expiresMs,Number.MAX_SAFE_INTEGER) &&
    p.expiresMs>now && p.expiresMs-now<=60000 && p.cache==='isolated-fresh' && p.byok===false)
  need(p.account===(local(route)?'local-only':'hard-zero-no-overage'))
  keys(p.prices,['prompt','completion','request','image','cache','reasoning','other'])
  need(Object.values(p.prices).every(v=>v===0))
  return p.expiresMs
}

function resetMs(v,now) {
  if (typeof v!=='string') return
  const ms=/^[0-9]{1,8}$/.test(v)?Number(v)*1000:
    /^[A-Z][a-z]{2}, \d\d [A-Z][a-z]{2} \d{4} \d\d:\d\d:\d\d GMT$/.test(v)? Date.parse(v)-now:NaN
  if (uint(ms,Number.MAX_SAFE_INTEGER-now) && ms>0) return ms
}

async function frame(response,trace) {
  need(response.body && /^application\/json(?:\s*;|$)/i.test(response.headers.get('content-type')||''))
  const data=[]
  let bytes=0
  for await (const chunk of response.body) {
    if ((bytes+=chunk.length)>131072) throw Error('response-size')
    trace.push(chunk.length,'output')
    data.push(chunk)
  }
  const s=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(Buffer.concat(data))
  return [parse(s),s]
}

function charge(reply,raw,route) {
  if (local(route) && reply.usage?.cost===undefined) return 0
  const cost=reply.usage?.cost
  if (typeof cost!=='number' || !Number.isFinite(cost) || cost<0 || cost>1e6) return null
  // Only an exact, literal zero is acceptable. Reject underflow and ambiguous spellings.
  if (cost===0 && [...raw.matchAll(/"cost"\s*:\s*0(?:\.0+)?(?=\s*[,}])/g)].length!==1) return null
  if (route.kind==='openrouter' && reply.usage?.is_byok!==false) return null
  return Math.ceil(cost*1e6)
}

const hold = reason => Object.freeze({status:'held',reason,admission:false,activation:false})
export function openGateway({value,approvedDigest,contextDigest,path,directory,expected,authorize,resolveSecret,transport,now=Date.now}) {
  const {config:c,configDigest,isolation_tier}=providers(value)
  need(digest(contextDigest) && configDigest===approvedDigest && typeof authorize==='function' && typeof transport==='function')
  if (expected) {
    keys(expected,['budget','trace'])
    need(expected.budget && expected.trace)
  }
  need(!existsSync(path) || expected)
  const trace=createThinkingStream({directory,expected:expected?.trace??null})
  const campaignDigest=sha([configDigest,contextDigest])
  let budget
  try {
    budget=openBudget({path,configDigest:campaignDigest,budgetMicroUsd:0,maxRequests:c.max_requests,expected:expected?.budget??null})
  } catch { trace.close('held'); throw Error('gateway-store-held') }
  let busy=false,fault=false,closed=false
  function seal() {
    const out=budget.snapshot()
    need(!out.circuitOpen && !out.outstanding && (!c.shadow || !out.shadowHalted))
  }

  async function perform({id,name,input,gate=null}) {
    const prepared=prepareRole(name,input,gate)
    need(digest(id))
    const route=c.roles[prepared.role]
    if (!local(route)) {
      need(name==='solver' && prepared.packetDigest===sha(publicControl()))
    }
    const body=request(route,c,prepared)
    const target=route.base+'/chat/completions'
    const routeDigest=sha([route.kind,route.base,route.model,route.endpoint,route.provider])
    const requestDigest=sha([campaignDigest,id,routeDigest,body])
    if (budget.seen(id,requestDigest)) return hold('duplicate')
    const until=budget.snapshot().cooldowns[routeDigest]
    if (until===null || until>now()) return hold('cooldown')
    const challenge=Object.freeze({id,name,configDigest,contextDigest,routeDigest,requestDigest,
      nonce:randomBytes(32).toString('hex'),model:route.model,endpoint:route.endpoint,
      packetDigest:prepared.packetDigest,promptDigest:prepared.promptDigest,
      scope:local(route)?'local-opaque':'public-control'})
    seal()
    const proof=await authorize(challenge)
    const expires=verifyPermit(proof,challenge,route,now())
    const headers={'content-type':'application/json','accept':'application/json'}
    if (!local(route)) {
      const secret=await resolveSecret(route.secret_ref)
      need(typeof secret==='string' && /^[A-Za-z0-9._-]{12,512}$/.test(secret))
      headers.Authorization='Bearer '+secret
    }
    const started=now()
    need(started<expires)
    const reservation=budget.reserve({id,routeDigest,requestDigest,maxMicroUsd:0,shadow:c.shadow,nowMs:started})
    if (!reservation.dispatch) return hold(reservation.reason || 'duplicate')
    // Durably commit before any HTTP call. Never retry an ambiguous external effect.
    await budget.checkpoint()
    let status='error',costMicroUsd=local(route)?0:null,answer,retryAfterMs,timer,expired=false
    const signal=new AbortController()
    let statusCode,received=false
    try {
      trace.push(Buffer.byteLength(body),'input')
      trace.flush()
      const wait=Math.min(expires-now(),c.timeout_ms)
      need(wait>0)
      const deadline=new Promise((_,reject)=>{
        timer=setTimeout(()=>{
          expired=true
          try { trace.flush() } catch { fault=true }
          signal.abort()
          reject(Error('deadline'))
        },wait)
      })
      const run=async()=>{
        const response=await transport(target,{method:'POST',redirect:'error',credentials:'omit',
          cache:'no-store',referrerPolicy:'no-referrer',headers,body,signal:signal.signal})
        received=true
        need(!expired && response.redirected===false && (response.url==='' || response.url===target))
        if (response.status!==200) {
          response.body?.cancel().catch(()=>{})
          return [response]
        }
        return [response,...await frame(response,trace)]
      }
      const [response,reply,raw]=await Promise.race([run(),deadline])
      statusCode=response.status
      if (statusCode===429) {
        status='rate_limited'
        costMicroUsd=0
        retryAfterMs=resetMs(response.headers.get('retry-after'),now())
      } else if (statusCode===200) {
        costMicroUsd=charge(reply,raw,route)
        if (costMicroUsd!==0) status='uncertain'
        else {
          status='schema_failure'
          need(!reply.error && reply.model===route.model &&
            (route.kind!=='openrouter' || reply.provider===route.endpoint))
          need(Array.isArray(reply.choices) && reply.choices.length===1)
          const choice=reply.choices[0]
          need(choice.finish_reason==='stop' && choice.message.role==='assistant' &&
            !choice.message.tool_calls && !choice.message.function_call && !choice.message.refusal)
          answer=prepared.accept(choice.message.content)
          status='ok'
        }
      }
    } catch {
      if (expired) status='timeout'
      else if (status==='error' && received && statusCode===undefined) status='schema_failure'
    } finally {
      clearTimeout(timer)
      delete headers.Authorization
      const ended=now()
      const event={id,status,costMicroUsd,nowMs:ended}
      if (retryAfterMs!==undefined) event.retryAfterMs=retryAfterMs
      budget.settle(event)
      await budget.checkpoint()
      trace.flush()
    }
    if (fault || status!=='ok' || budget.snapshot().circuitOpen) return hold(status==='ok'?'storage':status)
    return {status:'proposal',...answer,routeDigest,requestDigest,configDigest,contextDigest,promptDigest:prepared.promptDigest,
      isolation_tier,historyTurns:0,log:scrubLog({statusCode,outcome:'ok'})}
  }

  async function propose(job) {
    if (busy || closed || fault) return hold('unavailable')
    busy=true
    try {
      keys(job,Object.hasOwn(job,'gate')?['id','name','input','gate']:['id','name','input'])
      return await perform(job)
    }
    catch { return hold('policy-or-storage') }
    finally { busy=false }
  }
  async function checkpoint() {
    need(!busy && !fault && !closed)
    return {budget:await budget.checkpoint(),trace:trace.flush()}
  }
  async function close() {
    need(!busy && !closed)
    closed=true
    let anchor,tip
    try { anchor=trace.close(fault?'error':'ok') }
    finally { tip=await budget.close() }
    return {budget:tip,trace:anchor}
  }
  return Object.freeze({propose,checkpoint,close,snapshot:budget.snapshot})
}
