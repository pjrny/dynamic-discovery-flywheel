# Review one operational report

[Review.gs](Review.gs) is a single V8 custom function. It checks one complete `df.counters/1` report in memory and returns a table. It does not write to sheets, create triggers, fetch data, unseal a study or admit scientific results. The only Apps Script utility it calls is `Utilities.computeDigest` for SHA-256.

## Prepare the cells

1. Have the trusted coordinator retain the report digest from `telemetryPages` separately from the incoming pages. Confirm the intended run, reporting scope, recipient permission and disclosure risk before sharing any counts. A matching hash alone cannot identify the sender.
2. Use two adjacent columns of **literal plain text**. Each row contains the page's `idempotencyKey` followed by its exact canonical `body`. Omit headers, unused cells and blank rows from the range. Keep the independently authenticated report digest in a separate, protected text cell.
3. Check the source cells are literal values at import. The custom function rejects formula text and unexpected content. It receives evaluated values and cannot tell whether a formula produced an otherwise valid string. Do not paste untrusted formulas or use the page's own `report` as the trust anchor.
4. With the reviewed function installed in a private workbook, enter a formula in an empty area with room for 13 columns and up to 14 rows. If A2 through B5 contain the pages and D2 holds the verified digest, use

~~~text
=DDF_REVIEW_PAGES(A2:B5,$D$2)
~~~

## Read the table

| Column | Value |
|---|---|
| A · scope | `OPERATIONAL_ONLY` |
| B · family | `ALL` first, then one row per observed family in lexical order |
| C · batches | Count of distinct batch and family pairs. A batch with two families contributes two pairs. |
| D–I | Integer counts for checked, held, deferred, withdrawn, controlsFailed and total. The first five must sum to total in each incoming record. |
| J–K | Unique pages and byte-identical retries on the ALL row. Empty on family rows. |
| L–M | Boolean false for both nativeExchangeOpen and admission. Scientific release stays held. |

Use the ALL row directly for a report total. Adding it to the family rows would double the count. A checked item says nothing about validity, novelty, independence or progress toward a proof.

## Verification and recovery

- Each page contains at most 32 records and 4,096 UTF-8 bytes. The schema allows only ASCII labels, digits and JSON syntax. The exact encoded body must reproduce its idempotency key and canonical field order.
- A call accepts at most 4,096 input rows including retries and 2,048 unique batch and family records. Each batch number is between 1 and 1,000,000. Counts range from 0 through 1,000,000 and each total is positive.
- Pages may arrive out of order. Only byte-identical retries with matching keys collapse. Pagination, run identity, sorted records and the recomputed report digest must all agree. No partial table is returned.
- `DDF_REVIEW_HELD` means verification failed. Compare the original page bodies, the complete page set and the independently retained report digest. A missing digest utility also stops the calculation. Never fix a mismatch by replacing the expected digest with one from the incoming report.
- Recalculation has no memory of past requests. If a downstream process stores these counts, it must prevent replay across imports and recheck authorization at the time of use.

## Local checks

From the module directory run `node --test tests/review.test.mjs` with Node 24. The [test](tests/review.test.mjs) loads only the supplied formula in a V8 context, uses the existing public page writer and reader and substitutes Node's SHA-256 implementation for the signed-byte digest utility. Generated test inputs cover reordered, missing, stale and repeated pages, malformed data and the size limits. These checks do not validate a hosted installation, spreadsheet permissions or hosted execution time.
