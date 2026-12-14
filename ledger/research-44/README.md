# Flywheel research ledger, 14 December 2026

[All 600 routing decisions](cases.csv) · [Metrics](metrics.json) · [Finite profiles](finite.json) · [Catalogue](../../pool/pool.jsonl) · [Evaluator families](../../pool/clusters.jsonl)

## Three software versions

Each adapter routed 600 cases, checked the references on 422 archived readings across 416 IDs and performed two new finite computations. All literal report paths existed. This does not verify the reports' scientific claims. The 598 other cases received routing and evidence review only. No old job was retried. No new grade was assigned.

| Track | Routing method | Family matches | Brier score | Log loss |
|---|---|---:|---:|---:|
| Joint | Nine nearest text neighbours | 417 / 600 | 0.461907 | 1.046853 |
| Portable | Multinomial naive Bayes | 439 / 600 | 0.409199 | 1.307219 |
| Solo | Weighted class centroids | 377 / 600 | 0.796024 | 1.942637 |

Portable matched the most recorded families and had the lowest Brier score. Joint had the lowest log loss. All three chose the same family on 342 cases. On 92 cases all three differed from the original family. Those labels merit review. These figures measure retrospective routing, not model skill or success at solving conjectures.

The reference was the public pool at ea91f118396c79199bc4e954ff6f593dbc3d37f8. Five folds grouped by normalized title kept each query label out of training for that fold. The features were words from the title and sweep plan, excluding family codes. The sweep wording may itself suggest a family. Scores use the original labels, which may be wrong. Each match column uses 1 for agreement and 0 for disagreement. Lower probability losses are better.

## Finite results

The [two flagged entries](../../artifacts/quick-sweep-desk.md) had no prior native readings. Three implementations agreed coefficient by coefficient on the new sizes.

* **360** had 118,784 labelled two-colourings of the triples of six vertices with no monochromatic four-set. The array starts at zero red triples. Exchanging colours reverses the array.
* **398** had 218,348 alternating sign matrices of order seven. The outer array follows the top 1 from column one to seven. Each inner array begins at zero negative entries. The total passed the product-formula check. Each column has 720 permutation matrices.

These checks address limited sizes. They do not resolve Ramsey growth or identify an unproved refinement. The tracks share public source material and a checking protocol. This was a software comparison, with no blinded AI ranking.

## Separate cloud pilot

Solo verified three different targets using two exact methods per problem. On five vertices the count with exactly four red triples was 130. For alternating sign matrices with top 1 in column three, the order-five count with one negative entry was 64 and the order-six count with two negatives was 754. All three free-provider predictions missed. Each closed once. No raw answer, private input or scientific score is included.

The earlier [synthetic queue](../cloud-open-runs/README.md) stopped after 48 jobs. Its launch, 28 passes and 20 holds stay separate. The remaining 13,920 synthetic exercises are inactive. The original 600 membership is unchanged. A separate register of 600 [Left to Solve](https://lefttosolve.com/research) candidate references has not entered the comparison.
