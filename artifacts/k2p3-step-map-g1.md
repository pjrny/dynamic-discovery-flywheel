# K2-P3 — G1 step map: formalising one proved special case of Sidorenko (trees)

**Batch:** W2-B1 (Week 2, first promote-band G1, queue order #1).
**Gate posture:** G1 in small-batch form. NO Lean was written (rule: no
formalisation beyond lookups). The deliverable is the step decomposition of
the catalogue step "Sidorenko for trees" with per-step presence verified by
lookup, and the obstruction localised. Per the Phase 2 rule, a localised
obstruction scores q = 0.5 at G1 — it is a result, not a failure.

## Status event recorded during this batch (external, not our artefact)

The general K2 statement's truth status changed in the literature after
Phase 1/2 were drafted: openai/math **family 161** (manuscript dated
2026-09-23, released 2026-10-06) claims a **counterexample to Sidorenko's
conjecture** — H = incidence graph of 22 triples on 13 points (35 vertices,
66 edges, sides 13 and 22), with a finite host G and
t(H,G) < t(K₂,G)^66. Third-party groups re-ran the Lean proof through
Comparator (MathVet "comparator-sandboxed-pass", 2026-10-08; a second
group's cert-machine run with the nanoda kernel, "CERTIFIED", 2026-10-10)
and assessed the encoded statement as expressing the counterexample
(MathVet: "a faithful Sidorenko counterexample"; the same manuscript's
second claim, on the Skokan–Thoma forcing conjecture, has NO statement and
is not covered). Community review is still pending — the claim is
mechanically re-checked, not yet community-accepted.

Consequences for this path, recorded not acted on:
- The **tree case is unaffected**: trees are Sidorenko regardless of the
  general claim. This G1's target step stays valid.
- The problem slot's centre of gravity shifts from "prove in general" to
  the **threshold question**: Sid(r) (all bipartite H with both sides ≤ r)
  holds for r ≤ 4 (classical) and is refuted at r = 22 if the claim stands;
  the exact threshold in 5 ≤ r ≤ 21 is open. The smallest single open
  pattern remains K_{5,5}\C_{10} (sides 5, 15 edges).
- This event triggered NO belief update (not a scored cycle of ours) and
  NO portfolio freeze (the freeze rule covers CONFIRMED PEAKING from our
  own gate runs). It is logged in state/signals.jsonl as an external
  ORTHOGONAL-direction event; a human direction review is owed.

## Step decomposition — "Sidorenko for trees", finite encoding

Target step (smallest merged-step candidate): for every tree T and every
finite host graph G, hom(T,G) · |V(G)|^{e(T)} ≥ hom(K₂,G)^{e(T)} ·
|V(G)|^{|V(T)|} (densities cleared to integers, the registry encoding).

| # | Step | Presence (verified by lookup, 2026-12-08) |
|---|---|---|
| S1 | Graph / adjacency encoding (Bool matrix or SimpleGraph) | PRESENT — Mathlib `SimpleGraph`; also registry encodings |
| S2 | Homomorphism count `homCount` as a finite count over vertex maps | PRESENT outside Mathlib — formal-conjectures staging (B3 probe) and the "100 problems" registry's `Hundred.Statements.Sidorenko.homCount` (base-n digit encoding, kernel-checked in CI). NOT in Mathlib proper |
| S3 | Density normalisation t(H,G) = hom / n^{|V(H)|} and the cleared integer inequality | PRESENT in registry code (same sources as S2); NOT in Mathlib |
| S4 | Tree induction skeleton: leaf removal + degree bookkeeping | ABSENT as packaged lemmas everywhere checked; elementary but unwritten |
| S5 | The analytic step of the classical proof (stationary Markov chain / entropy chain rule over the graphon) | ABSENT — Mathlib has no graphon theory (B3) and no entropy-of-homomorphism API; this is the known priced gap |
| S6 | Finite↔graphon bridge (finite statement implies / is implied by the graphon statement) | ABSENT — depends on S5's layer existing at all |

## Localised obstruction (the G1 result)

The obstruction is **not** the encoding layer: S1–S3 exist and are
kernel-checked in registry code, so a finite tree case is closer than the
"no graphon theory in Mathlib" headline suggested in Week 1. The
obstruction is exactly **S5+S6**: the classical tree proof is analytic
(Markov-chain entropy over a graphon), and neither the graphon layer nor
the bridge exists in any checked library. Two routes exist, neither is a
lookup: (a) formalise the analytic proof — XL tail, unchanged from B3's
pricing; (b) find/produce a purely finite proof of the tree case suitable
for the S2 encoding — a research step, not a formalisation step, and the
cheaper of the two. Route (b) is the recommended re-scope if this path is
funded again; it converts K2-P3 from an M2 formalisation leg into an
M2-with-M3-front-end leg.

**Scoring:** deliverable partially landed (step map + verified presence),
obstruction localised at S5/S6 → q = 0.5, w = 5 (G1). No catalogue step
merged (that requires Lean, deferred). Path remains in the promote band
on prior strength; the re-scope recommendation is the actionable output.
