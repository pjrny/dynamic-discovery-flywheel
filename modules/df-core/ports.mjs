// Pure functions only. No platform API calls. An authenticated host supplies a trusted context.
import {shape,requireThat,integer,canonical,pin} from './core.mjs'

export function counts(s) {
  shape(s,['schema','events','totals','admissions','dispatches'])
  const states=['issue','lease','ack','withdraw','feedback']
  shape(s.totals,states)
  requireThat(s.schema==='review-counts/1' && s.admissions===0 && s.dispatches===0,'non-review')
  integer(s.events)
  const n=states.map(k=>{integer(s.totals[k]);return s.totals[k]})
  const [i,l,a,w,f]=n
  const min=i+2*l+3*a+2*w+f
  requireThat(Number.isSafeInteger(min+2*w) && min<=s.events && s.events<=min+2*w,'counts')
  return [s.events,...n]
}

export function edgeSummary(s,access) {
  // Null capability denies even an empty summary. For local integration tests only.
  shape(access,['verifiedByHost','audience','principal','method','path','direct'])
  requireThat(access.verifiedByHost===true && access.audience==='offline-fixture' &&
    access.principal==='owner-fixture' && access.method==='GET' && access.path==='/review' &&
    access.direct===false,'denied')
  const numbers=counts(s)
  return {cache:'no-store',kind:'summary/1',values:numbers,projection:pin(numbers)}
}

export function routeView(packet) {
  shape(packet,['lane','token','history','protocol','intent','relation'])
  requireThat(packet.lane==='3B' && packet.protocol==='handoff/1' && packet.history===0 &&
    typeof packet.token==='string' && /^[0-9a-f]{32}$/.test(packet.token) &&
    ['review','check'].includes(packet.intent) &&
    ['requires','conflicts','tests'].includes(packet.relation),'packet')
  // A graph client sees two local nodes and one relation. Never include the packet token.
  return canonical({nodes:[0,1],edges:[[0,1,packet.relation]],intent:packet.intent})
}
