# Quick Sweep — DESK cluster desk pass (Phase 2)

Date: 2026-12-09. Desk-only pass over every `family=="DESK"` line of `pool/clusters.jsonl`,
joined with `pool/pool.jsonl` (name, sweep_mode, note, tier, difficulty, pointer).
No evaluators run, no computation performed, no web research, no external statuses updated,
no readings fabricated. $0 spend. No entries written to `pool/results.jsonl`; beliefs not
updated for any DESK entry (all `q: null`).

## Protocol

1. For each DESK entry, read its own `sweep_mode` + `note` and verify neither describes a
   cheap exact gate (G0): the statement is theorem-shaped, empirical/unmeasurable, lacking a
   formal model or verifier, an open universal statement over an unbounded domain, a
   claim-verification/audit track, or carries only a *finite shadow* (instance sampling that
   does not decide the general statement). Verdict `DESK`, one entry-specific note per entry,
   in `pool/qs-results/qs-desk-verdicts.jsonl`.
2. Misclassification flag (strict): only where the entry's own `sweep_mode` itself labels a
   G0 and specifies a concrete *exact* finite check (exact small-case computation / exact
   enumeration) that an S-cost evaluator could run. Heuristic/numerical G0 labels and
   finite-shadow descriptions do not qualify. Verdict `DESK-REASSIGN?`, candidate family named.
3. Status notes: entries whose own `note` already records a live external status (claim under
   review/disputed, branch-watch, verification status) keep verdict `DESK` with
   "Status as recorded 2026-12-08" appended — statuses taken as recorded, not re-checked.
4. Incumbents (K1–K5/R1–R5) found in DESK get verdict `INCUMBENT-SKIP`.

## Counts

- Total processed: **177**
- DESK: **174**
- DESK-REASSIGN?: **2** — `360` → ENUM, `398` → ENUM
- INCUMBENT-SKIP: **1** — `R2` (incumbent bench entry found in DESK)
- Status-noted (DESK verdict, status appended): **8** — ERD-28, NT-22, CS-05, CS-06, LV-01, LV-03, LV-09, 566

## Flag justifications (one line each)

- `360` → ENUM: its sweep_mode specifies a G0 *exact* small-case computation of R^(3)(n,n) growth for n≤5 — a concrete finite exact check an S-cost ENUM evaluator could run.
- `398` → ENUM: its sweep_mode specifies a G0 *exact* enumeration of ASMs for n up to ~9 by transfer/backtracking, tabulated against the refined conjectures — a concrete finite exact check an S-cost ENUM evaluator could run.

Not flagged, deliberately: `354` carries a G0 label but it is numerical Lagrangian
optimisation (heuristic hunt) and its own note states no exact cheap evaluator exists;
all "finite shadow" entries (e.g. 403, 437, 466, 501, 540) describe instance sampling that
does not decide their general statements, so they remain DESK.

## Outputs

- `pool/qs-results/qs-desk-verdicts.jsonl` — 177 lines, `{"entry","verdict","q":null,"note"}`.
- `pool/qs-results/qs-desk-cost.csv` — one cost row (class S, $0), `state/cost-ledger.csv` format.
- This artefact. No git commit (per instructions).
