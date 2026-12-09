# K2-P4 — Failure atlas: where Sidorenko attempts stall (G0, W2)

**Batch:** W2-B3. **Method:** M5 literature mining (web lookups, 2026-12-08).
**Deliverable:** failure atlas + target shortlist feeding K2-P1.

## What is proved, and by which machine

| Class | Machine | Source |
|---|---|---|
| Trees, even cycles, complete bipartite K_{s,t} | direct / Jensen / Markov chain | Sidorenko 1991–93 |
| One side ≤ 4 vertices | case analysis | Sidorenko |
| Hypercubes Q_d | graph norms (Hatami) | Hatami 2010 |
| A vertex adjacent to ALL of the opposite side ("dominating vertex") | entropy / reflection (Hölder) | Conlon–Fox–Sudakov 2010 |
| Gluing along a complete side; blow-ups H_A^p for every H | gluing + tensor power | Li–Szegedy 2011; Conlon–Lee 2021 |
| Tree-arrangeable; strongly tree-decomposable; subdivisions of cliques | entropy method; branching random walks | Szegedy 2015; Kim–Lee–Lee 2016; Conlon–Kim–Lee–Lee 2018 |
| Degree-sequence divisibility condition on one side | entropy + divisibility | Conlon–Lee (blow-ups paper) |

## Where every known machine stalls — the same wall, five faces

1. **No dominating vertex, no gluing structure.** The smallest open case
   K_{5,5}\C_{10} (Möbius ladder, 10 vertices, 15 edges, 3-regular) has no
   vertex adjacent to all of the opposite side and no tree decomposition of
   the covered types — CFS reflection and Li–Szegedy gluing both fail at
   the first step (verified by inspection in W2-B3's K2-P1 run: max degree
   3 < 5).
2. **Sum-of-squares cannot certify it.** Blekherman et al. (arXiv:1812.08820):
   the smallest open case is a "trivial square" and H − e^{15} is not SOS —
   the flag-algebra/SOS route is *provably* closed for this H, not merely
   untried.
3. **Norming route blocked.** K_{5,5}\C_{10} is not weakly norming
   (Conlon–Lee-line result), closing Hatami's norm machinery for it.
4. **Entropy method needs a decomposition the graph doesn't have.** Every
   entropy proof routes through a recursive/tree-like decomposition or a
   divisibility condition; the Möbius ladder's cyclic symmetry defeats the
   known sufficient conditions while satisfying none of them.
5. **The general statement may simply be false.** openai/math family 161
   (Oct 2026) claims a counterexample at sides (13, 22), Lean proof
   Comparator-rechecked by third parties, community review pending. If it
   stands, the live question is the threshold Sid(r): true for r ≤ 4,
   refuted at r = 22, open for 5 ≤ r ≤ 21 — and K_{5,5}\C_{10} sits
   exactly at the bottom of the open interval (r = 5).

## Target shortlist for K2-P1 (ranked by gate-ability)

1. **K_{5,5}\C_{10}** — smallest open pattern; exact step-graphon densities
   computable today (W2-B3 ran it); a proof here likely needs a genuinely
   new inequality, a counterexample would be historic. Either outcome is
   portfolio-moving.
2. **Sid(5) as a class question** — if the family-161 claim stands, "is
   every (5,5)-sided H Sidorenko?" is the sharpest finite reformulation.
3. **Twisted blow-ups of cycles C_{2k}\K_2-type graphs** — known not weakly
   norming, Sidorenko status open; a second data point on whether
   "not norming" correlates with "not Sidorenko".

**Scoring:** atlas + shortlist landed (the path's expected deliverable) →
q = 0.5, w = 2 (G0). No anomaly claimed: the family-161 event is recorded
in K2-P3's artefact and the W2 signal compilation, not scored here.
