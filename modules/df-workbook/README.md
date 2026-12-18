# Review the original Flywheel in a spreadsheet

Use Node 24 from this folder. The local commands below read only public data and require no install, network connection, model or spreadsheet account.

~~~sh
node snapshot.mjs portable
node --test --test-reporter=spec tests/*.test.mjs
~~~

The first command checks the bundled [snapshot](fixtures/history.json) and prints a tab-separated table. Copy it into a spreadsheet. For a fresh reconstruction from a full repository checkout with the pinned file bytes, run

~~~sh
node snapshot.mjs verify
node snapshot.mjs tsv
node snapshot.mjs json
~~~

[Source lock](snapshot-lock.json) pins the original edition and the matching public evidence references. A changed source stops the rebuild. Preserve the original lock and use a new edition to review changed inputs. A compact kit lacks those source files. Its portable view verifies the aggregate only.

## What counts as a result?

Across 12 families, the original 600 entries have 416 G0 rows and 184 with no G0 row. Of the 416, 73 link to outputs, 281 have report text alone, 54 describe work that did not execute, seven are scoping records and one used a different statement. Six further G1 readings bring the total to 422. The 79 links are references to inspect. These counts cannot establish a reproduction, a success rate or a blind comparison.

Family and verdict answer different questions. For instance, 177 entries belong to the DESK family while 174 carry the DESK verdict. The table preserves the recorded KILL label. Do not assign an outcome to a blank or conflate absence with a flat reading.

## Optional spreadsheet functions

- [History.gs](History.gs) checks the digest of the exact single line printed by `node snapshot.mjs json`. In a V8 Apps Script project, add the function, paste that line as plain text into A1 and enter `=DDF_HISTORY(A1)` in A3. Allow 13 rows by 16 columns for the result. Formatting the JSON changes the digest.
- [Review.gs](Review.gs) checks complete operational reports against a separately verified digest. Follow [the page format and trust requirements](FORMULAS.md). Keep those counts separate from the historical table.
- Both functions return values only. The tests use a local V8-compatible environment with a digest substitute. Hosted permissions, spreadsheet behavior and deployment are outside these tests.

## Interchange control

[records.mjs](records.mjs) checks a narrow subset of an independent Python ledger format against trusted pins. The [generated example](fixtures/record-pair.json) has two records and no scientific result. See [the tests](tests/records.test.mjs) for valid and rejected inputs. Matching record IDs can hide changes to the contract. Require the content hash, event chain, context, partition and expected head before using any replay. A match certifies the selected format only.
