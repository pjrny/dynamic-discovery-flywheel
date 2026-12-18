# Checking a public evidence pack

[Field guide](../docs/index.md) · [Manifest](finite-44/manifest.json) · [Context](finite-44/context.json) · [Run receipt](../ledger/research-44-verification.json) · [Validator](../tools/check_public_evidence.py)

This pack checks the consistency of **existing** finite results using Python 3.12 and the standard library. Work from the repository root.

~~~text
python -I -B -S tools/check_public_evidence.py
python -I -B -S tests/test_public_evidence.py
~~~

The checker verifies the pinned files, case coverage, routing counts, finite distributions and report totals. It performs no searches, starts no agents and writes no ledger entries. If Git rewrites line endings, use a clean export with original Git bytes before investigating a hash mismatch. The tests alter copies in memory.

## Example 360 • two-colourings

Choose six labelled vertices. Each of their 20 triples is red or blue. Exclude colourings with a monochromatic four-set. The reported coefficient at position r counts admissible colourings with r red triples. Interchanging red and blue is a bijection, so positions r and 20 − r must agree. Each coefficient is bounded above by the number of ways to choose r triples. The 21 coefficients sum to **118,784**.

Symmetry and the total are necessary checks. They cannot prove that the original enumerator visited every assignment exactly once or settle a general Ramsey question.

## Example 398 • alternating sign matrices

Use order seven, entries in {−1, 0, 1}, alternating nonzero signs and row and column sums of one. The seven rows of the stored profile correspond to the top 1 in columns 1 to 7. The ten entries in each row count matrices by number of negative entries, starting at zero.

Column reversal preserves the number of negative entries. Each zero-negative cell counts 6! = 720 permutation matrices once the top column is fixed. The [reported total](../ledger/research-44/README.md) agrees with the order-seven product check ∏ from j = 0 to 6 of (3j + 1)! / (7 + j)! = **218,348**. This verifies consistency with a known total. The broader refinement question remains open.

## Packaging another result

The current checker is deliberately pinned to one public pack. Treat the following as a contribution contract. No arbitrary plugin or incoming manifest executes here.

| Pack | Include before review |
|---|---|
| Domain | Source edition, identifiers, definitions, variables, units, limits, exclusions, license and input digest |
| Method and evaluator | Revision, control cases with expected values, failure conditions and maximum effort |
| Assumptions | Parent and explicit changes. Keep the same statement and resource bound for a same-context comparison |
| Taxonomy | Namespace, definition, version, parent and supported crosswalk direction |
| Architecture and roles | Inputs each role may see, allowed outputs, isolation, withdrawal and recovery conditions |
| Benchmark | Frozen membership, split rule, metrics, budgets, exclusions and unlock rule |
| Evidence | Run and artifact references, context, dependencies, status, completeness, limitations and corrections |

Give each pack an immutable ID and version with explicit content hashes. Review file rights and allowlist all paths. Never bundle private credentials, prompts, weights, holdouts or personal data. A new release should include a valid example and a negative test per boundary. Keep historical records immutable. Publish a correction with its predecessor reference if necessary.

Keep the pilot of 100, shared core of 128, union of 191 and original 600 separate. A partially dispatched subset cannot satisfy a frozen cohort contract. Intake references need provenance, rights, eligibility and deduplication checks before they could become a new cohort.
