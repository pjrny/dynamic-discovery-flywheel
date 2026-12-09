# NB batch set — "the same round with the corpus-2 methods"

**Status: APPROVED by the operator 2026-12-08. Queued as the continuous
loop's next work.** Design source: corpus-2 audit report §6
(`docs/research/flywheel-methods-corpus2/report.md`).
This document records the design exactly as proposed and approved; it
does not extend it.

Design rule: re-run the current queue's next tranche under the newly
adopted *components*, matched-budget against the incumbent rules,
everything S class, $0 external spend, no gate-ladder movement. Five
batches, mirroring Expanded Cycle 1 cadence (~one focused session
each), inside the standing 10–20% weekly allotment, piecemeal.

## Components adopted (2026-12-08)

From the corpus-2 audit §3/§4 — adopted as *components*, not engines:

1. **EBBI allocation + Beta-quantile prune** — coordination-layer
   component (source: Bønnelykke et al., arXiv:2610.13589). Sample the
   max-std arm for evaluator-budget allocation; prune on Beta-quantile
   non-overlap at γ = 2.5%, **with EBBI's own §V safeguard imported
   verbatim: inject uniform-random candidates when consecutive prunes
   fire**, so the prune rule cannot silently eat an outlier-shaped
   candidate.
2. **d_H-style dual-evaluator disagreement** — a new *scored detector*
   for the signal layer (source pattern: Wang & Coveney,
   arXiv:2609.37629). Two independent cheap evaluators per entry;
   disagreement escalates to the exact check. Precision is measured
   **controls first** (meta-metric spec §2), before any live reading is
   trusted.
3. **Witness-first spend ordering** — inside existing evaluators
   (source pattern: Bicycle Race census, arXiv:2610.13880): cheap
   disqualifying-witness search before any expensive escalation. The
   ladder only reorders spend; gates are the existing exact evaluators,
   unchanged.
4. **GE-DSL transcription lesson** — process rule (source: Dueñez et
   al., arXiv:2611.25880, its Contribution 1): *transcribe the
   incumbent algorithm into a typed representation and its hidden
   parameters fall out* — before evolving anything. (Audit correction
   carried with it: the paper's 17.1×–41.0× figures are the
   pre-search damping re-parameterisation, at *higher* error — not
   evolution's win.)

## The batches

| Batch | Content | Deliverable / gate | Cost |
|---|---|---|---|
| **NB-1 EBBI a/b** | Next ~15 Tier B entries (from entry #43 of 159 in `pool/queue-ec1.json` order): arm (a) incumbent queue rule, arm (b) EBBI max-std allocation + γ = 2.5% Beta-quantile prune + random-injection safeguard, same evaluator budget | Scored-events-per-ledger-row per arm (meta-metric §3 yield); q grades under the enacted 0.25 grade; prune decisions logged with posteriors. Gate: existing evaluators, unchanged | S |
| **NB-2 Disagreement detector** | Rides the same tranche as NB-1: every entry gets evaluator + independent bound/second implementation; disagreements escalate to the exact check | Detector-precision reading on controls first, then live precision; AUROC-style summary vs outcomes. Gate: control-before-scoring | S |
| **NB-3 Witness-first incumbents** | K3: re-run the unresolved f(3,3) on [10] computation witness-first, vs the W2-B2 capped MILP run's timing. K5: rank-22 probes gated behind flattening/border witnesses before ALS time is spent | Timing + result table vs prior runs; K5 Laderman seed (verified exact in EC1) unchanged as control. **Computation only — the K3 human fidelity queue is untouched and stays with the operator** | S |
| **NB-4 GE-DSL pilot (K4)** | Step 1 ONLY: transcribe LRU/FIFO/LIFO/FWF + K4-P1's evolved survivors into a typed paging DSL; expose hidden parameters (tie-breaking, eviction lookahead); re-parameterise and re-score on the exact DP protocol ((3,2), (4,3)) | Parameter map + re-parameterisation delta table — the Dueñez Contribution-1 test: does transcription alone buy anything? | S |
| **NB-5 M7 pilot** | M7 (e-graph rule synthesis, `methods/M7.md`) on ONE Tier B algebraic-identity family: Enumo-style enumeration + cvec candidate generation; every candidate identity verified exactly (rational arithmetic) before recording | Verified rule set + false-candidate rate (a detector-precision reading) | S |

## Explicitly NOT approved / excluded

- **MAP-Elites evolution over the K4 DSL (NB-4 "Step 2") is a separate
  later decision — NOT approved.** NB-4 is transcription only.
- The corpus's self-optimization runtime and J(φ) — **M6 under a new
  name; stays locked** (see `methods/M7.md`).
- Any Lean work beyond lookups; any G3 (Gate G3 standing allocation
  remains 0%).
- GraphMP-style distillation and MetaBBO Λθ training — deferred with
  M3 / the feedback layer (no trainable proposer, no GPU budget).
- Family 379 hull pricing and Chain Theory counts as scheduling or
  queue-priority inputs — not adopted (anti-Goodhart ordering stands).
- Every number that appears only in the corpus's HTML layer (its
  telemetry is fabricated; the honest benchmarks are the papers' own,
  on their own tasks).

## Standing constraints (unchanged by this approval)

$0 external spend · S cost class · no G3 and no proof-grade work ·
no Lean beyond lookups · no M6 · no Left to Solve interaction of any
kind · K3 human fidelity review is the operator's alone — NB-3 is
computation on the existing exact evaluator only and does not touch
the queued draft statement · escalation remains batch-by-batch.

**Expected yield, honestly stated (from the audit):** like EC1, the
likely yield is infrastructure + calibration, not peaks — a tested
allocation rule, a precision-measured disagreement detector, one
resolved-or-better-bounded K3 computation, a K4 parameter map, and a
first exercise of M7. The corpus's strongest verified results are
about spending compute well inside an evaluator loop; that is what
NB-1…NB-5 import.
