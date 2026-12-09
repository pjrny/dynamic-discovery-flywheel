# K2 branch watch — Week 4 status re-check (W4-B1, 2026-12-08)

**Scope:** external trigger check only, per the Week 4 queue item 1. One
lookup pass over public sources. No internal K2 work, no re-aim, no
re-scoring — regardless of outcome, any branch decision stays with the
user.

## Status as of 2026-12-08: UNCHANGED from the Week 3 direction review

Settling evidence defined in W3-B1: (a) a specialist referee report on
the existence argument, or (b) an independent Lean rebuild of family
161's development + transitive axiom audit. **Neither has appeared.**
No retraction or correction has appeared either.

What stands (all pre-Week-4, re-confirmed this pass):

- Three third-party Comparator acceptances: MathVet 2026-10-08
  ("comparator-sandboxed-pass"), Toledo cert-machine 2026-10-10
  ("CERTIFIED", Lean kernel + nanoda), McBurnett 2026-10-11
  ("accepted", 349 s, 6.5 GiB).
- Main-statement fidelity: MathVet assesses the formalised `main` as a
  faithful Sidorenko counterexample (explicit H, 35 vertices / 66
  edges, checked by script); the "partial / narrower" labels cover
  only the Skokan–Thoma forcing sentence, which has no Lean statement.
- The host G remains existence-only (RandomHost sampling); no explicit
  adjacency list or order n is published, so there is still no finite
  object for anyone to recompute.

Marginal items since the Week 3 review — none is settling evidence:

- A claim-triage registry (reviewed 2026-10-31) keeps the Sidorenko
  claim flagged `claim_needs_review`: "formal statement checked only,
  not the proof"; its extractability audit independently reconstructed
  the 22-face incidence pattern and confirmed the host is
  existence-only.
- A prize-catalog entry (review note 2026-10-08) records the claim as
  published with "independent mathematical review, a clean Lean build,
  transitive axiom audit and Comparator execution have not been
  performed in this catalog update" — i.e. the catalog itself lists
  the audit as outstanding.
- An independent JS self-check page verified the finite complex's
  properties (all 33 pairs in exactly two faces, Table 1/2 entries,
  small-host counts, small hosts obey Sidorenko exactly) and states
  plainly: "Not checked: the existence of the host."
- Prove2Me's Sidorenko mission page still reads "has not yet been
  reviewed by the community".

## Watch verdict

**Trigger NOT fired.** The claim's public status is exactly where the
Week 3 direction review left it: mechanically rechecked, main
statement faithful, specialist-unreviewed, host existential. K2's
paths continue at their current aim; the pre-drafted Branch-S path
set (`artifacts/k2-direction-review-w3.md` §(c)) stays on the shelf.
The next watch is a fresh operator decision, not an internal obligation.
