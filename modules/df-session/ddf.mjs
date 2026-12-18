// One host transaction per process. The binary pipe is local and private to the coordinator.
import {readSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {canonical,parse} from './canonical.mjs'
import {Review} from './review.mjs'
import {digest,shape,requireThat as check} from '../df-core/core.mjs'

export function command(file,key,domain,input){
  let session
  const {action}=input
  try {
    if(action==='init'){
      shape(input,['action','config'])
      session=new Review(file,key,domain,input.config)
      return session.status()
    }
    digest(input.head)
    session=new Review(file,key,domain,null,input.head)
    if(action==='status'){
      shape(input,['action','head'])
      return session.status(input.head)
    }
    if(action==='packet'){
      shape(input,['action','head','actor','case'])
      return session.packet(input.head,input.actor,input.case)
    }
    if(action==='report'){
      shape(input,['action','head','actor'])
      return session.review(input.head,input.actor)
    }
    check(['enroll','return','withdraw','close','resource'].includes(action))
    shape(input,['action','head','actor','data'])
    return session.record(input.head,input.actor,action,input.data)
  } finally {session?.close()}
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const buffer=Buffer.alloc(32+131072+1)
  try {
    check(process.argv.length===4)
    let used=0
    while(used<buffer.length){
      const n=readSync(0,buffer,used,buffer.length-used,null)
      if(n===0)break
      used+=n
    }
    check(used>32 && used<buffer.length)
    const request=parse(new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(buffer.subarray(32,used)))
    const result=command(process.argv[2],buffer.subarray(0,32),process.argv[3],request)
    process.stdout.write(canonical(result)+'\n')
  }catch{
    process.stderr.write('{"activation":false,"state":"hold"}\n')
    process.exitCode=2
  }finally{buffer.fill(0)}
}
