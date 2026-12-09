# K5-P1 — M1

**Problem:** K5 — Finite tensor rank / border rank (omega programme)
**Method:** M1
**Prior P(interesting):** 0.45 — Beta(4.5, 5.5) [PARAM, Phase 2 §2.2]

## Sub-target

Evolutionary program search for decompositions of one specific small tensor with open/recently-improved rank; exact evaluator = decomposition verification

## First deliverable (deliberately not assumed to be a proof)

Verified decomposition (construction), or certified failure to match known rank

## Pre-registered q-rubric (set at B1, before any run on this path)

- q = 0.0 — nothing: no artefact, no usable reading.
- q = 0.5 — the expected deliverable landed, OR a clean signal reading (either direction) with no artefact (addendum §3.1: signal is a scored deliverable).
- q = 0.8 — artefact + signal.
- q = 1.0 — artefact + confirmed anomaly (CONFIRMED signal tier).

Evidence weights: G0 w=2, micro-probe w=1, G1 w=5, G2 w=12, G3 w=30 [PARAM].
No unscored cycle updates beliefs. Rubrics are pre-registered to block post-hoc grade inflation.

## Status

G0 run once (B5, default branch): evaluator + ALS calibrated on known ranks, FLAT. See results.jsonl.
