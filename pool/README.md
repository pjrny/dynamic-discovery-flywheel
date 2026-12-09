# pool/ — the expanded sweep pool (600 problems)

`pool.jsonl` holds **600 entries**: the 10 incumbents (K1–K5 cluster,
R1–R5 bench — their Weeks 1–4 results stand and are NOT re-swept), the 16
sector-native problems mapped in Phase 1 but never run, and 574 harvested
candidates. Design document for using it: `docs/expansion-sweep-plan.md`.
Meta-metrics: `docs/meta-metric-spec.md`. Reconstruction track:
`artifacts/reconstruction-track-design.md`.

**Second harvest batch (2026-12-09).** IDs 301–600 are a second harvest
of 300 entries, 50 per area across six areas in this order: number theory
(301–350), combinatorics (351–400), graph theory (401–450), geometry &
topology (451–500), algebra & analysis (501–550), probability & CS theory
(551–600). Batch-2 IDs are plain sequential numbers. Per-area source files
with the harvesters' temporary area-prefixed IDs are kept as provenance in
`pool/expansion/` (including `*-topup.jsonl` files). Cross-area dedup at
aggregation removed 6 duplicates — GTX-25 (= FIN-08), GTX-37 (= FIN-20),
GTX-45 (= CBX-03), AGX-01 (= TPX-21), CBX-34 (= TPX-48), CBX-39
(= CSX-28) — each replaced by a top-up entry appended at the end of its
area block. The desk-triage honesty caveats below apply to batch 2
unchanged; batch-2 formalisation status is likewise asserted at
collection level only.

**Status: design only.** Nothing in this pool is authorised for execution
beyond desk triage. The standing rules (README.md and the internal operations log, the latter not included in this export) are
unchanged: piecemeal batches, 10–20% of the weekly allotment, $0 external
spend target, no Left to Solve interaction, human fidelity gate never
automated.

## Schema (one JSON object per line)

| field | meaning |
|---|---|
| `id` | stable ID. Prefixes: K/R = incumbents; A/B/D/S/E/F + digit = Phase 1 sector-native codes; ERD/NT/GT/FIN/AN/CS/QI/PH/LV/TP/AG/EX = harvest slices |
| `name` | problem name (statement-level, not a claim) |
| `pointer` | where the statement lives (paper, list, table, or repo file) |
| `source` | the collection/list the entry was harvested from |
| `sectors` | sector tags (A, B, D, Storytelling, E, F) where a concrete mechanism exists; otherwise `["open"]` — the pool is NOT sector-bound |
| `difficulty` | D1 finite/decidable target · D2 hard structured · D3 field-level conjecture · D4 deep programme / Millennium-class |
| `tier` | triage tier, below |
| `sweep_mode` | what a G0 sweep of this entry concretely is |
| `note` | status warnings, live-field flags, honest caveats |

## Triage tiers

- **Tier A — sweep-ready (86 entries).** An exact evaluator exists
  off-the-shelf, OR the statement is already formalised (formal-conjectures),
  OR the problem has a finite shadow with a standard evaluator (prime-pattern
  verification ranges, abc-triple quality, SAT-decidable targets). Tier A
  here means *the finite shadow is sweepable*, never that the conjecture is
  decidable.
- **Tier B — evaluator buildable at S cost (328 entries).** A cheap gate
  exists in principle but the evaluator must be built and calibrated first
  (the Weeks 1–4 lesson: calibration is where false positives are caught).
  Queue order in `docs/expansion-sweep-plan.md` §3.
- **Tier C — desk-watch only (186 entries).** No known cheap gate:
  Millennium-class problems, hardness assumptions, empirical-only
  programmes. These get literature/status monitoring only — the K2
  branch-watch pattern — never sweep batches.

Counts: A 86 · B 328 · C 186. Difficulty: D1 69 · D2 108 · D3 351 · D4 72.
(Batch 1, IDs up to LV-10: A 28 · B 159 · C 113. Batch 2, IDs 301–600:
A 58 · B 169 · C 73.)

## Honesty caveats (read before using any entry)

1. **Desk triage, not verification.** Entries were harvested and tiered at
   a desk on 2026-12-08 from the named sources. Per-file formalisation
   status in formal-conjectures (the repo holds ~7,559 statements, ~1,642
   open, and ~1,029 Erdős files) is asserted at the *collection* level;
   confirming the individual file for a Tier A entry is an S-cost lookup
   that belongs to that entry's intake batch, not to this build.
2. **Family entries** (marked in `name`/`note`) bundle several independent
   finite targets under one ID with a table pointer (e.g. FIN-03, FIN-09,
   EX-05). At intake, a family entry splits into per-target entries before
   any sweep; until then it counts once.
3. **Status can move.** Live-field entries (LV slice, ERD-27/28/29,
   FIN-36, CS-05/CS-06) describe claims under active external review
   (notably openai/math Family 379 and family 161). Their `note` fields
   carry the status as of 2026-12-08; re-check before any use.
4. **A Tier A finite shadow is not evidence about the conjecture.** The
   Weeks 1–4 discipline applies unchanged: a sweep reading is a reading
   about the finite shadow, scored under a pre-registered rubric, and the
   detector lessons (variance floors, matched controls, non-triviality
   conditions) apply to every new evaluator.
