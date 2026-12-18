# Independent Python rebuild

The local Python design separates evidence records, operational events and review decisions. This guide maps its interfaces to the original Flywheel and the public software controls. It covers a single-process Python package using SQLite. A separately proposed eight-service system has a different database design.

This is an interface review from source inspection. The public [record fixture](../../../modules/df-workbook/records.mjs) and [tests](../../../modules/df-workbook/tests/records.test.mjs) cover a selected synthetic record interchange. They do not execute the independent package, migrate a database, release an experiment or certify a solver.

A local control exercised the original schema, hashing, SQLite and ledger modules in a disposable database. It wrote two generated records, reopened the database, checked an idempotent retry and rejected a conflicting key. Changing the run contract could preserve the ID. A retry with a changed partition could also return the earlier entry. The public reader therefore checks the full record, partition, contract and event chain. The [generated pair](../../../modules/df-workbook/fixtures/record-pair.json) lets readers test that boundary without the Python package.

## Start with the comparison contract

| Question | Python boundary | Public comparison point |
|---|---|---|
| Are these the same inputs? | The importer checks the problem, family and historical disposition sets. The cohort builder derives separate ordered memberships. | [Original file manifest](../../../modules/df-core/original.json) and [domain verifier](../../../modules/df-domain/README.md). Compare the actual file digests, row identities and selection rules. |
| Which policy ran? | The scheduler controls queue order, worker count, canaries, grouping, retries, timeouts and checkpoint cadence. | [Fixed and adaptive policies](../../../modules/df-variants/README.md). A fixed run requires the frozen plan. An adaptive claim requires receipts for each permitted change and its effect. The presence of a scheduler establishes neither. |
| Was a premise changed? | A method or variation card records a proposal and its relation to earlier work. | [Conditional fork checks](../../../modules/df-variants/adapters/FORKS.md). Preserve the parent profile, method and exact premise difference. Compare a changed premise separately. |
| Who could see the evidence? | The role registry binds a packet digest to a fresh context and checks the actor, arm and operation. The exposure register tracks dependencies and observations. | [Session controls](../../../modules/df-session/README.md) and [role gateway](../../../modules/df-gateway/README.md). An opaque handle cannot prove that an actor was previously unexposed. |
| What is safe to report? | The exporter builds an allowlisted view. Private provenance, review history and instrument readings stay separate. | [Operational counters and native contributions](../../../modules/df-overlays/EXCHANGE.md). Retain the evidence class and check release rights before making any disclosure. |

Keep the 600-entry roster, the 191-entry native cohort and the 128-entry comparison contract distinct. The 100-entry pilot plus its 28-entry complement covers the comparison membership. Reconstructing these sets measures selection consistency only. A verified import creates no new observation.

Placement, transport and cadence are independent of policy. For example, a manual local test using files provides no evidence that the same procedure ran on a schedule or through a model service.

## Follow one record

1. **Register.** Freeze the run contract and the information available at prediction time. Keep the source revision, framework, governance, registry, assumptions, method, evaluator, controls and budget separately resolvable. A framework label alone cannot recover them.
2. **Prepare.** The blind reviewer receives typed structure and opaque references. A subject reviewer retains the original source and transformations. Each gets a fresh authorized context. Keep private dictionaries, prior scores and other arms' results away from blind participants.
3. **Attempt.** The runner binds one command to an immutable request. The computation key depends on contract, information set, packet and model identity. Matching completed work can supply a later package without a fresh observation. Retrying a command with changed inputs is a conflict.
4. **Validate.** Adapter output includes an artifact, script, telemetry and known-answer checks. The inspected runner accepts a synthetic artifact identifying the packet, opaque item and model, with scientific validation explicitly false. It also checks the control digests and telemetry health. A timeout, crash, missing control or failed check provides no scientific grade.
5. **Review.** The requester, proposer, executor, evidence reviewer, blind reviewer and adjudicator have distinct identities. The review gates preserve evidence and decisions separately. Operational health can constrain scheduling. Scores, belief updates and foreign outcomes cannot drive this channel.
6. **Close.** Require commitments from the chosen arms before unsealing. Missing exposure history, shared sources or unknown independence preclude a claim of independent blind agreement. Reuse and cooperative feedback create dependencies that remain visible after closure.

## Record bytes and storage

The `df-record/v1` envelope groups the following fields.

| Purpose | Fields |
|---|---|
| Identity and time | `schema_version`, `record_type`, `record_id`, `occurred_at` |
| Context | `framework_version`, `run_contract_digest`, `information_set_root`, `evidence_class` |
| Lineage | `parent_ids`, `artifact_refs`, `supersedes` |
| Content | `payload`, `record_hash` |

Compute the SHA-256 digest over the compact, key-sorted UTF-8 JSON body with `record_hash` omitted. Include `supersedes` as null for an original record. Preserve array order. The Python format emits Unicode directly, rejects nonfinite numbers and adds no trailing newline. An automatically derived record ID uses fewer fields than the full hash. Two different contracts can therefore yield the same short ID. Compare full digests and their context.

Do not generalize a matching example to arbitrary JSON. Python string ordering and number formatting can differ from the [controller encoding](../../../modules/df-session/ENCODING.md). In particular, key ordering for supplementary Unicode characters and representations of integral floats require explicit tests before exchanging such values.

| SQLite table | Responsibility | Check on recovery |
|---|---|---|
| `schema_version` | Schema version and application time | Check the expected schema before replay. |
| `canonical_records` | Sequenced records with unique identities, hashes and request keys | Recompute each record hash and verify the indexed ID. Corrections point to an existing predecessor. |
| `outbox` | One event per appended record, chained across partitions | Check sequence continuity, record linkage and the previous and current event digests. |
| `consumer_offsets` | Last committed event per consumer and partition | Resume after the recorded offset. Keep each consumer's checkpoints separate. |

A write begins an immediate transaction with foreign keys, write-ahead logging and full synchronization. The ledger writes the record and event together. Update and delete triggers protect those two tables. A matching request key and record hash return the earlier event. A changed hash conflicts. Check the intended partition and event type before replay because they belong to the event and are outside the record hash.

The event digest covers the prior event hash, record hash, partition and event type. The chain starts with 64 zero digits. A consumer can commit its database work and offset together. External actions require their own idempotency and authorization. Artifacts live outside the database under content digests, so a valid chain alone cannot establish their availability or correctness.

## What remains to establish

A full interoperability test would require a verified release of the independent package, matched fixtures for both implementations, a recoverable database and artifact snapshot, and evidence for malformed input, failed controls, interrupted transactions and retries. A scientific comparison additionally requires frozen matched cases, independent custody and a valid release decision under the [native governance rules](../../governance-v2-enacted.md). No architecture label, test result or database import can substitute for those conditions.

[Architecture options](../README.md) · [Original review controller](../../../modules/df-core/README.md) · [Governance checks](../../../modules/df-governance/README.md)
