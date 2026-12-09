# EC1 batch EB-6 — Tier B blocked/desk family + two real probes (9 entries)

Script: `artifacts/datasets/ec_eb6.py` · Data: `artifacts/datasets/ec-eb6.json`
Postures declared in the script header before any run.

## Desk/scoping entries (q = 0.25 each — the enacted scoping grade)

| entry | posture (declared) | status |
|---|---|---|
| PH-01 3D Ising bootstrap | conservative (0.150) | **Blocked: SDPB absent** in this environment. Evaluator specified (SDPB navigator feasibility; first computation = reproduce the (Δσ, Δε) island at low resolution). Scoped only — no numbers fabricated. |
| PH-02 3D O(N) bootstrap | conservative (0.150) | Same SDPB blocker, per-target. Scoped only. |
| EX-07 Gross–Neveu bootstrap | conservative (0.150) | Same SDPB blocker. Scoped only. |
| B2 quantum money from LWE | conservative (0.100) | Construction-side: the finite shadow is a scheme-specification audit against the LWE anchor — a literature task, not an S-cost computation here. Scoped only. |
| S3 narrative-coherence entropy | conservative (0.100) | Metric computable from the source framework, but validation needs human-correspondence data, absent here. Scoped only. |
| PH-05 synthesisability audit | conservative (0.150) | Needs a synthesis-outcomes database (absent). Evaluator spec recorded (join stability labels to outcomes; precision/recall of the label). Scoped only. |
| PH-06 GNoME re-verification | conservative (0.150) | Needs DFT recomputation infrastructure (absent). Scoped only. |

## QI-04 — MUBs in dimension 6 (logical, declared 0.250) → q = 0.25, FLAT

Verified exactly: the identity basis and the Fourier basis F₆ are
mutually unbiased (max overlap 0.408248 = 1/√6 to 1e-12). The
bounded numerical search for a third basis (random-unitary
annealing against both, 3,000 steps) reached best max-overlap
**0.4871**, short of the 0.4082 threshold — tabulated MUB triples in
d=6 exist in the literature, but this search does not reach one at
S budget; the frontier is the deliverable. Partial grade (the
planned triple verification became a pair verification + frontier).

## R4 — QEC under correlated noise, bench (machiavellian, declared 0.350) → q = 0.5, FLAT

Own state-vector simulation of the [[5,1,3]] perfect code (Stim is
absent; 32-dimensional states in numpy). **Convention bug caught by
the self-check:** the printed 16-term |0_L⟩ expansion did not match
this file's generator convention (assert fired before any trial).
Fix: the code space is now *derived* from the generators (projector
onto the joint +1 eigenspace); self-check then passed in full —
states stabilised, orthogonal, **15 distinct syndromes** for the 15
single-qubit errors (the perfect-code property).
Logical failure rates (400 shots per cell): at physical rate 0.02,
iid **0.000** vs burst **0.025**; at 0.05, iid **0.010** vs burst
**0.065**. Correlated bursts defeat weight-1 recovery several times
harder than iid noise at comparable marginal rates — the bench
problem's finite shadow, measured end-to-end in-house.

Gate ledger: 9/9 on target.
