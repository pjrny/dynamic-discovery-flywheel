import {original,shape,parse,canonical,plan,delta,split,membership,preflight,requireThat} from './core.mjs'
import {registry,registryId,closure,intake,design,verifyReport} from './review.mjs'
import {Journal} from './journal.mjs'
import {existsSync,openSync,closeSync,lstatSync} from 'node:fs'
import {resolve} from 'node:path'

async function input(){
  let size=0,bytes=[]
  for await (const chunk of process.stdin) {
    size+=chunk.length
    requireThat(size<=65536,'size')
    bytes.push(chunk)
  }
  return parse(Buffer.concat(bytes).toString('utf8').trim())
}

async function main([mode,file,...extra]) {
  requireThat(!extra.length)
  const context=original()
  const local=new Set(['init','status','issue','lease','ack','withdraw','adjust'])
  if(!local.has(mode)){
    requireThat(!file)
    switch(mode){
      case 'verify': return {context,registryId,report:verifyReport()}
      case 'registry': return {registryId,registry}
      case 'plan': {const v=await input();shape(v,['profile','target']);return plan(v.profile,v.target)}
      case 'preflight': return preflight(await input())
      case 'split': {const v=await input();shape(v,['start','end','n']);return split(v.start,v.end,v.n)}
      case 'branch': {const v=await input();shape(v,['parent','change']);return delta(v.parent,v.change)}
      case 'membership': {const v=await input();shape(v,['contract','ids','expected']);return membership(v.contract,v.ids,v.expected)}
      case 'closure': {const v=await input();shape(v,['freeze','receipts']);return closure(v.freeze,v.receipts)}
      case 'intake': return intake(await input())
      case 'design': return design(await input())
      default: throw Error('command')
    }
  }
  requireThat(file && file.endsWith('.review.sqlite'))
  const path=resolve(file)
  if(mode==='init') closeSync(openSync(path,'wx',0o600))
  else requireThat(existsSync(path) && lstatSync(path).isFile())
  const command=['init','status'].includes(mode)?null:await input()
  if (!['status','init'].includes(mode)) {
    const expected={issue:['request'],lease:['request','address','ttl'],ack:['request','address','lease'],
      withdraw:['address'],adjust:['source','pending','receipt']}
    shape(command,['anchor',...expected[mode]])
  }
  const log=new Journal(path,command?.anchor??null,mode==='status')
  try{
    if(!command) return {head:log.audit().head,summary:log.summary()}
    const {address,request,lease,ttl,source,pending,receipt}=command
    const now=Date.now()
    requireThat(command.anchor===log.audit().head)
    let result
    switch(mode) {
      case 'issue': result=log.issue(request,now);break
      case 'lease': result=log.lease(address,request,now,ttl);break
      case 'ack': result=log.ack(address,lease,request,now);break
      case 'withdraw': result=log.withdraw(address,now);break
      case 'adjust': result=log.adjust(source,pending,receipt,now);break
    }
    return {head:log.audit().head,result}
  } finally {log.close()}
}
try { console.log(canonical(await main(process.argv.slice(2)))) }
catch { console.log('{"admitted":false,"state":"hold"}');process.exitCode=2 }
