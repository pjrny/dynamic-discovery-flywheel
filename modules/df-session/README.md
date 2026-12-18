# Offline review sessions · 1.0.0

A coordinator can now accept a structured claim, inspect control receipts, send a different packet to each reviewer and collect one falsifiable proposal. The coordinator must authenticate the participants, verify the control evidence and protect the host. This module performs no inference, execution, network calls or scientific ledger writes.

## Try a complete session

From the repository root use Node 24.19 and Python 3.11+ on PATH, or set DDF_PYTHON to a trusted interpreter. No npm installation is required.

~~~sh
node modules/df-session/example.mjs
node --test modules/df-session/test-canonical.mjs modules/df-session/test-review.mjs modules/df-session/test-vault.mjs
~~~

The [synthetic example](example.mjs) builds the [original domain](../df-domain/README.md) in temporary storage, uses one invented three-state structure, reopens after every handoff and removes the test directory. Expect 6 events, 4 structural checks, review disposition, null grade and zero jobs. No member of the original roster is evaluated.

## Run through a trusted host

Start with [the example](example.mjs) for exact object shapes. [Review](review.mjs) accepts a new `*.session.sqlite` path, a 32-byte random key, the verified domain directory and a configuration. Keep the key with the host. Use a distinct private directory for each wave. On resume pass null as the configuration and supply the last trusted head as the fifth argument. Preserve every new head separately from the database. A previous valid prefix cannot be distinguished from the latest version without this checkpoint.

1. Set the class to `synthetic` for fixtures or `advisory` for a scoped, pre-cleared manual review. The latter requires an ID in the original domain. The native roster is used only to check membership and desk status. Choose one portable local or portable placement profile with manual or batch cadence. Set the wave digest, selection digest, capacity, six distinct host identities and fixed bridge coefficients. The selection digest comes from the domain module’s preview. Pass prior dependency roots and `sha(["target", id])` values in `blocked`. Duplicates are rejected within a wave. Cross-wave exclusions depend on this register.
2. The curator uses `record(head, actor, "enroll", task)`. Supply original source and revision digests, separate context pins and explicit fidelity and scope decisions. Missing fidelity, unresolved scope, desk items, excluded claims and restricted methods stay held. The host provides a predeclared **control** output digest, never the expected research result. No source prose or filenames belong in this object. The returned case key commits to the full task.
3. Use `packet(head, actor, caseKey)` with the current recipient. Export only the packet through an approved isolated lane. The one-use token and binding digest connect a return to the correct stage. The host calls `record(head, actor, "return", {case:caseKey,token,packet:binding,body})`. Never send the other roles’ data, identifiers, history, whole repository, database or key. Restrict small or identifying structures at the host boundary. No physical isolation or independent worker identity follows from the packet format.
4. Withdraw an item with `record(head, curator, "withdraw", {case:caseKey})`. A withdrawal invalidates subsequent views. It cannot recall old exports. Close the wave with `record(head, curator, "close", {})` only after every record is terminal. The historian may then call `review(head, historian)`. The coordinator can append a closed-wave `resource` receipt with `case`, `request` and `route` digests. No resulting action is executed.

## Evidence and gates

| Stage | Input and consequence |
|---|---|
| Intake | The host decomposes the claim. The controller accepts two typed finite unary transition systems with 3–64 slots and separately perturbed operations. It does not parse documents. |
| Evidence | A trusted checker attests to the predeclared script, ordinary artifact, expected control, observed control and replay. The controller checks their relationships and seven mandatory statuses. A resource ceiling records an incomplete outcome. A freeze suppresses pending work and earlier eligible proposals in this wave. |
| Audit | Test for tautology, vacuity, five exposure categories, missing checks, cycles, contradictions and surviving invariant slots. Unknown exposure holds. A cycle requires separate reingestion. |
| Match | A separate role submits an integer map in the same slot system and an optional inverse. The kernel checks types, survival under perturbation, distinguished endpoints and finite commutation. It requires types, at least three distinct images, normal commutation, a surviving invariant and at least three of the four checks. A supplied inverse must compose correctly both ways. |
| Broker | The role sees the surviving map and structures. It can abstain or propose one depth-one change to one premise or at most two parameters, with distinct falsifier and control digests. |
| Historian | Receives held reasons and proposals only after closure. A candidate is a request for review. No score, statistical significance, theorem or activation is inferred. |

The [checks](checks.mjs) calculate asymmetric complementarity from three need and three capability coordinates and use a distance term proportional to `d exp(−decay d²)` with predeclared weights. This is an experimental finite model. It supplies no general proof of equivalence, lexical anonymity or external validity. The separate exact rational splitter uses one third before progress and half of progress thereafter with a 1/40 snapping tolerance. It never changes a schedule itself.

## Process boundary

[ddf.mjs](ddf.mjs) exposes the same operations one process at a time. A trusted parent passes two arguments, the database path and the domain directory. Pipe 32 raw key bytes followed immediately by one canonical UTF-8 request, without trailing whitespace. Keep secrets out of arguments, shell history, logs and temporary files. The response contains no key. A malformed request exits 2 with a generic hold. Use a known Node executable with clean runtime settings.

| action | Other exact fields |
|---|---|
| init | config |
| status | head |
| packet | head, actor, case |
| report | head, actor |
| enroll, return, withdraw, close, resource | head, actor, data |

Read [encoding](ENCODING.md), [vault](VAULT.md) and [the sealed journal](sealed-log.mjs) before integration. Payloads use authenticated encryption with sequence and previous digest binding. The database exposes sizes, counts and chain metadata. Use a protected local filesystem, no untrusted database or concurrent file substitutions. Keep a consistent backup including WAL state. Review work is bounded by a maximum of 600 intake records and 600 resource receipts per session. Status replays the full chain. Roles are host assertions. Comparing two profiles, signing a release and enabling infrastructure are separate actions.
