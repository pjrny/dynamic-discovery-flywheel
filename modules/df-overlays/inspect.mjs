import { readFileSync, lstatSync, realpathSync } from 'node:fs'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { parse, sha, canonical } from '../df-kernel/engine/jcs.mjs'
import { inspect, fixture as cardFixture } from './cards.mjs'
import { inspectPremise, premiseFixture, project } from './premise.mjs'
import { review, fixture as reviewFixture } from './review.mjs'
import { telemetryPages, readPages, tilePlan, exposureHead, diagnoseTiles } from './exchange.mjs'

export function example() {
  const cards={}
  for (const kind of ['shard','method','simulator']) {
    const {bundle,context}=cardFixture(kind,kind==='shard'?100:1)
    const receipt=inspect(bundle,context)
    cards[kind]={state:receipt.state,hash:receipt.overlay_sha256,count:receipt.count??1}
  }
  const {report}=project(premiseFixture(),Buffer.from(sha('test-only'),'hex'))
  const {input,pins}=reviewFixture()
  const analysis=review(input,pins)
  const runId=sha('generated')
  const cohort={runId,members:Array.from({length:191},(_,i)=>({
    unit:sha(['unit',i]),family:['ALG','ENUM','OPT','SIM'][i%4]}))}
  const {plan,tiles}=tilePlan(cohort)
  const events=[{tile:2,status:'exposed',proof:sha('example')}]
  const diagnostic=diagnoseTiles(cohort,plan,events,exposureHead(plan,events),'sealed')
  const counts=telemetryPages({runId,rows:Array.from({length:64},(_,i)=>({
    batch:i+1,family:'ENUM',checked:1,held:1,deferred:0,withdrawn:0,controlsFailed:0,total:2}))})
  const back=readPages([...counts.pages,counts.pages[0]],counts.report)
  return {schema:'df.overlay-example/1',synthetic:true,cards,
    premise:{state:report.state,scope:report.tested,tag:report.tag},
    counters:{batches:back.rows.length,pages:counts.pages.length,retries:back.retries},
    exposure:{sizes:tiles.map(t=>t.units.length),study:diagnostic.study,open:diagnostic.nativeExchangeOpen},
    review:{state:analysis.state,ordered:analysis.order.checked,directions:analysis.paired.stricterDirections,
      stages:analysis.escalation.checked,sensitivityOnly:analysis.multiplicity.sensitivityOnly},
    dispatch:false,admission:false,activation:false,jobs:0,score:null}
}

function file(arg) {
  const name=resolve(arg), info=lstatSync(name)
  if (!info.isFile() || realpathSync.native(name)!==name || info.nlink!==1 || info.size>1048576)
    throw Error('file')
  return parse(new TextDecoder('utf8',{fatal:true,ignoreBOM:true}).decode(readFileSync(name)))
}

function cli([kind,...args]) {
  if (kind==='example' && args.length===0) return example()
  const choices={card:inspect,premise:inspectPremise,review}
  if (!Object.hasOwn(choices,kind) || args.length!==2) throw Error('usage')
  return choices[kind](file(args[0]),file(args[1]))
}

if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href===import.meta.url) {
  try { console.log(canonical(cli(process.argv.slice(2)))) }
  catch {
    console.error('{"state":"held","dispatch":false,"admission":false,"activation":false}')
    process.exitCode=2
  }
}
