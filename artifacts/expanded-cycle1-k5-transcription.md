# EC1 batch EC-K5 — K5-P1 transcription (operator-approved) + rank-22 probes

Script: `artifacts/datasets/ec_k5_transcription.py` · Seed artefact:
`artifacts/datasets/k5-rank23-laderman-seed.json` · Data:
`artifacts/datasets/ec-k5.json`

## Transcription verdict: VERIFIED EXACT

Laderman's 1976 rank-23 decomposition of ⟨3,3,3⟩, transcribed from the
triad list in-repo (AFTD formalisation page for
`matrix3_tensor_rank_le_23_of_comm_ring`, where the scheme is Lean
kernel-checked) into harness factor format U, V, W ∈ ℤ^{9×23},
coefficients in {−1, 0, 1}, 153 nonzeros total. **Exact integer
reconstruction of the ⟨3,3,3⟩ tensor: max abs error 0** — verified
independently in this batch (not inherited from the W4 feasibility
check, which also passed). The seed is now durable, reusable
infrastructure: the exact-seed prescription that FIN-22 and FIN-23
both pointed at this cycle now exists for ⟨3,3,3⟩.

Scoring (pre-registered in the cycle tasking): K5-P1 G1 **q = 0.8,
w = 5** (artefact + verified seed infrastructure).

## Instrument discipline inside the batch

The batch's first ALS implementation had its A- and B-mode target
unfoldings transposed. The exact-seed polish assertion caught it
before any probe number was read (polish from an exact point drifted
to rel err 1.16 — a broken instrument, not a result). ALS rewritten
with explicit unfoldings and gated on two calibrations, both passed:
W tensor rank 3 at 6.4e-17; ⟨2,2,2⟩ rank 7 at 4.6e-15 (the B5 shapes);
polish from the exact Laderman point then held at 4.7e-15.

## Rank-22 micro-probes (G0/G1 grade only): clean negative

- 16 random-restart ALS runs at rank 22: best rel err **0.071**.
- 23 drop-one-term seeded runs (each Laderman term dropped in turn,
  small noise, polish): best **0.192** — truncation-shaped seeds are
  again the wrong shape, replicating W3-B2's class-A result on the
  now-exact seed.
- No rank-22 decomposition found. ALS silence is not evidence about
  rank 22, which remains open (19 ≤ R(⟨3,3,3⟩) ≤ 23 over ℚ).
  Reading: FLAT. Scoring: K5-P1 G1 **q = 0.5, w = 1**.

## Standing after this batch

K5-P1's decision score crosses into the promote band (≥ 0.45) on the
transcription. Escalation eligibility is **not** met and nothing is
enacted: G3 requires the promote band held through a full G2 cycle
AND a PEAKING CONFIRMED (10⁻³) trigger AND the operator's explicit go —
no G2 cycle has run and no peak exists. The live aim going forward
is ℚ/ℝ rank-22 probes at G0/G1 grade only, now with an exact seed
infrastructure the W3 prescription asked for.
