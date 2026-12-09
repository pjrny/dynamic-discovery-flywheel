# Quick Sweep QS-SDP — G0 artefact (2026-12-09)

## Protocol (pre-registered)
Evaluator: `artifacts/datasets/qs_sdp.py` (data: `artifacts/datasets/qs-sdp.json`), local tooling only.
Controls first; controls fail ⇒ BLOCKED. G0 budget: smallest meaningful instance, ≤~15 s/entry
(max observed 3.5 s). Witness-first: exact small case or LP bound before any SDP attempt.
Scoring: EC1 format to `pool/qs-results/qs-sdp.jsonl`; q=0.5 only if a real SDP (or exact
equivalent) ran, q=0.25 scoped (solver absent, exact/LP shadow only — EC1 precedent), q=0 none.
Posture declared before run: logical, all entries. Cost: S-class, $0, no installs.

## Local solver inventory
numpy 1.26.4 ✓, scipy 1.11.4 ✓ (linprog/HiGHS, optimize). cvxpy ✗, picos ✗, cvxopt ✗,
networkx ✗, SDPB binary ✗ (absent, confirming EC1). **No SDP solver exists on this machine** —
no SDP reading is claimed anywhere below; every number is an exact enumeration, a closed-form
evaluation, a construction witness, or a scipy LP (Delsarte) bound.

## Controls (all PASS)
- MaxCut exact brute force: C5 = 4 ✓ (known 4); cube Q3 = 12 ✓ (known 12, bipartite).
- Lovász θ(C5) = √5 via exact shadow both sides: α(C5⊠C5) = 5 exactly (bitset MIS, 25 vertices)
  ⇒ θ ≥ √5 = 2.236068; umbrella orthogonal representation in pentagram order,
  c² = −cos144°/(1−cos144°) = 1/√5 ⇒ θ ≤ √5. Both bounds coincide with √5 ✓.

## Summary
16 SDP-family entries: 13 newly scored (all q=0.25, all FLAT), 3 PRIOR (PH-01, PH-02, EX-07 —
already in `pool/results.jsonl` from EB-6 at q=0.25 for the same SDPB-absent reason).
0 incumbents in this family. Verdicts: CONTINUE 7, PARK 6, PRIOR 3, KILL 0.

| entry | G0 shadow (all exact/LP, from full run) | verdict |
|---|---|---|
| GT-30 | Fano structure verified (7 lines); ex(6,Fano)=20 exact but vacuous (copy needs 7 pts) | PARK |
| FIN-12 | kissing d2=6 exact; icosahedron 12 pts, min angle 63.4349°; Delsarte LP A(3,60°)≤13.244 | CONTINUE |
| FIN-13 | dim-2 hex packing density π/(2√3)=0.9069 (construction identity) | PARK |
| FIN-16 | pentagon two-distance set: size 5, distances {1.175571, 1.902113} (exactly 2) | CONTINUE |
| QI-09 | CHSH classical max = 2 exact (16 deterministic strategies); quantum 2√2 | PARK |
| LV-05 | greedy dim-12 spherical code, seeded: 120 points at ≥60° (valid LB witness) | CONTINUE |
| GT-41 | α(C7)=3, α(C7⊠C7)=10 exact ⇒ θ(C7)∈[3.1623, 3.5] (fractional hi) | CONTINUE |
| GT-44 | Zarankiewicz shadow exact: z(3,3)=6, z(4,4)=9 (C4-free bipartite brute force) | PARK |
| 420 | exact min triangles: n=5, e=7 ⇒ 2; n=6, e=10 ⇒ 3 (exhaustive) | CONTINUE |
| 421 | affine-plane(3) incidence graph: 21 vtx, 36 edges, max common neighbours 1 ⇒ C4-free ⇒ cube-free, ex(21,Q8)≥36 | PARK |
| 497 | A(circle,60°)=6 exact; octahedron A(3,90°)≥6 (max cos 0.0); Delsarte LP ≤13.244 | CONTINUE |
| 598 | Wootters EoF(Werner): p=0.5→0.117619, p=0.75→0.498973, p=1→1.0 (closed form) | PARK |
| 599 | I3322 classical max = 0 exact (64 deterministic strategies); quantum LB 0.250 from below (seeded DE, explicit two-qubit strategy) vs known max 0.250875 | CONTINUE |

## Non-FLAT entries (full)
None. Every reading is FLAT: each shadow reproduced or was consistent with its known value
(tightest: 599's from-below 0.250 against the known I3322 quantum maximum 0.250875; GT-41's
exact-power interval [3.1623, 3.5] contains the known θ(C7) range (3.3176, 3.3272) without
tightening it; the Delsarte LP bound 13.244 for A(3,60°) is the known non-tight LP behaviour —
true value 12, reached only with SDP/Schrijver strengthening, which is absent).

## EBBI second looks (≤20% of 13 newly scored ⇒ 2)
Max-uncertainty pool by prior Beta variance (γ=2.5% quantile prune applied; no entry pruned,
all lower quantiles ≤0.5): [599, LV-05, FIN-16, FIN-12, 497, FIN-13]. Seeded random picks (≥2):
**FIN-13, FIN-12**.
- FIN-12: Delsarte LP re-run at degree K=10, finer grid (1201 pts): bound 13.158 vs 13.244 — consistent.
- FIN-13: independent Monte Carlo coverage of the hexagonal lattice (seeded, 8000 samples):
  0.9117 vs exact 0.9069 — consistent within MC error.

## Corrections / notes
- First control run caught an umbrella error (azimuth step 72° instead of pentagram 144°);
  fixed before any entry was scored — controls did their job.
- PARK ≠ KILL throughout: every PARK is blocked by the missing SDP solver/SDPB or by the
  SDP being the entry's named evaluator, not by a failed shadow. All shadows passed.
- 599's quantum LB is a from-below strategy value only; the NPA upper side cannot run here.
- LV-05's 120 is a random-greedy witness, not a frontier claim (dim-12 kissing frontier is far above).
