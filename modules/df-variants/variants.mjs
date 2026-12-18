import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {randomBytes} from 'node:crypto'
import {originalHash,requireThat as need,original} from '../df-core/core.mjs'
import {sha,parse,canonical} from '../df-session/canonical.mjs'
import {Kernel,implementation,nativePins,fields,ADAPTER_API_VERSION,DOM} from './engine/variant-adapter.mjs'
import {replay} from './engine/replay.mjs'
import {inspect} from './adapters/custom-plugin-loader.mjs'
export const pair=['dfv1-fixed','fdf-adaptive']
export function sample(variant){
  return {api:ADAPTER_API_VERSION,variant,implementation:implementation(variant),domain:DOM,binding:originalHash,
    pins:{...Object.fromEntries(fields.map(k=>[k,sha(['fixture',k])])),...nativePins},
    case:sha('fixture'),run:sha(['run',variant]),positive:sha('positive'),negative:sha('negative'),
    lo:0,hi:128,windowMs:10000,reserveMs:100,excluded:[],evidence:'control'}
}
export function returned(c,t,status='checked',n=t.hi-t.lo){
  const outputs=Array.from({length:n},(_,i)=>sha(['control',t.lo+i]))
  return {job:t.job,elapsedMs:6,externalMicros:0,status,positive:c.positive,negative:c.negative,
    outputs,replay:sha({job:t.job,lo:t.lo,outputs}),signal:'none'}
}
export function finish(k,c){
  let r=k.status()
  while(r.state==='pending'){
    const task=k.planNext(r.head)
    r=k.prepareTask(r.head,task)
    r=k.onExecutionEvent(r.head,returned(c,task))
  }
  return k.closeLoop(r.head,{loops:1,horizon:4,flat:0,dampeningG2:0})
}
function schedules(){
  const dir=mkdtempSync(join(tmpdir(),'df-demo-'))
  const logs=[]
  try{
    const heads=pair.map((name,i)=>{
      const c=sample(name),k=Kernel.init(join(dir,i+'.session.sqlite'),randomBytes(32),c)
      logs.push(k)
      return finish(k,c).head
    })
    return Kernel.compare(logs[0],heads[0],logs[1],heads[1])
  }finally{
    for(const k of logs)k.close()
    rmSync(dir,{recursive:true})
  }
}
async function main(){
  const [action,id,...rest]=process.argv.slice(2)
  need(!rest.length)
  original()
  if(action==='demo'&&pair.includes(id))return {variant:id,synthetic:true,paired:schedules()}
  const input=async()=>{
    let s=Buffer.alloc(0)
    for await(const chunk of process.stdin){
      need(s.length+chunk.length<=2097152)
      s=Buffer.concat([s,chunk])
    }
    return parse(new TextDecoder('utf8',{fatal:true,ignoreBOM:true}).decode(s))
  }
  if(action==='replay')return replay(await input(),id)
  if(action==='inspect'&&!id)return inspect(await input())
  const adapter=id==='paper-axiom-conditional'?await import('./adapters/paper-axiom-conditional.mjs'):
    id==='family-foundation-backprop'?await import('./adapters/family-foundation-backprop.mjs'):
    id==='v2-loo-eb-canary'?await import('./adapters/v2-loo-eb-canary.mjs'):null
  need(adapter&&id===adapter.variant)
  if(action==='demo')return adapter.demo()
  need(action==='check'&&typeof adapter.run==='function')
  return adapter.run(await input())
}
if(import.meta.main){
  try{process.stdout.write(canonical(await main())+'\n')}
  catch{process.stderr.write('Held: invalid input, unsupported adapter or failed verification.\n');process.exitCode=1}
}
