# Contribution files, counter pages and exposure diagnostics

Run `node --test tests/exchange.test.mjs` from this module on Node 24.19. The tests build generated rows and a fictional cohort in temporary storage. They use no native outcomes or remote service.

[exchange.mjs](exchange.mjs) provides three independent local interfaces. Only `writeShard` writes a file. The host supplies authenticated context, a private coordinator workspace and separately retained commitments. A checksum alone cannot establish permission, identity, independence or evidence quality.

## Stage one exchange file per run

Pass `{pool, nonce, context, rows}` to `nativeShard`. All three digests are lowercase 64-character hex strings.

- `pool` must be the original pool file digest `51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0`. The host must verify the actual pool and row membership.
- `nonce` is a unique opaque value assigned once per run and retained across retries.
- `context` commits to the authorized release, ledger versions, assumptions, evaluator, method, controls, limits and comparison scope. Keep its preimage separately. The run ID binds these three inputs before any results arrive.
- `rows` contains one to 600 distinct records from this run. Each must have the nine fields below. Include `run_count` on all rows or none.

~~~text
pool_id,verdict,q,completeness_tag,margin_statistic,margin_threshold,evaluator_family,framework_version,artefact_ref
~~~

This restricted CSV writer accepts `fw-2026-12-09-r2`. A DESK record has `q: null` with `n/a` completeness. Zero remains a numeric grade. Empty margins use two empty strings. Numeric pairs require finite values and are forbidden for exact families. The host checks evaluator-specific measurement requirements. The only accepted reference format is `artifacts/<64 lowercase hex digits>.json`. Do not replace missing provenance with a fabricated reference. Retain historical variants unchanged outside this interface.

The return includes sorted UTF-8 CSV with LF endings and the SHA-256 of those exact bytes. `writeShard(root, input)` stages it under `exchange/runs/<runId>.csv`. Use an existing canonical absolute directory on a local filesystem with hard links. Keep the directory private, quiescent and under a single trusted writer. This API creates missing subdirectories. It flushes the file before linking it exclusively into place. Identical retries return `duplicate: true`. A collision leaves the original untouched. An interrupted link can leave a pending name or two links to the same file. Stop and inspect the directory and recorded digest before recovery. Filesystem permissions and recovery after power loss remain host responsibilities.

Every file remains `UNVERIFIED`. The host still needs the original runnable script, artifact, exact matching scope, verified controls, blindness and release authorization. Never combine files before the authorized boundary. Publish no private references, unapproved results or pending contributions. Correct a result with a new run while preserving each prior record.

## Prepare counters for review

`telemetryPages({runId, rows})` takes an opaque coordinator-issued digest and up to 2,048 aggregate records. Use a separate approved reporting identifier where linking to a private run would reveal information. One record covers one positive batch number and evaluator family. Its five mutually exclusive counters must sum to `total`. Each number is an integer between zero and one million. The total must be positive. Duplicate records collapse only when identical.

~~~js
import { telemetryPages, readPages } from './exchange.mjs'

const summary = telemetryPages({
  runId: 'a'.repeat(64),
  rows: [{batch: 1, family: 'ENUM', checked: 41, held: 12,
          deferred: 9, withdrawn: 2, controlsFailed: 3, total: 67}]
})
const result = readPages([...summary.pages, ...summary.pages], summary.report)
console.log(result.rows.length, result.retries, result.release)
// 1 1 REVIEW_REQUIRED
~~~

The `df.counters/1` envelope is a local proposal. No compatibility with a hosted report endpoint is assumed. Each canonical `body` contains at most 32 rows and 4,096 UTF-8 bytes. The separate `idempotencyKey` hashes that exact body. Do not send the wrapper as the body. No transport runs here.

Retain `report` independently before distribution. `readPages` reassembles a complete collection against that pin, discards identical retries and rejects missing pages, changed content or different pagination. It keeps no persistent state. A downstream store must reserve each report digest and page key once before counting anything. Keep results private until an authorized reviewer has checked release rights, identifier provenance, small cells and differencing risks. No free text, grades, titles or costs belong in the counters.

## Inspect localized exposure without unsealing

`tilePlan({runId, members})` requires exactly 191 distinct opaque units as `{unit, family}`. Each unit is a digest-sized opaque handle. Keep the mapping, family labels, run ID and plan with the coordinator. No function sends a roster to a blind worker. Sorting by family and then handle followed by a continuous round-robin pass yields seven groups of 24 and one of 23. For each family the largest and smallest tile counts differ by at most one. Freeze membership and the returned `plan` digest before observing outcomes. This diagnostic arrangement cannot replace any official membership hash, 100-item pilot, 128-item trial or 191-item native contract.

Append `{tile, proof, status}` events in order. Tiles start at 1. Each proof digest must be unique. Record `exposureHead(plan, events)` in a separately trusted journal. Use `diagnoseTiles(input, expectedPlan, events, expectedHead, studyState)` with the original input, independent pins and current authoritative study state. Never recompute the expected pins from an untrusted return.

| Evidence | Diagnostic effect |
| --- | --- |
| No event | The tile stays unseen |
| `sealed` | Records an observation only |
| `unknown` or `exposed` | Permanently marks the tile as tainted in this history |
| Earlier `TAINTED_ANALYSIS_ONLY` study state | Preserves the global restriction regardless of tile history |

A local incident leaves other tile histories visible while restricting the entire study. Even with a `sealed` study and all eight tiles reporting sealed observations, the result is `UNVERIFIED`. Independence, admission and native exchange opening remain false. The diagnostics confer no execution capability or sandbox attestation.
