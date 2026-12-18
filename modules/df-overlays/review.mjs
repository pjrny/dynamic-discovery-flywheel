// Recheck only previously released evidence. No state changes or operational authority.
import { canonical, sha } from '../df-kernel/engine/jcs.mjs'
import { sprt } from '../df-variants/adapters/v2-loo-eb-canary.mjs'
import { evaluate, evaluateDevelopment, fixture as pairedFixture } from '../df-governance/engine/promotion-gate.mjs'

const original = 'ea91f118396c79199bc4e954ff6f593dbc3d37f8'
const pin = x => typeof x === 'string' && /^[0-9a-f]{64}$/.test(x) && new Set(x).size > 1
const distinct = xs => new Set(xs).size === xs.length
const natural = x => Number.isSafeInteger(x) && x >= 0
const list = (xs, limit) => Array.isArray(xs) && xs.length <= limit
const hashes = (xs, limit) => list(xs, limit) && xs.every(pin) && distinct(xs)
function need(ok, code) { if (!ok) throw Error(code) }
function shape(x, names) {
  const keys = names.split(' ')
  need(x && Object.getPrototypeOf(x) === Object.prototype && Object.keys(x).length === keys.length
    && keys.every(k => Object.hasOwn(x, k)), 'shape')
}

// Ingest a snapshot, never a stream with a mutable arrival cursor. A retry must match in full.
function sequence(plan, planHash, arrivals) {
  const context = { scope: { run: plan.run, context: planHash, stage: plan.stage, lane: 'development' },
    order: plan.order, deterministic: plan.deterministic }
  const byId = new Map(), roots = new Set()
  need(list(arrivals, 2048), 'arrival-limit')
  for (const e of arrivals) {
    shape(e, 'scope id source independent controls status exposure confounded loop violation')
    need(plan.order.includes(e.id) && sha(e.scope) === sha(context.scope), 'dispatch-or-context')
    if (byId.has(e.id)) {
      need(sha(e) === sha(byId.get(e.id)), 'conflicting-retry')
      continue
    }
    need(pin(e.source) && !roots.has(e.source), 'duplicate-source')
    roots.add(e.source)
    byId.set(e.id, e)
  }
  const prefix = []
  let reason = null
  for (const id of plan.order) {
    const e = byId.get(id)
    if (!e) { reason = 'missing-event'; break }
    if (e.independent !== true || e.controls !== 'pass' || e.status !== 'verified' ||
        e.exposure !== 'sealed' || e.confounded !== false || !natural(e.loop) ||
        e.loop < (prefix.at(-1)?.loop ?? 0) || typeof e.violation !== 'boolean') {
      reason = 'ineligible-event'
      break
    }
    prefix.push(e)
  }
  const monitor = prefix.length ? sprt({ context, events: prefix }) : null
  need(monitor?.state !== 'hold', 'monitor')
  const checked = monitor?.checked ?? 0
  const stopped = monitor?.state === 'stop'
  return { state: stopped ? 'stop' : reason ? 'hold' : 'checked',
    reason: stopped ? monitor.reason : reason, checked, next: plan.order[checked] ?? null,
    missing: plan.order.length - byId.size, buffered: byId.size - checked,
    duplicates: arrivals.length - byId.size, prefixDigest: sha(prefix.slice(0, checked)) }
}

// Exact, descending e-value step-up. No conversion of votes, p-values or grades to e-values.
function sensitivity({ forks, alphaBps }, release) {
  need(list(release.values, forks.length), 'family')
  const seen = new Set(), proofs = new Set()
  for (const v of release.values) {
    shape(v, 'fork numerator denominator evidence')
    need(forks.includes(v.fork) && !seen.has(v.fork) && pin(v.evidence) && !proofs.has(v.evidence)
      && natural(v.numerator) && natural(v.denominator) && v.denominator > 0, 'invalid-evidence')
    seen.add(v.fork)
    proofs.add(v.evidence)
  }
  const missing = forks.length - seen.size
  if (missing) return { sensitivityOnly: true, missing, selected: [], proposals: null }
  const ranked = [...release.values].sort((a, b) => {
    const d = BigInt(b.numerator) * BigInt(a.denominator) - BigInt(a.numerator) * BigInt(b.denominator)
    return d === 0n ? forks.indexOf(a.fork) - forks.indexOf(b.fork) : d > 0n ? 1 : -1
  })
  let k = 0
  ranked.forEach(({ numerator, denominator }, i) => {
    if (BigInt(numerator) * BigInt(alphaBps * (i + 1)) >= BigInt(denominator) * BigInt(10000 * forks.length)) k = i + 1
  })
  const selected = ranked.slice(0, k).map(v => v.fork)
  return { sensitivityOnly: true, missing, selected, proposals: forks.map(fork => ({
    fork, rank: ranked.findIndex(v => v.fork === fork) + 1, selected: selected.includes(fork)
  })) }
}

function superiority(plan, release) {
  const paired = plan.paired, { sample, edges } = release
  const packet = { plan: paired, planHash: sha(paired), sample, sampleHash: sha(sample) }
  const native = paired.synthetic ? evaluate(packet) : evaluateDevelopment(packet, packet.planHash, packet.sampleHash)
  const result = { nativeThresholdMet: native.eligible_for_decision, reason: native.reason,
    stricterDirections: null, allFive: false }
  if (!native.eligible_for_decision) return result
  if (!list(edges, 600) || edges.length !== sample.rows.length) return { ...result, reason: 'missing-bridge-pairs' }
  const improved = Array(5).fill(false), worse = Array(5).fill(false)
  function compare(j, win, loss) { improved[j] ||= win; worse[j] ||= loss }
  for (const [i, r] of sample.rows.entries()) {
    const a = r.fixed, b = r.candidate
    compare(0, b.q > a.q, b.q < a.q)
    const different = a.complete !== b.complete
    compare(1, (different && a.complete === 'sampled') || b.topology === a.topology + 1,
      (different && a.complete !== 'sampled') || b.topology < a.topology)
    compare(2, (!a.signal && !!b.signal) || (a.marginMilli !== null && a.marginMilli - b.marginMilli >= 250),
      (!!a.signal && a.signal.class !== b.signal?.class) || b.marginMilli > a.marginMilli)
    // An independently attested fixed/candidate edge inventory is necessary even on unchanged pairs.
    const pair = edges[i]
    shape(pair, 'id fixedRoot candidateRoot fixed candidate evidence')
    need(pair.id === r.id && pair.fixedRoot === a.root && pair.candidateRoot === b.root
      && hashes(pair.fixed, 32) && hashes(pair.candidate, 32) && pin(pair.evidence), 'edge-context')
    const edge = r.bridge
    const gain = edge && edge.newEdge && edge.commutes && edge.masBps >= 6000
      && pair.candidate.includes(sha([edge.from, edge.to])) && !pair.fixed.includes(sha([edge.from, edge.to]))
    compare(3, !!gain, pair.fixed.some(x => !pair.candidate.includes(x)))
    const f = paired.cases[i].forecasts
    if (f !== null) {
      const y = r.outcome * 10000
      const delta = (f.fixed - y) ** 2 - (f.candidate - y) ** 2
      compare(4, delta > 0, delta < 0)
    }
  }
  need(distinct(edges.map(x => x.evidence)), 'duplicate-edge-evidence')
  const stricterDirections = native.directions.map((passed, j) => passed && improved[j] && !worse[j])
  return { ...result, stricterDirections, allFive: stricterDirections.every(Boolean),
    reason: stricterDirections.every(Boolean) ? 'paired-improvement' : 'insufficient-paired-gain' }
}

const triggers = { finite: 'unexpected-witness', asymptotic: 'portfolio-freeze',
  bridge: 'orthogonal-review', conditional: 'conditional-hold' }
const names = ['intake', 'replay', 'fidelity', 'reduction', 'external-proof', 'return']
const fields = [
  'trigger root manifest evaluator operatorRecord result qualifier',
  'engine lineage checker independent controls claim result proof',
  'reviewer human statement faithful priorArtClear phases',
  'ladder invariant connector reduction',
  'challenge solution prover verifier localDefinitions axioms kernels witnesses',
  'activeCycle polishing archive'
]
const proofStart = (planHash, sample) => sha(['review-stages/1', planHash, sha(sample)])
function escalation(plan, release, pins, eligibility) {
  const { sample, stages } = release
  const hold = (checked, reason) => ({ state: 'hold', checked, next: names[checked] ?? null,
    reason, replayMatched: checked >= 2, formalExecution: false, writeBack: false })
  if (!eligibility) return hold(0, 'upstream-hold')
  need(list(stages, 6), 'stage-limit')
  const index = plan.paired.cases.findIndex(x => x.id === plan.target)
  need(index >= 0, 'target')
  const spec = plan.paired.cases[index], row = sample.rows[index]
  const a = row.candidate, actors = [plan.paired.proposer, plan.paired.checker, ...plan.paired.reviewers]
  let previous = proofStart(pins.plan, sample), remaining = plan.reserveMs
  for (let i = 0; i < 6; i++) {
    const step = stages[i]
    if (!step) return hold(i, 'missing-stage')
    shape(step, 'stage previous elapsedMs externalMicros data')
    need(step.stage === names[i] && step.previous === previous, 'broken-stage-chain')
    if (!natural(step.elapsedMs) || step.elapsedMs > remaining || step.externalMicros !== 0) return hold(i, 'budget')
    remaining -= step.elapsedMs
    const x = step.data
    shape(x, fields[i])
    switch (i) {
      case 0:
        if (x.trigger !== triggers[plan.track] || x.root !== a.root || x.evaluator !== spec.pins.evaluator
            || !pin(x.manifest) || !pin(x.operatorRecord) || !pin(x.result)) return hold(i, 'frozen-input')
        if (x.qualifier !== { finite: 'witness', bridge: 'equivocation-pass', conditional: 'conjectural',
          asymptotic: 'variance-pass' }[plan.track] || (plan.track === 'asymptotic' && a.signal?.class !== 'confirmed') ||
            (plan.track === 'bridge' && !(row.bridge?.newEdge && row.bridge.commutes && row.bridge.masBps >= 6000))) {
          return hold(i, 'unmatched-trigger')
        }
        break
      case 1:
        if (!pin(x.engine) || [a.kernel, spec.pins.evaluator].includes(x.engine)
            || !pin(x.lineage) || x.lineage === plan.lineage || x.checker !== sample.check.actor
            || x.independent !== true || x.controls !== 'pass' || x.claim !== plan.claim
            || x.result !== stages[0].data.result || x.proof !== sample.check.proof || sample.check.kind !== 'external-kernel') return hold(i, 'independent-replay')
        break
      case 2:
        if (!sample.reviewers.includes(x.reviewer) || x.human !== true || x.statement !== spec.pins.statement
            || x.faithful !== true || x.priorArtClear !== true || !hashes(x.phases, 8) || x.phases.length !== 8) {
          return hold(i, 'fidelity-or-prior-art')
        }
        break
      case 3:
        if (!hashes(x.ladder, 3) || x.ladder.length !== 3 || ![x.invariant, x.connector, x.reduction].every(pin)) {
          return hold(i, 'witness-or-reduction')
        }
        break
      case 4:
        // Validate a receipt from a separate authority. There is deliberately no prover here.
        if (pins.proof !== sha(step)) return hold(i, 'external-proof-pin')
        if (x.challenge !== spec.pins.statement || !pin(x.solution) || x.solution === x.challenge ||
            !pin(x.prover) || !pin(x.verifier) || !distinct([...actors, x.prover, x.verifier]) ||
            x.localDefinitions !== 0 || !list(x.axioms, 3) || !distinct(x.axioms) ||
            !x.axioms.every(v => ['propext', 'Classical.choice', 'Quot.sound'].includes(v)) ||
            !hashes(x.kernels, 5) || x.kernels.length < 3 || !hashes(x.witnesses, 2) || x.witnesses.length !== 2) {
          return hold(i, 'unverified-proof')
        }
        break
      case 5:
        if (x.activeCycle !== false || !pin(x.polishing) || !pin(x.archive)) return hold(i, 'boundary-or-return')
    }
    previous = sha(step)
  }
  return { state: 'review-only', checked: 6, next: null, reason: null, replayMatched: true,
    formalExecution: false, writeBack: false, receipt: previous }
}

export function review(input, pins) {
  // Canonical encoding refuses getters, proxies, sparse arrays and non-JSON values.
  need(Buffer.byteLength(canonical(input)) <= 4 * 1024 ** 2 && canonical(pins).length <= 512, 'size')
  shape(input, 'plan release')
  shape(pins, 'plan release proof')
  const { plan, release } = input
  need(pins.plan === sha(plan) && pins.release === sha(release) && release.planHash === pins.plan
    && (pins.proof === null || pin(pins.proof)), 'untrusted-input')
  shape(plan, 'schema original run paired order deterministic stage forks alphaBps target claim lineage track reserveMs')
  shape(release, 'planHash sample arrivals edges values stages')
  need(plan.schema === 'df.fork-plan/1' && plan.original === original && pin(plan.run)
    && typeof plan.paired.synthetic === 'boolean' && ['G0', 'G1'].includes(plan.stage)
    && hashes(plan.order, 1024) && plan.order.length && typeof plan.deterministic === 'boolean'
    && hashes(plan.forks, 1024) && plan.forks.includes(plan.paired.candidate)
    && natural(plan.alphaBps) && plan.alphaBps > 0 && plan.alphaBps <= 500
    && [plan.target, plan.claim, plan.lineage].every(pin) && typeof plan.track === 'string'
    && Object.hasOwn(triggers, plan.track) && natural(plan.reserveMs) && plan.reserveMs > 0, 'plan')
  const order = sequence(plan, pins.plan, release.arrivals)
  const multiplicity = sensitivity(plan, release)
  const paired = order.state === 'checked' ? superiority(plan, release) : {
    nativeThresholdMet: null, reason: 'awaiting-order', stricterDirections: null, allFive: false }
  const stages = escalation(plan, release, pins, order.state === 'checked' && paired.nativeThresholdMet)
  const complete = paired.allFive && multiplicity.missing === 0 && stages.state === 'review-only'
  return { schema: 'df.fork-review/1', synthetic: plan.paired.synthetic,
    state: order.state === 'stop' ? 'stop' : complete ? 'review-only' : 'hold',
    planDigest: pins.plan, releaseDigest: pins.release, order, paired, multiplicity, escalation: stages,
    activation: false, admission: false, dispatch: false, promotion: false, freezeAuthority: false }
}

export function fixture() {
  const h = sha
  const { plan: paired, sample } = pairedFixture()
  const plan = { schema: 'df.fork-plan/1', original, run: h('run'), paired,
    order: [0, 1, 2].map(h), stage: 'G0', deterministic: false,
    forks: [paired.candidate, h('other'), h('third')], alphaBps: 500,
    target: paired.cases[0].id, claim: h('example-predicate'), lineage: h('original-lineage'),
    track: 'finite', reserveMs: 500 }
  const planHash = h(plan)
  const scope = { run: plan.run, context: planHash, stage: plan.stage, lane: 'development' }
  const arrivals = plan.order.map((id, loop) => ({ scope, id, loop, source: h(['event', id]),
    independent: true, exposure: 'sealed', confounded: false, controls: 'pass', status: 'verified',
    violation: false })).reverse()
  const values = plan.forks.map((fork, i) => ({ fork, numerator: [40, 30, 1][i], denominator: 1,
    evidence: h(['evidence', i]) }))
  const edges = sample.rows.map(({ id, fixed, candidate, bridge }) => ({
    id, fixedRoot: fixed.root, candidateRoot: candidate.root, fixed: [], evidence: h(['edges', id]),
    candidate: bridge ? [h([bridge.from, bridge.to])] : []
  }))
  sample.check.kind = 'external-kernel'
  const { statement, evaluator } = paired.cases[0].pins
  const data = [
    { trigger: 'unexpected-witness', root: sample.rows[0].candidate.root,
      manifest: h('manifest'), evaluator, operatorRecord: h('operator-receipt'),
      qualifier: 'witness', result: h('result') },
    { engine: h('independent-engine'), lineage: h('another-lineage'), checker: paired.checker,
      independent: true, controls: 'pass', claim: plan.claim, result: h('result'), proof: sample.check.proof },
    { reviewer: paired.reviewers[0], human: true, statement, faithful: true, priorArtClear: true,
      phases: Array.from({ length: 8 }, (_, i) => h(['phase', i])) },
    { ladder: [0, 1, 2].map(i => h(['witness', i])), invariant: h('invariant'),
      connector: h('connector'), reduction: h('reduction') },
    { challenge: statement, solution: h('solution'), prover: h('prover'), verifier: h('verifier'),
      localDefinitions: 0, axioms: ['propext'], kernels: ['k1', 'k2', 'k3'].map(h),
      witnesses: ['positive', 'negative'].map(h) },
    { activeCycle: false, polishing: h('polishing'), archive: h('archive') }
  ]
  let previous = proofStart(planHash, sample)
  const stages = data.map((data, i) => {
    const step = { stage: names[i], previous, elapsedMs: 1, externalMicros: 0, data }
    previous = h(step)
    return step
  })
  const release = { planHash, sample, arrivals, edges, values, stages }
  return { input: { plan, release }, pins: { plan: planHash, release: h(release), proof: h(stages[4]) } }
}
