import {digest, integer, shape, requireThat as need} from '../../df-core/core.mjs'
import {canonical, parse, sha} from '../../df-session/canonical.mjs'
import {split} from '../../df-variants/engine/rational-splitter.mjs'
import {sprt} from '../../df-variants/adapters/v2-loo-eb-canary.mjs'
import {verifyProfile, freeze, demo as sampleProfile} from './stamina-profile.mjs'

function flags(...values) {
  need(values.every(x => typeof x === 'boolean'), 'flag')
}

function trailing(history, predicate) {
  let n = 0
  for (let i = history.length-1; i >= 0 && predicate(history[i]); i--) n++
  return n
}

// The host supplies verified cumulative facts, including reservations still in flight.
// A decision never schedules, scores, releases a reserve or edits a case.
export function decide(profile, pinnedDigest, event) {
  const p = verifyProfile(profile,pinnedDigest)
  const v = p.verification, d = p.dials
  const e = parse(canonical(event))
  shape(e,['profile','run','job','m6_contract_sha256','controls','aborts','dualDisagreement',
    'm6','g3','lean','unexpectedWitness','quarantineAccess','signal','probeUsed','nb2',
    'monitor','interruption','spentMs','reservedMs','externalMicros','range','prefix',
    'active_cycle','loops'])
  need(e.profile === pinnedDigest,'context')
  digest(e.run); digest(e.job)
  const common = {profile_sha256:pinnedDigest, run:e.run, job:e.job, event_sha256:sha(e),
    activation:false, dispatch:false, admit:false, q:null}
  const stop = (priority,reason,action,detail={}) => freeze({...common,priority,reason,action,...detail})
  const hold = reason => stop(0,reason,'operator-hold')
  if (e.m6_contract_sha256 !== v.m6_contract_sha256) return hold('contract-mismatch')
  flags(e.m6,e.g3,e.lean,e.unexpectedWitness,e.quarantineAccess,e.dualDisagreement)
  integer(e.aborts)
  if (e.aborts >= v.control_abort_limit || e.dualDisagreement) return hold('control-fail')
  if (e.m6 || e.g3 || e.lean || e.quarantineAccess) return hold('policy-violation')
  if (e.unexpectedWitness) return hold('unexpected-witness')
  need(['pass','failed','unknown'].includes(e.controls),'controls')
  need([null,'timeout','oom'].includes(e.interruption),'interruption')
  if (e.controls === 'failed') return stop(0,'failed-controls','repair-hold')
  if (e.controls === 'unknown' && !e.interruption) return hold('unverified-controls')
  flags(e.active_cycle,e.probeUsed,e.nb2)
  for (const n of [e.spentMs,e.reservedMs,e.externalMicros]) integer(n)
  const cap = d.compute_budget.budgetMs
  const exhausted = e.spentMs >= cap || e.reservedMs >= cap-e.spentMs || e.externalMicros > 0
  const {lo,hi,depth} = e.range
  shape(e.range,['lo','hi','depth'])
  integer(lo); integer(hi,1); integer(depth)
  need(hi > lo && hi-lo <= 256 && hi <= Math.floor(Number.MAX_SAFE_INTEGER/3) &&
    depth <= v.max_split_depth,'range')
  let done = 0
  if (e.prefix !== null) {
    const r = e.prefix
    shape(r,['job','outputs','replay'])
    digest(r.job)
    need(e.controls === 'pass' && Array.isArray(r.outputs) && r.outputs.length > 0 &&
      r.outputs.length <= hi-lo,'prefix')
    r.outputs.forEach(digest)
    if (r.job !== e.job || r.replay !== sha({job:r.job,lo,outputs:r.outputs})) return hold('replay-mismatch')
    done = r.outputs.length
  }
  const progress = {cursor:lo+done, checked:done, prefix_sha256:done ? sha(e.prefix) : null,
    coverage:'sampled'}
  if (e.controls === 'unknown') return stop(3,'interrupted-controls','pause',progress)

  let flag = false
  if (e.signal !== null) {
    const s = e.signal
    shape(s,['verified','nontrivial','relative_error','variance'])
    flags(s.verified,s.nontrivial)
    for (const n of [s.relative_error,s.variance]) need(typeof n === 'number' && n >= 0,'signal')
    if (!s.verified) return hold('unverified-signal')
    if (s.nontrivial && s.variance >= v.variance_floor && s.relative_error <= v.confirm) {
      return stop(1,'PEAKING CONFIRMED','portfolio-freeze',{...progress,q_hold:1})
    }
    flag = s.nontrivial && s.relative_error <= v.flag
  }
  if (e.monitor !== null) {
    shape(e.monitor,['context','events'])
    const scope = e.monitor.context.scope
    need(scope.run === e.run && scope.context === pinnedDigest,'monitor-context')
    const verdict = sprt(e.monitor)
    if (verdict.state === 'hold') return hold('invalid-monitor')
    if (verdict.state === 'stop') return stop(2,verdict.reason,'revoke',{...progress,monitor:verdict})
  }
  if (e.nb2) return stop(2,'NB-2','escalate',progress)
  if (flag && !e.probeUsed) return stop(2,'PEAKING FLAG','probe-review',
    {...progress,probe:{count:1,cost:'S',budget_hold:exhausted}})
  if (e.interruption) {
    const refinement = split({lo,hi,depth,done})
    if (refinement.state === 'DESK_MAX_DEPTH') return stop(3,refinement.state,'desk',{...progress,refinement})
    if (exhausted) return stop(3,'budget','pause',{...progress,refinement})
    return stop(3,e.interruption,refinement.state,{...progress,refinement})
  }
  if (exhausted) return stop(3,'budget','pause',progress)
  need(Array.isArray(e.loops),'cycles')
  for (const x of e.loops) {
    shape(x,['informative','g2Dampening'])
    flags(x.informative,x.g2Dampening)
  }
  const reason = trailing(e.loops,x => x.g2Dampening) >= v.g2_dampening ? 'dampening'
    : trailing(e.loops,x => !x.informative) >= d.stagnation_window_sec72 ? 'stagnation'
    : e.loops.length >= d.loop_horizon ? 'horizon' : null
  if (reason) return stop(4,reason,e.active_cycle ? 'await-boundary' : 'close-loop',progress)
  return stop(null,null,'continue',progress)
}

export function fixture(p = sampleProfile()) {
  return {profile:p.profile_sha256,run:sha('synthetic-run'),job:sha('synthetic-job'),
    m6_contract_sha256:p.base.m6_contract_sha256,
    controls:'pass',aborts:0,dualDisagreement:false,m6:false,g3:false,lean:false,
    unexpectedWitness:false,quarantineAccess:false,signal:null,probeUsed:false,nb2:false,
    monitor:null,interruption:null,spentMs:0,reservedMs:0,externalMicros:0,
    range:{lo:0,hi:16,depth:0},prefix:null,active_cycle:false,loops:[]}
}

export function demo() {
  const p = sampleProfile()
  return decide(p,p.profile_sha256,{...fixture(p),interruption:'timeout'})
}
