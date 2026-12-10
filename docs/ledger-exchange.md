# Ledger Exchange Spec — comparing two independent runs of this framework

Two operators can run this framework independently — different people,
different models, different platforms — over the same pool. This spec fixes
how their per-entry result rows are exchanged so the two ledgers can be
compared mechanically, without either side having to trust the other's
prose. It exists so that *agreement* between independent runs means
something, and *disagreement* is easy to find.

## Exchange format

One row per (pool entry, run), as CSV or JSONL, with exactly these columns:

| Column | Content |
|---|---|
| `pool_id` | The entry's id in `pool/pool.jsonl`. Statement text is pinned by the pool file: rows are comparable only when both sides ran the identical pool file. |
| `verdict` | The framework verdict vocabulary: `CONTINUE`, `PARK`, `RETIRED`, `DESK`, `PRIOR`. |
| `q` | Deliverable grade: one of `0`, `0.25`, `0.5`, `0.8`, `1.0`. |
| `completeness_tag` | `bound`, `sieve`, `sampled`, or `n/a` — what kind of negative the result is (governance §9). |
| `margin_statistic` | The recorded statistic value, where the evaluator is statistic-bearing; empty for exact-match evaluators (§10). |
| `margin_threshold` | The threshold `margin_statistic` was compared against; empty exactly when `margin_statistic` is empty. |
| `evaluator_family` | The cluster family that produced the row (`ENUM`, `SIEVE`, `OPT`, `ALG`, `SIM`, `SDP`, `DP`, `GRAPHON`, `QEC`, `TDA`, `OTHER`, `DESK`). |
| `framework_version` | The version string of the framework edition that produced the row, as recorded in `EXPORT-MANIFEST.md` (e.g. `fw-2026-12-09-r2`). |
| `artefact_ref` | Path or URL of the artefact reporting the run behind this row. |
| `run_count` | *(optional)* Number of evaluator runs behind the row. |

**Cost is never exchanged.** Different platforms price compute in
incomparable credit economies; a spend figure from one side carries no
information for the other. `run_count` is the only effort measure that
crosses systems.

## Verification rule

A row is **comparable** only if it is backed by both:

1. an artefact (`artefact_ref`) reporting the run, and
2. a runnable script that produced its numbers.

A row missing either is marked **UNVERIFIED** and is excluded from all
agreement statistics. Either side may demand the workings behind any row;
an unverifiable row is not argued with, it is set aside.

## Blindness rule

Each side completes **and commits** its first pass over the shared core —
the 125 `CONTINUE` entries plus the Tier A incumbents — before reading the
other side's rows for those entries. Rows produced after exposure to the
other ledger must be flagged `non-blind`.

The rule covers **parameter-change proposals** too: a proposal drafted
after reading the other side's ledger or metrics is not independent
evidence and must be flagged as such. Convergent proposals only count when
they were reached blind.

## Disagreement protocol

Rows where `verdict` or `q` differ between sides for the same `pool_id`
are flagged **DISAGREEMENT** and queued for joint review. Neither side
edits its row to match the other. A row changes only through a re-run
under the framework's own rules, recorded as a new row; the disagreement
record stays.

## Version rule

Agreement statistics are computed only between rows of the same
`framework_version`. Cross-version comparisons are permitted but must be
flagged **CROSS-VERSION** and reported separately: a framework that has
changed its gates, tags, or metrics is a different instrument, and its rows
are not silently pooled with the older instrument's.
