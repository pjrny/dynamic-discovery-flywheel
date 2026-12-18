# Optional intake and review tools 1.0

Use these tools beside the original Flywheel to check a proposed change before it can affect a run. The existing 600 inputs, native governance and scoring files are unchanged. The supported baseline is `fw-2026-12-09-r2` at [ea91f118](https://github.com/pjrny/dynamic-discovery-flywheel/tree/ea91f118396c79199bc4e954ff6f593dbc3d37f8).

## Start offline

Use Node 24.19 in the 24 series. From this folder run

~~~sh
node inspect.mjs example
node --test tests/seams-stress.test.mjs
node --test tests/*.test.mjs
~~~

The first command checks generated files in memory. Expect 100 example handles, four finite values satisfying a premise, a deliberately exposed tile, one suppressed telemetry retry and six simulated review stages. These are software controls. No new case, model call, scientific grade or comparison follows. The short test exercises five boundaries. The full suite also tests invalid input, timing limits, duplicates and recovery.

## Check a proposed change

| Incoming material | Entry point | Before further review |
|---|---|---|
| Problem batch | [card](CARDS.md) | Check closed cycle, frozen roster, evidence of source rights and controls. Retain the original membership hash. |
| Method or simulator | [card](CARDS.md) | Match method slot, metric, wrapper, environment and independent smoke evidence. Supplied code is never run. |
| Structural paper premise | [premise](premise.mjs) | Use an independently approved parent profile and both signs of control. Treat a changed premise as a separate question. |
| Run contribution | [exchange](EXCHANGE.md) | One immutable file per run. Keep provenance outside the native row. Local counter pages require separate release. |
| Proposed improvement | [review](REVIEW.md) | Replay the dispatch order, compare five paired directions, and inspect the evidence chain. There is no promotion operation. |

With approved input files on a trusted local installation, run one of

~~~sh
node inspect.mjs card bundle.json frozen-context.json
node inspect.mjs premise overlay.json expected-pins.json
node inspect.mjs review review-data.json independent-pins.json
~~~

Supply separate regular UTF-8 JSON files up to 1 MiB each. Protect both files from change during inspection. A successful parse can still produce a hold. Invalid commands or rejected data exit with code 2 and a generic hold. Read the receipt state. Never use exit code zero as authority for release. The examples use generated commitments. In real reviews the custodian supplies authenticated pins from an independent source.

## Conditional premise boundary

A separate, subject-aware curator prepares a finite integer question. Only the reviewed structure should reach [project](premise.mjs). Author, title, notes, case history, claim text, decisions, identities and reasons for rejection stay in the curator's catalogue.

1. Inspect `premiseFixture()` for the finite input shape. Replace example pins with verified commitments. Use public method and parent profile identifiers only where their visibility is allowed. The curator supplies a fresh random 32-byte key per epoch, kept off the recipient system.
2. `project(row,key)` derives scoped object and invariant handles and an opaque revision handle. Use `handles` over the complete set of type/id pairs before merging assignments to check for truncated collisions. The legacy display parser recognizes 1 through 64. New packets accept only twelve lowercase hexadecimal digits after a type prefix.
3. The existing conditional adapter checks the two-sided controls and evaluates the bounded expression. `conditional-review` means the implication held on the tested finite scope. A counterexample receives a separate review state. A failed control or empty scope stays on hold.
4. A trusted host keeps the private link, issues authenticated pins separately and stages only the approved overlay. Review the expression for identifying structure or small groups before any external disclosure. Opaque handles alone do not establish blindness. Recheck source revision and withdrawal at use time.

The software has no provider connection, release credential, repository automation or scientific write path. Files produced by these tools are local review material until separately cleared.
