# Compare archived Flywheel runs without changing a ledger

Use Python 3.11+ with its standard library from this directory. Run `python -I -B -S test_review.py` to check the examples. No provider, package install or model is required.

[review.py](review.py) adds diagnostics beside the [original exchange](../../docs/ledger-exchange.md). The nine columns remain intact. Only `run_count` is optional. Supply typed dictionaries after checking column names and parsing numbers. Preserve native rows separately. Never parse an empty grade as zero.

## Three separate checks

1. **Check the transfer.** Give `cell_diff` two aligned rectangles, the original CSV strings and the observed raw spreadsheet cell values. It returns one-based coordinates and a change type. A date serial, a numeric conversion of an ID or a different prior goes to review. Restore from the original strings. Formatting a converted value as text cannot restore its original spelling.
2. **Reconcile one run.** Call `reconcile(roster, returns, exclusions)` on one frozen cohort. Duplicated returns count once. Conflicting retries remain unresolved. The count of returned records includes desk decisions. A grade count describes the supplied values only. An unknown completeness label is never coerced to a certified bound. A control failure belongs outside scored results.
3. **Check comparison context.** Keep the sidecar commitments in `PINS` outside the exchange. For each pair compare exact, independently verified SHA-256 digests of the two contexts. Preserve method, evaluator, budget, controls, scope, stage, measure, premises, registry, governance, rubric, framework and complete roster bytes independently. Store the registry namespace with its identifier in the committed object. Numbers and labels alone are insufficient. A different treatment requires a separate preregistered contrast. It cannot pass a same-context join.

`review_pair` summarizes evidence that a trusted coordinator has already checked. It cannot authenticate an attestation or prove that a script actually ran. Never use a sender's flags for this purpose. Even a fully populated result leads only to review. Perform these checks inside the permitted disclosure boundary. Never inspect protected results before a valid unlock.

## How to read older results

Use the [historical family view](../df-workbook/README.md) for baseline coverage. The [release history](../../docs/build-history.md) separates a run from the software that reads it. Agreement depends on the denominator. Label comparisons across all returns, a preselected evaluator family and the subset with actual grades separately. Include non-blind counts and abstentions. A repeated export or a shared-model variant contributes no new independent witness.
