# Discovery Flywheel historical ledger

**600 cases · 416 IDs with gate records · 422 gate records · 27 separate experiment records**

This is a portable index to the public repository `pjrny/dynamic-discovery-flywheel`, edition `fw-2026-12-09-r2`, commit `ea91f118396c79199bc4e954ff6f593dbc3d37f8`. Every table can be reconstructed offline from that revision. No new case was solved, scored or independently confirmed by creating this index.

## Read the evidence

| Table | Grain | How to join |
|---|---|---|
| [Cases](cases.tsv) | One original ID in pool order | Use pool_line in pool/pool.jsonl and cluster_line in pool/clusters.jsonl. Follow verdict_path and verdict_line for the original decision. |
| [Events](events.tsv) | One line of pool/results.jsonl | Use first_line and second_line on the case to follow G0 and G1. Keep both events. The six follow-ups repeat an ID. |
| [Families](families.tsv) | One of 12 clusters | The four columns from no_gate to first_statement_mismatch sum to cases. Add followup to the three first-reading columns to obtain gate_rows. |
| [Fragments](fragments.tsv) | One line of a separate NB experiment | Use source_path and line. Ten IDs recur in NB-1 and NB-2. The 27 rows have 17 distinct identifiers, of which 13 exactly match a roster ID. No inferred parent for the four others. |
| [Snapshot](snapshot.json) | Publication context and totals | Check the edition, source and table hashes before joining releases. The [source lock](original.json) pins the 58 input files. |

Import TSVs as UTF-8 with a tab separator. Treat IDs, hashes, dates and fields with a significant numeric spelling as text. Line numbers start at one. Hashes cover the original line without the line ending. Blank means absent. Source hash on a case covers the pool line. Separate hashes cover its classification and verdict. The event and fragment hashes cover the complete corresponding result, including omitted free text.

### What the numbers mean

- There are 184 cases without a gate record. There are 186 empty verdict grades. R4 and R5 had previous G0 readings on lines 67 and 58, then an INCUMBENT-SKIP verdict with no new grade. Keep both records.
- All 177 DESK-family cases lack a gate record. The seven other missing records span ALG, DP, ENUM and GRAPHON. All six NOT-RUN readings belong to ALG, the one statement mismatch to SIEVE, and all six second readings to SDP. Family membership and verdict are separate. There are 174 DESK verdicts.
- Of the 54 gate records with numeric zero, 48 say FLAT and six say NOT-RUN. Preserve all 54 original values. The mismatch on one other record has its own label. In total, 415 readings say FLAT. No label establishes an exhaustive negative on its own.
- Line 23 of the event ledger records the FIN-05 correction. It remains one event. The 33 KILL labels keep their spelling. Any translation belongs to a separate versioned interpretation.
- The 125 CONTINUE verdicts describe the historical queue. Neither the queue nor an NB detector agreement establishes that a method improves a result. The original NB2 gate string and AB overlap label remain literal. Do not split a shared observation into independent trials.
- The snapshot pins governance and scoring documents present at publication. It leaves event-level version bindings unresolved where this projection cannot establish them. A shared family, grade or ID is insufficient for a comparison. Match the statement, scope, premises, controls, method, evaluator revision, budgets, measurement and dependency history first. An artefact path is a pointer. Its presence alone gives no reproduction guarantee.

## Verify locally

From this report directory use CPython 3.12 with the original checkout as the argument. If this report is installed under reports in a compatible repository, the command is

~~~text
python -I -B rebuild.py ../..
~~~

For the standalone ZIP replace the last argument with the original local checkout path. The ZIP contains the summaries and tools. It omits original research files. The reader checks each original file against its own hash and accepts a CRLF copy of an LF source. It uses no network and executes no archived program. A changed input or table fails verification with exit code 2. For the separate historical learning reconstruction see [the learning module](../../extensions/df-learning/README.md).
