# Private operational traces

Use Node.js 24. Run `node --test tests/trace.test.mjs` from this module. The [tests](tests/trace.test.mjs) use temporary directories and synthetic data. One test starts a short Node process to check ordinary exit and recovery.

## Log projection

Use [scrubLog](engine/secret-scrubber.mjs) or its alias `scrub` immediately before logging. Pass one plain data object. The projection returns a frozen record containing only recognized own data fields. It returns `[REDACTED]` when nothing qualifies.

* `category` accepts `input`, `output`, `tool` or `other`.
* `outcome` accepts `ok`, `error`, `cancelled`, `timeout` or `held`.
* `bytes`, `chunks`, `count`, `attempts`, `elapsed_ms`, `duration_ms` and `at_ms` accept nonnegative safe integers. `statusCode` accepts integers 100 through 599. `retryable` accepts a boolean.

All free text, nested data, arbitrary field names, headers, paths and secret references are discarded. A string fragment is also discarded when it arrives alone. Log the projected value by itself. Do not concatenate the original input or attach an exception. Use counters from trusted instrumentation. Numeric and timing data can still reveal activity.

## Recording and recovery

The [stream](engine/thinking-stream.mjs) measures traffic only. It never requests model reasoning. Prefer measured byte counts. Keep private prompts, reasoning and message bodies outside telemetry. A string or Uint8Array supplied to `push` is measured and immediately discarded. The caller retains responsibility for its own buffers.

```js
import { createThinkingStream, readTrace } from './engine/thinking-stream.mjs'

function measure(directory, expected = null) {
  const trace = createThinkingStream({ directory, expected })
  trace.push(12, 'input')
  trace.push(20)
  const boundary = trace.split()
  trace.push(5, 'tool')
  const anchor = trace.close('ok')
  return { boundary, anchor, verified: readTrace(directory, anchor) }
}
```

* Each `push` adds one chunk. Length is in bytes, with UTF-8 used for each string. Pass byte counts for exact wire sizes. The default category is `output`. A timer starts on the first arrival and attempts one batch after 250 ms. Further arrivals in that batch do not reset it. A busy event loop or slow disk may delay the write.
* `flush()` synchronously records pending counters. `split()` records a boundary with those counters before changing segments. `close(outcome)` records the remaining counters and terminal outcome, then releases ownership. Call it before terminating a job, including cancellation or signal handling. Repeated close returns the same anchor. An ordinary Node exit attempts a last `cancelled` record for any open trace. A forced kill can lose unsynced work.
* Each record includes category totals, the flush timestamp in epoch milliseconds, elapsed batch milliseconds, outcome and a versioned SHA-256 chain. The digest covers only the operational record. A successful write calls `fsync` before returning a frozen `{ count, head }` anchor. Retain anchors separately in trusted storage. `status()` reports state, last acknowledged anchor and pending counters. A failed write closes the writer, marks it `failed` and blocks further use. An unacknowledged tail may already be on disk. Check it before retrying.
* `readTrace(directory, expected)` verifies the whole file and returns `{ anchor, records }`. Reopening with that anchor accepts an intact prefix and any valid continuation. Missing data, altered records and incomplete lines fail closed. Preserve damaged files separately for recovery. Without an independently held anchor, chain verification alone cannot rule out replacement or rollback.

## Storage boundary

Supply a pre-existing, real, absolute directory selected by the trusted coordinator. Use a private local filesystem and owner-only access. On POSIX use mode `0700` for the directory and `0600` for files. On Windows enforce owner-only ACLs outside this module. Do not derive the directory from requests. Keep other writers, untrusted files, network mounts and path substitutions out of it.

The fixed files are `trace.ndjson` and an empty SQLite ownership database `trace.owner`. SQLite releases its exclusive lock when the writer exits. Keep both files local. The writer checks paths, links, file identity and size. It syncs the containing directory on POSIX when opening. Durability ultimately depends on the filesystem and hardware. Each trace file has a 32 MiB cap. Close and move to another trusted directory before the cap. A split adds a boundary within the existing file.

These plaintext records are operational metadata. They convey no scientific score, provider authorization or evidence of independent execution.
