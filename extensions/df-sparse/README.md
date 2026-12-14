# Keep every case in a partially runnable cohort

Use CPython 3.12 from the kit root. The self-test uses generated software records only.

~~~text
python -I -B -S extensions/flywheel.py sparse
~~~

The new contract is offline-cohort-600/2. It keeps 600 ordered positions and allows any number to be ineligible at registration. It uses the existing df-lab release and work coordinates. Keep the previous df-compare module for offline-cohort-600/1. Do not translate completed receipts into a newer study.

## Audit an intake

Keep all private inputs, authority files and outputs outside the distribution. An inventory uses compact UTF-8 JSON, sorted keys, with no trailing newline. Supply a SHA-256 from a separately controlled source.

~~~text
python -I -B -S extensions/df-sparse/review.py inventory INVENTORY_FILE EXPECTED_DIGEST
python -I -B -S extensions/df-sparse/review.py empty INVENTORY_FILE EXPECTED_DIGEST
~~~

* [Enrollment](enrollment.py) checks ordered membership and the allocation. Each excluded row carries an opaque case, paired source and receipt commitment, plus one allowed reason. Each active row requires the exact source and evidence unit, group, dependency, statement, input commitment, coverage length, paired work binding and committed reference. Never send this coordinator inventory to a blind worker.
* Inventory mode validates these commitments and returns the enrolled indices. It grants no work. Empty mode accepts only zero enrollments, closes the administrative record without inventing worker identities or budgets and never accesses a result.
* Each active position needs a further registered plan, tested compatibility, known scientific inputs, exposure records and controls. Only an exact match or one declared difference in architecture or model is supported. A shared observation can cross statements. Assign one group for all known dependencies. Reliable identity and semantic review must be provided separately.

## Review a sealed integer endpoint

A trusted local coordinator can use the comparison reader only with independently authenticated data and an external, pre-existing, one-use authority. The program has no authority creation command. The [examples](examples.py) and [tests](test_enrollment.py) define generated records and simulated trust for software checks. Never use their grants, salts, identities or data for research.

~~~text
python -I -B -S extensions/df-sparse/review.py compare BUNDLE_DIRECTORY AUTHORITY_DATABASE
~~~

The folder holds canonical snapshot.json and individual slot-0000.json through slot-0599.json files for checked pairs only. The [reader](review.py) defines the exact bound roots and evidence fields. Authenticate the authority separately, including current approval and the allowed endpoint. Its SQLite authority table holds one stamp, state and report digest. Reserve before reading and change the state to spent only after successful validation. An interrupted review stays reserved. Concurrent writers must respect the SQLite lock. Local storage alone cannot prevent rollback or an operator replacing all trust roots.

The [comparison](closed.py), [control requirements](custody.py) and [meter](meter.py) check both arm closures before any slot opens. A hold has only an exclusion commitment in the plans, manifests and meter. The check log is null there. Active jobs account for all tries, elapsed, CPU and solver milliseconds, zero external spend, checked half-open intervals, cooldowns, arm limits and shared limits. Each checked result must cover exactly the declared number of units. A delivery of unknown status cannot be retried. A stop does not count as a mathematical negative.

Only matching signed-integer endpoints are implemented. Values stay in the reader. A descriptive comparison separates output agreement from correctness, includes both-wrong examples, reports dependence groups, and cannot issue a score, inference or promotion. A result for every enrolled pair still leaves the cohort incomplete when any position was excluded. A model, dispatch service, durable scheduling reservations, authority verification and scientific reference steward are outside this reader.
