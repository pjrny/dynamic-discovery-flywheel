# Review an ordered family of examples

This optional module checks whether the **first ten eligible observations** all satisfy a declared predicate. The reviewer uses the order fixed before results arrive. A late delivery cannot remove an earlier exception or promote a later success into the first ten.

## Run the checks

Use CPython 3.12. From the extracted `df-order` folder, run the following command.

~~~text
python -I -B -S test_guard.py
~~~

A successful run prints a single JSON object and writes no files. Look for `kind` equal to `generated`, at least 136 passed checks, zero admissions and a null scientific grade. The tests include a 600-slot example, altered registrations, repeated evidence, a failed control and withdrawals. All examples are synthetic.

With a clean sibling `df-lab` folder the module verifies the relevant file hashes and imports its framework and taxonomy helpers. A missing or modified dependency in that folder stops the check. If the folder is entirely absent, the module uses the same helper definitions embedded from the pinned public source. The `source` field distinguishes the two modes. Verify the distribution against a trusted archive digest or source revision before running it.

## Read the review

- `prepare(plan, prior)` checks a precommitted sequence of 30 to 600 distinct cases, statements and evidence units. The order, rule, cycle, software, release and shared work settings are part of the commitment.
- `review(plan, prior, rows, head)` requires a complete snapshot. It validates the full sequence, including records after the first ten. Missing slots, reused evidence, stale controls, withdrawals and unresolved stops raise `ValueError`. An unscored slot needs disposition evidence and remains outside the count.
- An ordinary predicate can include sampled observations. A completeness predicate can use only `bound` or `sieve`. SIM always stays sampled. Its completeness review therefore has no eligible observations.
- `inconsistent` means a violation occurred within the prefix. `insufficient` means fewer than ten eligible observations with no prefix violation. `later_exception` preserves a subsequent violation after a clean prefix. `review_only` records a clean prefix without later exceptions.

The examples supply their own toy commitments. Actual provenance, control validation, independent custody of both digests, ordering before observation and evidence independence require separate checks. Keep selection digests with their authorized reviewer because small groups can reveal membership. No outcome authorizes dispatch, reduced checks, scoring or promotion.

## Version boundary

The package `df-order/0.1.0` uses review schema `ordered-review/1` and manifest schema `order-manifest/1`. Its code digest is separate from the seven-part synthetic release binding. The JSON summary includes the architecture, framework, governance, rubric, taxonomy, registry and crosswalk identifiers. The family rule also pins `docs/cluster-map.md` at public commit `ea91f118396c79199bc4e954ff6f593dbc3d37f8` of `pjrny/dynamic-discovery-flywheel`. Line 54 fixes the SIM restriction. The source file can be audited at that revision. The checks need no repository, original observations, services or model.
