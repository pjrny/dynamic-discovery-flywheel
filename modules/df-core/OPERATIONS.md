# Operating boundaries

[Quick start](README.md) · [Context and mapping rules](../../compatibility/README.md) · [Native exchange](../../docs/ledger-exchange.md) · [Run ledger](../../ledger/recording.md)

## A durable review ticket

Use `node ddf.mjs init /path/outside/repo/example.review.sqlite` once in a private working directory. Initialization requires a new file. Keep the SQLite database and its sidecars private. Store the returned head separately and supply that value as `anchor` for the next command. Use `node ddf.mjs status FILE` to read current counts without creating a new journal. The [process test](integration.mjs) demonstrates each call and the stale-writer failure.

1. A trusted request owner checks source access, eligibility, evidence, controls and the current policy. The structural matchmaker supplies an open, zero-history request. The deterministic gate checks the exact field set and the original policy binding. An opaque evidence digest cannot prove the evidence itself.
2. `issue` records a unique evidence, relation and intent. `lease` checks the latest request, clock and remaining lease window. Only the returned `result.packet` may cross to the broker. It carries a fresh handle, one action and one relation. Keep the database, ticket address, lease and source commitments at the coordinator. Even structure can identify a rare case. Inspect disclosure risk before any transfer.
3. `ack` records receipt only. `withdraw` invalidates a request even after acknowledgement. Expired leases cannot be reclaimed automatically. A withdrawn or ambiguous case needs separate disposition. The ledger preserves the earlier events. There is no automatic dispatch or downstream scientific write to undo.
4. A SQLite immediate transaction serializes each operation. The chain is checked before a write, and a stale supplied anchor fails inside the transaction. Timestamps and lease durations use milliseconds. Preserve the most recent external head to detect rollback. Hashes detect drift against a trusted anchor. They do not authenticate people or protect against a compromised host.

## Independent and cooperating work

A host must check the witness and attest a still-current source receipt before submitting `adjust`. The coordinator accepts a checked cooperative hint for adjacent work, at most once per pending plan. Scope, target endpoints, method, profile and depth remain fixed. Only width can change within half to twice the prior width, bounded by pending work. A revoked source invalidates the downstream proposal. The host must check this at review time. No proposal is executable here.

In independent mode keep inputs, result roots and runtime identities separate until the predeclared unlock. The 100 pilot, 128 comparison, 191 exchange and 600 roster are separate contracts. Supply the exact approved membership digest instead of deriving it from returned rows. Only the sorted unique list of original IDs belongs to the full roster. The [earlier custody fixtures](../../extensions/df-compare/README.md) exercise the stronger closure protocol. Independent exposure attestations must come from the actual host.

A reviewed study needs both a verified measurement and prospective design with passing controls, eligible pairs, an exposure assessment and permission to inspect. A legacy quality token cannot stand in for design. A technical receipt, synthetic assertion or matching label is never proof of independent discovery.

## Version maintenance

The original edition is `ea91f118396c79199bc4e954ff6f593dbc3d37f8`. Its nine input digests are in `original.json`. `native.public.review` and `native.public.to.exchange` have separate version names. Read `node ddf.mjs registry` for their joint digest, rationale, direction and source paths. The current crosswalk proposes no automatic substitutions. Keep mapping revisions append-only and recheck each host after a schema change.

For a new evaluator, register the input scope, implementation, checks, units, failure cases, limits, rights, dependencies and resource receipts. Preserve the nine required native fields and optional run count. Keep version and evidence sidecars separate. Missing measurements, failed controls, stopped work and a measured flat result have different meanings.

