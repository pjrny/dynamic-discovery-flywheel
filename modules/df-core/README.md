# Offline review controller 1.0.0

This optional module adds a durable review queue and an explicit comparison boundary to [the original Flywheel](../../docs/index.md). It verifies nine original files, including the complete pool, against [their pinned hashes](original.json). It leaves the pool, native results, policy, exchange format and scientific ledger unchanged. Use it on the **coordinator**. A checkout contains historical results and must stay away from blind participants.

## First run

Use Node.js 24.19 and Python 3.11 or later. No package installation, account, GPU, service or model is needed. Start at the repository root.

~~~sh
cd modules/df-core
node ddf.mjs verify
node demo.mjs
node --test test.mjs integration.mjs
~~~

If Python is named differently, set `DDF_PYTHON` to the trusted local interpreter path. The test harness calls that interpreter only for hashing. Node may display its SQLite experimental warning. A Git checkout with converted line endings is accepted only if returning CRLF to LF recovers the exact pinned input.

**Verify** reports 600 roster IDs and 12 families. The two totals concern archived finite reports. The [existing reader](../../tools/check_public_evidence.py) checks the detailed distributions. Neither command searches for new results. **Demo** uses an in-memory software fixture. It stages one handoff and changes a planned chunk from four to two under cooperation. It classifies a one-axiom change separately, leaves both independent arms missing, stops at a zero budget and reports zero dispatches and admissions.

## Choose an operation

| Need | Interface | Boundary |
|---|---|---|
| Establish a common baseline | `verify` and `registry` | The [nine scoped mappings](review.mjs) are a separate public review vocabulary. Preserve unknowns and the original label. No automatic conversions. |
| Preview a build | `plan`, `split`, `preflight` | The plan carries a placement, transport, cadence and variant. Splits use half-open integer ranges and rational branch mass. All external calls are blocked. |
| Vary a hypothesis | `branch` | Change one explicit parent field. A changed premise, scope and method are distinct studies. One level only, no inherited score. |
| Compare commitments | `membership`, `closure`, `design` | Membership, study design, observed evidence and permission to unlock are separate decisions. A successful check never unseals data. |
| Review an incoming reference | `intake`, `inspectRow` in [review.mjs](review.mjs) | Missing rights, novelty, controls or authority stay visible. Incoming references never join the original roster automatically. |
| Test a private handoff | `init`, `issue`, `lease`, `ack`, `withdraw`, `adjust`, `status` | Use a separate file ending in `.review.sqlite` outside the repository. Never supply a production database. See [transaction details](OPERATIONS.md). |

The CLI expects one compact, sorted JSON object on standard input. [Examples in the tests](test.mjs) show the exact field names. The [Python adapter](adapter.py) verifies the same printable ASCII and safe integer subset. Fractional numbers, duplicate fields and ambiguous encodings fail closed. This subset does not claim full JSON canonicalization support. Native grades such as 0.25 remain native numbers in the separate exchange reader.

~~~sh
echo '{"end":11,"n":3,"start":0}' | node ddf.mjs split
~~~

Expected extents are [0,3), [3,7) and [7,11). The equal one-third branch weights do not imply equal segment sizes.

## Build choices

- `dfv1-fixed` preserves the proposed chunk size. `fdf-adaptive` permits one bounded checked adjustment on adjacent work with matching profile, scope digest, method, family and depth. A fed plan is dependent.
- `v2-loo-eb-canary` produces a shadow plan. `paper-axiom-conditional` and `family-foundation-backprop` produce review plans. No estimated improvement, solver run or promotion follows from selecting them. `custom-plugin` is reserved and rejected.
- Local, portable, cloud and hybrid placements describe a proposed destination. Transport and cadence are distinct. No scheduler, provider or live fallback is connected. Locked methods, proof work and unsupported families stay outside the planner.

## Host examples

[Ports](ports.mjs) keep broker graphs separate from aggregate reporting. [sheet.gs](sheet.gs) is a pure V8 custom function returning two rows from an approved canonical counts string. The function has no remote dependency or write operation. [worker.mjs](worker.mjs) denies every request by default. Its separate fixture accepts a host-supplied test identity on an invalid example domain only. It supplies no real authentication. [view.mjs](view.mjs) renders a deterministic synthetic graph to standard output. Redirect to an HTML file and open it offline. It cannot read uploaded records.

These are new reference implementations. Tests cover the local interfaces. No vendor deployment, externally supplied application code, comparison winner or compatibility with an untested host is asserted.

