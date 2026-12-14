# Flywheel Results

This index links to public run records. It is separate from the original results ledger and is not a live submission endpoint.

| Run | Coverage | What it supports |
| --- | --- | --- |
| [Original Quick Sweep](../artifacts/quick-sweep-600-report.md) | 600-entry pool; 416 entries scored at G0, as reported | Baseline triage and evaluator readings. The report records no non-FLAT readings or PEAKING flags. |
| Private AI | 600 cases tracked: 273 unscored technical returns and 327 held or unfinished. | No qualifying independent comparisons. |

[Download the run index (CSV)](runs.csv)

- [Original results ledger](../pool/results.jsonl): scored pool readings.
- [Quick Sweep files](../pool/qs-results/): verdicts, readings and costs split by evaluator family.
- [Published state ledgers](../state/): signals, gate records and costs.
- [Ledger Exchange Spec](../docs/ledger-exchange.md): the per-entry exchange format.

## Adding a run

1. Export a per-entry CSV or JSONL using the Ledger Exchange Spec. Preserve original results and evidence references. Append corrections instead of rewriting history.
2. Index each run once. Record the design track, actual runner, cohort, framework, governance and registry. Link the method and axiom profile where known; leave unknowns empty. A comparable row needs an artifact and runnable evaluator.
3. Label evidence as historical, informed replay, synthetic, or independent. Match cases, statements, scopes, controls and measurements. For a controlled comparison, state the intended difference. Keep cross-version comparisons separate.
4. Apply the [Export Manifest](../EXPORT-MANIFEST.md) to the exact proposed files before publishing. Keep private notes, source paths, credentials, holdouts, sealed results and unapproved material out of the public repo. Preserve flat, held and unverified outcomes without treating them as scores or confirmed findings.

A missing result is not a score of zero. This index does not change the canonical ledger or how results are scored.
