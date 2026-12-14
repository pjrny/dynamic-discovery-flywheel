# Original Flywheel learning report

Use this offline tool with a local copy of the public framework at commit `ea91f118396c79199bc4e954ff6f593dbc3d37f8`. The tool requires Python 3.12 and its standard library. It checks the hashes of 58 data, rule and source files before computing anything. A checkout with Windows line endings is accepted if the LF-normalized bytes match. The archived programs are treated as data. No model or network is involved.

## Run it

From the root of a matching repository with this extension installed, run

```text
python -I -B extensions/df-learning/history.py check .
python -I -B extensions/df-learning/history.py summary .
python -I -B extensions/df-learning/history.py cases .
```

For a separate snapshot replace the last argument with the path to its root. A missing or changed input produces a hold and exit code 2. All output goes to standard output. No files are modified. Keep any saved output outside the input tree.

| View | What it contains |
|---|---|
| summary | Historical calibration, completeness, operational checks, uncertainty and limitations |
| cases | All 600 IDs, harvest identity, historical belief, original verdict, evidence availability and sensitivity |
| observations | The 422 recorded gate events in original order with links back to their evidence |
| forecasts | 349 retrospective comparisons with exact fractions for predictions and losses |
| gates | The 76 posture ledger records, including three incumbent records outside the pool |
| queue | The original 328 construction rows, without any priority changes |
| slices | The 21 recorded groups and six separate illustrative harvest groups |
| omissions | Six documented duplicate exclusions with their retained IDs |
| toml | A readable copy of the belief table with one invalid key quoted |
| check | Validation tests, including changed inputs, missing predictions and later-label independence |

## Interpreting the data

The original state updater puts the 300 plain numeric IDs in one shared group named `?`. The TOML projection quotes that key and preserves every value. A separate sensitivity calculation uses six groups of 50 from pool/README.md. Every member is checked against its source content after removing only the temporary ID. No correspondence to an earlier group is inferred from a similar name. The alternative changes no priority or official value. The queue flag swept records the presence of an event. It does not establish that an evaluator ran.

The prior metric follows docs/meta-metric-spec.md section 1. It measures the squared difference between a prior and a recorded deliverable grade. Its retrospective reference uses that period's own mean. A period with constant outcomes has undefined skill. The diagnostic in forecasts uses a different reference available from earlier records. It compares the original tier and difficulty estimate with the mean grade of the first 67 pool gates and one additive shift of the original estimate. The shift is the first period's mean grade minus mean prior, clipped at prediction time to keep the estimate inside the unit interval.

This is an exposed historical comparison. It has no prospective holdout. The later 349 events are disjoint by ID from the first 67. They can share evaluators. The six subsequent G1 rows repeat selected cases and stay outside this comparison. Seven Quick Sweep rows had a missing run or a statement mismatch. The primary archive view preserves their recorded grades. A second view excludes those seven. Neither view allocates predictor credit or blame. The 27 NB fragment rows are separate.

## Results and limits

The original and shifted estimates have mean squared errors of 0.03637 and 0.03559 on the 349 rows. The average fell while 201 individual errors rose and 148 fell. Average error increased on the second harvest. The period-mean reference still has lower error than the adjusted estimate. The result justifies checking transfer before any change. It provides no evidence of improved discovery, no model ranking and no permission to change queue weights.

Grade expectation and discovery probability are different quantities. The pool contains 415 FLAT readings and no recorded NON-FLAT readings. The other seven readings are not usable observations of direction. There is no separate discovery forecast or variance from which to measure its skill. No classification, reward, posterior, operating ledger or score is updated.

The original archive's CD-SDP1 uses numerical value bands for its target flags. Those six rows are separate from posture checks based on grade bands. Cost observations are class-S bookkeeping rows. Their count does not measure worker time or independent computational effort.
