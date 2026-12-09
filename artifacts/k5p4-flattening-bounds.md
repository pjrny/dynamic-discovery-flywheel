# K5-P4 — Certified flattening lower-bound dataset (G0, W2-B4)

**Method:** M5 systematisation. Flattening ranks computed **exactly**
(sympy rational rank) for the K5-P3 shortlist tensors. Data:
`artifacts/datasets/k5-week2.json`, code `k5_als2.py` (ALS part) — the
flattening computation ran in the same session script family.

| Tensor | Flattening ranks (3 modes) | Flattening bound | Best known rank | Gap the bound cannot see |
|---|---|---|---|---|
| ⟨2,2,2⟩ | 4, 4, 4 | 4 | 7 (exact) | 3 |
| W | 2, 2, 2 | 2 | 3 (border rank 2) | 1 (rank vs border split) |
| ⟨3,3,3⟩ | 9, 9, 9 | 9 | ∈ [19, 23] | ≥ 10 |

**Reading: FLAT, with the dataset's point made concrete.** Flattening —
the cheapest lower-bound method — saturates at m² for ⟨m,m,m⟩ and is
blind to at least 10 of the ≥19 rank of ⟨3,3,3⟩. The certified dataset
quantifies *where the lower-bound methods disagree* (the path's theme):
flattening says 9, substitution-class methods say 19, constructions say
23. Any future lower-bound artefact in this portfolio must state which
method family it belongs to; a flattening-only "improvement" is now
pre-registered as not interesting.

**Scoring:** certified dataset landed → q = 0.5, w = 2 (G0).
