# Original Flywheel domain pack · 1.0.0

Build a portable copy of the original 600 **inputs** and check it from another runtime. The reference uses the [offline controller](../df-core/README.md) and the original Flywheel at `ea91f118396c79199bc4e954ff6f593dbc3d37f8`. No external services or dependencies are required. This is for a coordinator. The pool contains names and contextual notes. Keep it out of blind workspaces.

## Try it

Run from the repository root with Node.js 24.19. Use a new directory under a trusted parent outside the checkout. The Python verifier is standalone and requires Python 3.11 or newer. Copy it from this trusted release independently of any pack being checked.

~~~text
node modules/df-domain/domain.mjs inspect
node modules/df-domain/domain.mjs create ../math-open-fw-2026-12-09-r2
node modules/df-domain/domain.mjs verify ../math-open-fw-2026-12-09-r2
python -I -B -S modules/df-domain/verify.py ../math-open-fw-2026-12-09-r2
node modules/df-domain/domain.mjs pair ../math-open-fw-2026-12-09-r2 e4b674eb5039c172e7956b70c5a28fb9615113ba51668a10a6b1f5e5e1959c21
~~~

The first four commands return the same aggregate receipt. It covers all 600 records and 12 evaluator families. Original tiers A, B and C have 86, 328 and 186 records. The separate availability field has 34 repository references, 389 buildable entries and 177 desk-only entries. Availability is a historical label. This pack has **zero certified executable evaluators**. It does not assign scores or reconstruct historical premises.

The final command checks the same input digest with two distinct settings, fixed and adaptive. Both use local placement, portable transport and manual cadence. The output contains distinct settings digests and zero observations. For a study, freeze both policy implementations and the case identities, exact scope, controls, budget, assumptions, axioms, metric and unit, method, registry and evaluator versions. Establish separate custody before comparing any new observations. No cohort is opened by the command.

## Seven entries

| Path | Meaning |
|---|---|
| `pack.json` | Root manifest with the release, family and tier counts, policy digests and six file hashes |
| `pool.jsonl` | Exact published source bytes from the original 600 |
| `clusters.jsonl` | Original assignments and inert reference strings |
| `assumptions.json` | Unresolved historical assumptions and required evidence fields |
| `controls/index.json` | Required checks and an empty certificate list |
| `evaluators/index.json` | Availability counts with no import or execution permissions |
| `backprop_spec.json` | Separate, single-change proposals for review with automatic updates disabled |

Use the published manifest SHA-256 in the command above as a separate trust anchor. The [Node reader](domain.mjs) reproduces every file from the pinned source and explicitly generated policy. [Python](verify.py) checks the anchor, all file digests, exact membership and both rosters. Generated metadata uses sorted, compact ASCII JSON with an LF terminator. Preserve the bytes when transferring. Any extra or altered member yields a hold. Work under a trusted parent with no concurrent writers. Discard incomplete exports and choose a new destination. Keep a changed release under a different identity.

## Other builds and tests

The module exports `preview(path, profile)` and `pair(path, fixed, adaptive, manifestDigest)`. A profile has exactly four keys.

~~~json
{"variant":"dfv1-fixed","placement":"local","transport":"portable","cadence":"manual"}
~~~

The five supported selectors describe settings only. The other three are `v2-loo-eb-canary`, `paper-axiom-conditional` and `family-foundation-backprop`. A custom plugin is rejected. A transport or schedule string has no authority to connect or launch anything.

Run `node --test modules/df-domain/test.mjs` with Python on PATH or DDF_PYTHON set to its executable. Checks include a one-byte change to every member, a linked file, an extra file, a changed setting, an incorrect anchor and duplicate creation. For earlier measured artifacts see the [finite report guide](../../packs/README.md).
