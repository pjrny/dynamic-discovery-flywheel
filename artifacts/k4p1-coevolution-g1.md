# K4-P1 G1 (W4-B3) — cycle-seeded adversarial co-evolution

**Path:** K4-P1 (M1). **First deliverable (pre-registered):** worst-case
request sequences + measured ratio tables. Code:
`artifacts/datasets/k4p1_coevolution_g1.py`; data:
`artifacts/datasets/k4p1-coevolution-g1.json`. Cost S, $0, ~8 s.

**Setup.** Adversary = elitist evolution (pop 40 × 60 gens; point /
swap / insert / delete / reversal mutation + crossover) over request
sequences, fitness = ALG cost / exact DP offline optimum. Seeded with
the full (k+1)-page cycles, rotations and prefixes (K4-P2's Week 2
characterisation), not random sequences. Panel: LRU, FIFO, LIFO, FWF.
Instances: (pages 3, k 2) control — proved regime; (pages 4, k 3)
target — the first open regime, run at two length budgets.

## Ratio tables (evolved best vs pure cycle)

| Instance | Alg | Cycle @ budget L | Evolved best | Cycle @ evolved length | Margin |
|---|---|---|---|---|---|
| 3 pages, k=2, L=14 | LRU | 1.75 | 1.846 (len 26) | 1.857 | −0.011 |
| | FIFO | 1.75 | 1.846 (len 28) | 1.867 | −0.021 |
| | FWF | 1.75 | 1.867 (len 28) | 1.867 | 0.000 |
| | LIFO | 1.25 | 9.333 (len 28) | — | pathology, see below |
| 4 pages, k=3, L=16 | LRU | 2.00 | 2.400 (len 30) | 2.500 | −0.100 |
| | FIFO | 2.00 | 2.400 (len 30) | 2.500 | −0.100 |
| | FWF | 2.00 | 2.455 (len 32) | 2.462 | −0.007 |
| | LIFO | 1.25 | 7.000 (len 31) | — | pathology |
| 4 pages, k=3, L=24 | LRU | 2.40 | 2.625 (len 48) | 2.667 | −0.042 |
| | FIFO | 2.40 | 2.625 (len 48) | 2.667 | −0.042 |
| | FWF | 2.40 | 2.647 (len 48) | 2.667 | −0.020 |
| | LIFO | 1.40 | 10.000 (len 48) | — | pathology |

## What evolution actually found

- **For LRU / FIFO / FWF: stuttered cycles, and nothing better.** The
  winners are the pure (k+1)-cycle decorated with 0–5 immediate
  repeats. Their headline ratios exceed the cycle *at the seed
  budget* only because insert mutations made them longer (ratio
  climbs toward k with length). **At matched length, no evolved
  sequence beats the pure cycle for any of the three algorithms**
  (margins −0.10 … 0.00). The apparent G1 "wins" in the raw run were
  a length artefact, caught by the matched-length control before
  any number was reported.
- **For LIFO: the classical two-page alternation pathology.**
  Winners alternate two pages (OPT = 3–4 total faults while LIFO
  faults ~every request; ratios 7–10). This is LIFO's known
  non-competitiveness, recovered by the adversary, with the ratio
  inflated by the tiny OPT denominator. Not an anomaly.
- Ratios above k at finite length (e.g. LRU 2.625 at k = 3, len 48
  pure cycle 2.667) are finite-horizon effects of the empty-cache
  start and small OPT denominators; the competitive ratio is an
  asymptotic notion and nothing here touches it.

## Reading (the G1 deliverable)

The expected deliverable landed: worst-case sequences + ratio
tables for the panel on both regimes, plus a sharper form of
K4-P2's characterisation — at this scale the adversary's optimum
for marking-class algorithms **is** the pure (k+1)-cycle, now
established against a directed adversary with a matched-length
control rather than by exhaustive tables alone. The obstruction
for P1's route is thereby localised: finite paging instances at
this size contain no extremal structure beyond the cycle for an
adversary to find; a G2 would have to change the instance class
(general metrics, larger k), not the search.

**Scoring:** expected deliverable + clean signal reading, no
anomaly → q = 0.5, w = 5 (G1). Reading: FLAT.
