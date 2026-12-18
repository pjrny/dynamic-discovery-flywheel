# Offline governance 1.0

This optional module binds a review to the [original release](../df-core/original.json), [variant journals](../df-variants/README.md) and a separate review database. All interfaces are local. No network calls, job launches, scientific scores, promotions or live repository changes are available.

## Try the coordinator

Use Node 24.19+ in the 24 series. From the repository root run

~~~sh
node modules/df-governance/example.mjs
node --test modules/df-governance/test-store.mjs modules/df-governance/test-stamina.mjs modules/df-governance/test-promotion.mjs modules/df-governance/test-skeletons.mjs
~~~

[The example](example.mjs) creates 32 generated paired observations, fixes the study context, evaluates the five directions, closes and reopens the encrypted journal, then discards the temporary folder. The generated example clears the measurement threshold. The database prevents a synthetic decision from qualifying.

| Question | Guide |
|---|---|
| What changes between versions and what must stay fixed? | [Profiles, stops and comparison](STAMINA.md) |
| Can a reused method description support this test? | [Method references and eligibility](METHODS.md) |
| Can the evidence reach a decision? | [Measurement rules and limitations](PROMOTION.md) |
| What persists across checkpoints? | [Coordinator](engine/review-store.mjs) and [SQLite schema](registry/schema.sql) |

## Trusted host responsibilities

Use an exclusive, write-restricted directory on a trusted local disk. Never open a contributed SQLite file. Use an independent 32-byte random key for each journal. Retain keys, current heads, registrations, authorized releases and evidence in separate trusted custody. Authenticate identities and actor separation. Pin the software revision and validate source hashes. An attacker controlling the host can replace both code and anchors.

1. Before observing any outcome, bind the full plan with `studyContext(plan)`. This requires the original framework, governance and rubric. The plan commits the ordered roster, case-specific scope, method, evaluator and assumptions plus both implementation pins. The host verifies the actual archive, hardware, held-out status, treatment isolation and authority. A matching digest cannot establish these facts.
2. Call `ReviewStore.create(file,key,context)` once on a new `.review.sqlite` path. Save the initial `status().head` externally. After any interruption use `ReviewStore.resume(file,key,trustedHead)`. Save every returned head. Close in a finally block. Stale heads, duplicate study closures and changed projections are refused. A lost checkpoint requires reconciliation.
3. The host may call `issue(head,area,inputHash,code)` for an allowlisted reason without preserving source text. Use `branch(head,{parent,kind,branch,evidence})` for a separately verified assumption fork. This operation records provenance only. `revisions(head,records)` expects externally validated, separately sealed record envelopes. It enforces immutable ancestry and all-or-nothing batch writes. The record schema, access authority and metadata encryption are the caller's responsibility. Keep `inspect(head)` on the custodian host.
4. At an authorized closed boundary call `evaluate(head,contextHash,input)` for a generated example. For released development evidence supply a fourth argument `{plan,sample}` containing independent trusted hashes. Check release, withdrawal status and provenance before any read. There is one conclusion per frozen plan. Unsupported submissions stay on hold. The database stores hashes, flags and counts, including whether data was synthetic. Retain the original report outside this journal.
5. The SQL view `review_log` is for local operators. Even a qualifying row requires an independent decision. All activation columns are constrained to zero.

The event body is encrypted and authenticated with a chain-bound key context. The indexed projection includes hashes and status fields in clear text and is checked against the sealed events whenever the coordinator reads or writes. Protect the entire directory, including WAL side files. This design targets modest review volumes and rechecks the full history. It is unsuitable for streaming raw predictions or granting access to the database to a blind worker.
