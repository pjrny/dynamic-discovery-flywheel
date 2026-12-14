# Which historical readings have supporting data?

**422 readings · 416 distinct entries · 79 links to saved output**

[Event references](references.tsv) · [18 batches](batches.tsv) · [Source hashes](sources.json) · [Offline checker](rebuild.py)

This index describes the public Discovery Flywheel snapshot fw-2026-12-09-r2 at ea91f118396c79199bc4e954ff6f593dbc3d37f8. Every row corresponds to one line of pool/results.jsonl. The first 416 are G0. The last six are G1 attempts on existing entries. Use the commit and event line as the key. Entry alone is ambiguous.

## Read execution separately from the label

| Execution evidence | Rows | Use |
|---|---:|---|
| linked_output | 79 | Inspect the saved object, support and scope. Controls, partial runs and shared results can appear here. |
| reported_only | 281 | A report supports the record. A complete individual output has not been linked. |
| unexecuted | 54 | Exclude from measurements. The old reading says FLAT on 48 and NOT-RUN on six. |
| scoping | 7 | Desk scoping text is available. No measurement is attached. |
| wrong_statement | 1 | Entry 328 retains the historical 0.25 correction. See quick-sweep-sieve.md line 26. Exclude from target comparisons. |

The unexecuted classification applies only to this frozen snapshot. Its 54 zero-grade Quick Sweep entries have matching score and verdict rows. Of these, 33 have the historical KILL verdict and 21 have PARK in the SIM and SMALL reports. A future run can have a genuine zero grade after execution. Never infer missing execution from grade alone in another snapshot.

## Follow a case

1. Join the historical event index by event_line and entry. The column names in the prior index are line and id. Use cluster_line for the snapshot family and pool_line for the entry.
2. Read report first. For Quick Sweep the fragment and verdict_ref identify the matching scored line and the disposition line. Every #L reference is one-based. The verdict column is left blank outside this join.
3. A record or supplement identifies a file and a JSON pointer. A script is a related source file. Its presence cannot establish which version ran. Entries 313 and 314 identify a shared helper only. A blank field is unknown or outside the join.
4. Inspect caution before aggregation. FIN-05 has a corrected record. LV-07 shares work with FIN-35. The two later FIN-12 and 497 rows refer to the same two output files. NT-32 and ERD-17 share a follow-up. FIN-17 has a reference conflict. Distinguish a measurement from a claim of optimality.

The source manifest pins 78 files, including separate architecture, governance, rubric, family, method-reference and exchange documents in the edition. Their presence does not establish the rules, method, assumptions or controls in force for any earlier event. All comparisons stay unverified. A row here adds no score.

## Verify before use

Place the report alongside the existing historical report in reports/evidence-fw-2026-12-09-r2. Use CPython 3.12 and an exact, unmodified source export of the original public commit. From this report directory run

~~~text
python -I -B -S rebuild.py /path/to/original-tree
~~~

The checker accepts Git blob bytes, including the original line endings. Use an exact source export if a checkout rewrites line endings. It reads the named files, verifies their hashes, rebuilds all three tables and compares the result. It returns status 2 for missing or altered inputs. It uses no network and executes no original research programs.
