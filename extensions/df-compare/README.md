# Offline comparison of two closed arms

This version uses the schema **sealed-comparison/0.2.0**. It checks one signed integer endpoint on a registered roster of exactly 600 cases. It reports agreement, errors, missingness and group dependence. It has no worker, model, publication, grade, promotion or admission mechanism. The procedures below test a generated four-unit work contract. A different endpoint or unit of work needs its own reviewed contract.

## Reproduce the generated examples

Extract the whole toolkit, preserving the sibling df-lab directory. Use CPython 3.12. From extensions/df-compare run the following commands.

~~~
python -I -B test_closed.py
python -I -B meter_tests.py
python -I -B test_custody.py
~~~

The complete example has 600 pairs in 300 groups. Three pairs differ. Both arms miss the expected value twice, including one identical wrong answer. The partial example has eleven operational holds and one missing target. It opens 588 triples. With every slot held it opens zero. All answers and trust objects in these examples are synthetic. Never use the fixture trust creators for real registration.

## What a custodian must bind

1. Before work, independently record the ordered roster, plan, compatibility decisions, identities, exposure log, control suite, limits, exact measurement and any salted reference commitments. Keep salts secret and unique. Record the registration and trust digest outside the result directory. A baseline without a precommitted reference stays missing for this comparison.
2. Maintain separate arm, lineage, run and verifier identities. Use isolated workers without shared outcomes, hints, caches or result-derived retries. Register only one factor at a time. The checker supports matched conditions, a model change or an architecture change. Protect these working records outside blind payloads.
3. Collect both closed manifests and their independently attested controls. Settle all processes. Record the seal over both roots, registration and checks independently of the arm files. Collect the [independent meter evidence](meter.md). Preserve stopped attempts. The meter contract requires four contiguous units with one solver lane and complete measurements.
4. A separate authority must check the release scope, scientific premises, executable scripts, evidence, isolation, metering and controls. Its current grant covers the exact registration, trust, work set, closure, checks and meter root. The purpose is post-close comparison only. Record its digest independently and maintain the current digest outside the worker-owned directory. Revoke or supersede the head when the grant, verifier, method or scope changes.

Authority and provenance are external dependencies. Matching hashes cannot establish that a role is independent or that an unknown opaque digest has a valid scientific definition. Common unresolved placeholders are rejected. The trusted authority remains responsible for the underlying bytes and chain of decisions.

## Read-only file interface

The coordinator supplies these arguments in order.

~~~
python -I -B compare_offline.py BUNDLE TRUST_DIGEST CLOSURE_SEAL GRANT_DIGEST CURRENT_HEAD_FILE
~~~

The bundle contains plan.json, trust.json, manifests.json, checks.json, anchor.json, meter.json and grant.json. The separate current head file contains the 64 lowercase hexadecimal characters of the current grant digest and an optional final LF. The caller must obtain that file and the three expected digests from trusted custody. Review exact request and scope fields in custody.py. Canonical pins use UTF-8 JSON with sorted keys, compact separators and no trailing newline. Only integer numbers are supported. The reader rejects duplicate fields, symbolic final paths, hard-linked evidence files and missing authority.

Store only eligible triples under zero-based slot names such as slot-0011.json. Each triple has the three keys reference, candidate and expected. Each value contains case, salt and value. The first two fields are opaque digest strings. The measured value is a signed integer within the contract limit. Both checks and a precommitted target must exist before reading this file. An unmatched slot needs no file. Bulk files have no effect. See test_custody.py for a generated one-pair example with all other slots held.

The library requires a read_head callback returning the externally maintained digest and a read_case callback scoped to one eligible index. The reader checks the head before and after each read and before returning a report. A changed head or altered evidence suppresses the report. The reference file adapter assumes locally trusted immutable files, honest callbacks and an independent, current authority source. It cannot itself prove freshness against rollback, detect a change reversed between reads or undo a value already read. A live custodian would need durable monotonic state and atomic read authorization. Do not expose this directory to a blind worker.

A rejected file invocation returns only a held status and exits with code 2. Report completeness requires all 600 comparisons. A partial descriptive report permits no scientific ranking or automatic change.
