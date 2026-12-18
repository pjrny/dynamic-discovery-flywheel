# What the runs establish

[Field guide](../docs/index.md) · [Download the earlier public index](runs.csv) · [Native ledger](../pool/results.jsonl) · [Research 44](../ledger/research-44/README.md) · [Cloud reports](../ledger/cloud-open-runs/README.md)

The same problem can have a triage label, several readings, a software route and a later bounded check. Count each unit separately. The downloadable index preserves the two rows of the [earlier public index](https://github.com/pjrny/dynamic-discovery-flywheel/tree/0bd52996c849999a817e7643c66f7f6d0b08dd9e/results). Its file references start at the repository root.

## Did an evaluator actually run?

The original 600 IDs have 416 first-stage records and six follow-ups on existing IDs. The remaining 184 IDs lack a native reading. A row in the ledger alone cannot establish execution. Join [events](../reports/fw-2026-12-09-r2/events.tsv) to [execution evidence](../reports/evidence-fw-2026-12-09-r2/references.tsv) on snapshot, entry ID and event line.

| Evidence for the 422 records | Count | How to use it |
|---|---:|---|
| Saved output linked | 79 | Inspect the object. Shared results, partial runs and controls occur here. |
| Report only | 281 | Preserve the report. Individual measured output remains unverified. |
| Unexecuted | 54 | Exclude from measurements. Historical labels include 48 FLAT and six NOT-RUN. |
| Scoping | 7 | No measurement attached. |
| Statement mismatch | 1 | Entry 328 has a recorded correction. Exclude it from target comparisons. |

**Weight discrepancy.** The [design](../docs/phase2-design.md) specifies a G1 weight of 5. All six G1 follow-ups in this snapshot record 2. Keep the recorded weights when reconstructing the archive. The difference needs a run-specific explanation before comparing calibration under one common rubric. No retroactive change is made here.

The older public operational summary records 273 unscored returns and 327 held or unfinished cases. These overlap the original population. The aggregate supplies no independent scientific comparison.

## How did routing differ?

[Research 44](../ledger/research-44/cases.csv) contains 600 rows, each with three retrospective predictions. The reference is the recorded evaluator family. Lower losses are better.

| Adapter | Family matches | Brier | Log loss |
|---|---:|---:|---:|
| Joint | 417 / 600 | 0.461907 | 1.046853 |
| Portable | 439 / 600 | 0.409199 | 1.307219 |
| Solo | 377 / 600 | 0.796024 | 1.942637 |

Portable led on agreement and Brier score. Joint had the lowest log loss. All three missed the recorded label on 92 cases. Prior labels can be wrong and sweep wording can reveal a family. The checker recomputes label agreement. Losses come from [reported metrics](../ledger/research-44/metrics.json) because row-level probabilities are absent.

Only [360 and 398](../packs/README.md) received new finite computations per adapter. The other 598 received routing and evidence review. These shared inputs and retrospective predictions cannot rank independent language models or justify a scientific promotion.

## How much cloud work closed?

The synthetic queue closed **48** of 13,968 exercises. There were 28 passes, 20 holds and 13,920 inactive exercises. The [first closed day](../ledger/cloud-open-runs/2026-12-14.json) includes launch activity. The next three recorded days through December 17 have zero completions. Treat missing days as unknown. Count the reporting mirror once.

The separate [Solo pilot](../ledger/research-44/README.md) missed three bounded predictions. Keep those misses out of the synthetic denominator. The additional 600 candidate references did not enter the original roster. No quantity on this page authorizes a retry or changes a grade.
