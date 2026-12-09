# EC1 batches EC-K1 + EC-RT2 — incumbent touch and mutation-track control

## EC-K1 — K1 touches

Script: `artifacts/datasets/ec_k1_touch.py` · Data: `artifacts/datasets/ec-k1.json`

**K1-P1 seed extension (scored G0, q = 0.5, w = 2):** the seed
dataset (`artifacts/datasets/k1-rank-vs-bounds-seed.csv`) extended
from n ≤ 3 to n = 4 for EQ, IP, GT. Exact sympy ranks match the
classical closed forms: rank(EQ₄) = 16, rank(IP₄) = rank(GT₄) = 15;
distinct rows 16 throughout; greedy fooling sets 16 (EQ), 4 (IP),
15 (GT). Clean landing, reading FLAT.

**K1-P3 cover touch (UNSCORED meta-evidence; P3 stays parked at
0.231):** exact rectangle-cover number of GT at n = 4 is **15 =
rank(GT₄)** — the cover-equals-rank pattern from n ≤ 3 (all six
functions) extends one more step. P3's spike detector does not
fire; nothing moves it out of the park band. Reported because the
queue said "sweep-grade touches only unless a reading moves it" —
the reading does not move it.

## EC-RT2 — Quadratic Reciprocity control case (mutation track)

Script: `artifacts/datasets/ec_rt2_control.py` · Data: `artifacts/datasets/ec-rt2.json`

**Verdict: route-novelty metric VALIDATED at proxy level.**
The four classical routes to quadratic reciprocity (Gauss's lemma,
Eisenstein, Zolotarev, Gauss sums), encoded as lemma-dependency
sets from their standard textbook presentations, are pairwise
separated by the metric in both directions — minimum directed
novelty **0.600** (Gauss vs Eisenstein, the two closest routes),
maximum 1.000 (Zolotarev vs Gauss sums, disjoint lemma sets). The
paraphrase control (Gauss's route re-narrated, same dependencies)
scores **0.000** in both directions, under the 0.1 failure line.
Pre-registered criterion met on both clauses.

Diagnostics and limits, stated plainly: (1) this is a *proxy*
measurement — lemma sets from textbook presentations, not extracted
from formal dependency graphs; the Lean-blueprint extraction is
next-cycle infrastructure, and the single-proof mutation run stays
next cycle per the operator decision. (2) The survey-hybrid diagnostic
scores 0.40 / 0.36 against its parents — above the 0.3 line —
because the metric is route-vs-route, not route-vs-corpus; a merged
route inherits mass from both parents and still looks novel against
either one alone. The real implementation should measure novelty
against the union of known routes. Neither caveat overturns the
control verdict; both bound what it licenses.
