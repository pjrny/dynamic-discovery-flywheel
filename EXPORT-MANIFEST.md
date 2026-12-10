# Export Manifest — public edition

This repository is a curated public snapshot of a private working repository.
This manifest is the reusable allowlist for future snapshot exports: include
what is listed under *Included*, exclude what is listed under *Excluded*,
apply the scrub rules, and diff against this file before publishing.

Export date: 2026-12-09 · Framework version: `fw-2026-12-09-r2` (the
original 2026-12-09 snapshot was `fw-2026-12-09-r1`) · Source state:
private repo through Governance V2 enactment, the Quick Sweep of 600,
NB-1..NB-5, CD-SDP1, the completeness tag (governance §9), margin
recording (§10), the culture metrics (meta-metric spec §6, with the
2026-12-09 back-report), and the Lean watch.

## Included

- `docs/` — all design documents (phase1 report, phase2 design + cost
  addendum, expansion-sweep plan, meta-metric spec, risk-reward layer,
  nb-batch design, governance-solver design, governance-v2-enacted,
  cluster-map, lean-watch, ledger-exchange).
- `docs/research/` — the two research studies that shaped the programme,
  copied with provenance intact:
  - `authentic-human-sector-problems/` — sector-problem mapping study,
    phase-2 design, cost addendum.
  - `flywheel-methods-corpus2/report.md` — forensic audit of an externally
    supplied method corpus (the audit that produced the M7 slot and the
    adopted components).
- `methods/` — method cards (README with M1–M6 slots, M7 card).
- `pool/` — `pool.jsonl` (600 entries), `clusters.jsonl`, `README.md`,
  `beliefs.toml`, `queue-ec1.json`, `results.jsonl`, `expansion/`
  (per-area harvest provenance), `cluster-parts/`, `qs-results/`
  (per-cluster sweep verdicts and costs).
- `problems/` — K1–K5 problem statements, Lean statement files, per-path
  records and results.
- `bench/` — R1–R5 bench problem statements.
- `harness/` — belief/pool updaters, NB-1..NB-5 batch runners, Clarabel
  smoke test, harness README.
- `artifacts/` — all run artefacts: weekly and cycle signal maps, programme
  summary, Expanded Cycle 1 batch reports, Quick Sweep per-cluster reports,
  reconstruction-track design, evaluator scripts and datasets under
  `artifacts/datasets/` (`.py`, `.json`, `.csv`, `.md`).
- `state/` — the published ledgers: `signals.jsonl`, `cost-ledger.csv`,
  `gate-ledger.csv`, `beliefs.toml`, `nb-fragments/`,
  `completeness-tags.jsonl`, `lean-watch.jsonl`.
- `LICENSE` (MIT), `README.md`, `.gitignore`, this manifest.

## Excluded (private working material)

- `HANDOFF.md` — internal operations log (session-by-session working notes).
- `reviews/` — the human statement-fidelity review queue. This is a named
  human's pending review work; only the *process* is public (described in
  `docs/phase2-design.md`). Ledger entries in `state/` and `problems/` that
  reference review-queue file paths remain as provenance; the files
  themselves are not exported.
- `.venv-sdp/` — machine-local solver virtualenv (Clarabel/SCS); reinstall
  from `harness/clarabel_smoke.py` requirements instead.
- `.git/` of the source repo — this edition starts a fresh history.
- `__pycache__/`, `*.pyc` — build residue.
- The source repo's root `README.md` — replaced by the public README.
- Anything whose content is internal process notes rather than framework,
  data, code, or results. When in doubt: exclude, and list it here.

## Scrub rules applied to this export

Scientific content is byte-identical wherever possible; the following
categories were searched for and neutralised in prose (code semantics
unchanged; one hardcoded path in a sweep script was made script-relative):

1. **Personal identifiers** — personal names and email addresses: none found
   in file contents (verified by grep). The source repo's git author identity
   is a project-agent identity, not a person; this edition's history is new.
2. **Absolute / local paths** — home-directory and workspace paths replaced
   by repository-relative paths (research sources now point at
   `docs/research/…`).
3. **Third-party project references** — the originating organisation's name
   and unrelated businesses/projects removed; the six application sectors
   are referred to neutrally ("the programme's sectors"). Third-party
   research citations (papers, public repos) are untouched.
4. **Personal budget details** — the framework's budget *parameters*
   (e.g. the 10–20%-of-weekly-budget cap, $0 external spend) are design
   content and are kept; the original operator's personal plan specifics
   (plan type, usage percentage, reset timestamps) were removed.
5. **Chat-internal phrasing** — "the user" as a conversational referent was
   rewritten to the framework role "the operator" throughout; dated decision
   provenance ("operator-approved 2026-12-08") is kept where it reads as
   project history. Internal-log references (`HANDOFF.md`) were replaced by
   "the internal operations log (not included in this export)".
6. **Copyright line** — no personal name is recorded as rights holder in the
   source material, so `LICENSE` uses "Discovery Flywheel contributors".

## Future exports

Re-run the category greps above against the export tree before committing a
new snapshot; confirm zero hits for categories 1–2, review hits for 3–5,
and append any newly excluded paths to this manifest in the same commit.

## Refresh log

- `fw-2026-12-09-r2` (2026-12-09) — refreshed in place from the private
  repo: NB-1..NB-5 and CD-SDP1 artefacts, harness runners and ledger rows;
  governance §9 (completeness tag) and §10 (margin recording);
  meta-metric spec §6 (culture metrics) with the back-report artefact;
  the Lean watch (`docs/lean-watch.md`, `state/lean-watch.jsonl`); and
  `docs/ledger-exchange.md`, the cross-system comparison spec. No new
  exclusions; the category greps were re-run and are clean.
