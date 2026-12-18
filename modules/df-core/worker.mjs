// Test adapter only. A real request always reaches the default-deny export.
// Do not grant access using request headers, paths, caller JSON or the fixture verifier.
import {edgeSummary} from './ports.mjs'

const denied=()=>new Response(null,{status:404,headers:{'cache-control':'no-store'}})
export default {fetch:denied}

export function fixtureReader(authenticate,counts) {
  return async request=>{
    try {
      const address=new URL(request.url)
      if (request.method!=='GET' || address.origin!=='https://fixture.invalid' ||
          address.pathname!=='/review' || address.search || address.hash) return denied()
      const identity=await authenticate(request)
      const output=edgeSummary(counts,identity)
      return Response.json(output,{headers:{'cache-control':'no-store','x-content-type-options':'nosniff'}})
    } catch { return denied() }
  }
}
