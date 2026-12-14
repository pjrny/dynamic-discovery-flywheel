# Historical evidence inventory

**600 IDs were triaged.** 416 have at least one archived reading and 184 have none. The 422 readings include 416 at G0 and six at G1. Every G1 row follows a G0 row for the same ID. All six such IDs are in SDP with the original verdict CONTINUE.

The report counts a scored ID as the archive does, including records marked NOT-RUN. A missing reading remains missing. No reading, verdict or grade has been inferred or reassigned.

## Coverage by evaluator family

| Family | IDs | Scored IDs | No reading | One | Two | Readings |
| --- | --- | --- | --- | --- | --- | --- |
| ALG | 55 | 52 | 3 | 52 | 0 | 52 |
| DESK | 177 | 0 | 177 | 0 | 0 | 0 |
| DP | 5 | 3 | 2 | 3 | 0 | 3 |
| ENUM | 120 | 119 | 1 | 119 | 0 | 119 |
| GRAPHON | 5 | 4 | 1 | 4 | 0 | 4 |
| OPT | 77 | 77 | 0 | 77 | 0 | 77 |
| OTHER | 3 | 3 | 0 | 3 | 0 | 3 |
| QEC | 3 | 3 | 0 | 3 | 0 | 3 |
| SDP | 16 | 16 | 0 | 10 | 6 | 22 |
| SIEVE | 78 | 78 | 0 | 78 | 0 | 78 |
| SIM | 60 | 60 | 0 | 60 | 0 | 60 |
| TDA | 1 | 1 | 0 | 1 | 0 | 1 |
| Total | 600 | 416 | 184 | 410 | 6 | 422 |

One and Two count IDs by number of reading rows. Each ID appears in one family. The DESK family contains 174 DESK verdicts, two DESK-REASSIGN? verdicts and one INCUMBENT-SKIP verdict.

## Coverage by original verdict

| Verdict | IDs | Scored IDs | No reading | One | Two | Readings |
| --- | --- | --- | --- | --- | --- | --- |
| CONTINUE | 125 | 125 | 0 | 119 | 6 | 131 |
| DESK | 174 | 0 | 174 | 0 | 0 | 0 |
| DESK-REASSIGN? | 2 | 0 | 2 | 0 | 0 | 0 |
| INCUMBENT-SKIP | 10 | 2 | 8 | 2 | 0 | 2 |
| KILL | 33 | 33 | 0 | 33 | 0 | 33 |
| PARK | 191 | 191 | 0 | 191 | 0 | 191 |
| PRIOR | 65 | 65 | 0 | 65 | 0 | 65 |
| Total | 600 | 416 | 184 | 410 | 6 | 422 |

These are the same 600 IDs grouped a second way. The labels retain their source spelling, including KILL.

## Reading rows by gate and raw grade

| Gate | Raw reading | q = 0 | q = 0.0 | q = 0.25 | q = 0.5 | Rows |
| --- | --- | --- | --- | --- | --- | --- |
| G0 | FLAT | 47 | 1 | 179 | 182 | 409 |
| G0 | NOT-RUN | 6 | 0 | 0 | 0 | 6 |
| G0 | STATEMENT-MISMATCH | 0 | 0 | 1 | 0 | 1 |
| G1 | FLAT | 0 | 0 | 1 | 5 | 6 |
| Total | All | 53 | 1 | 181 | 187 | 422 |

Across both stages the original labels total 415 FLAT, six NOT-RUN and one STATEMENT-MISMATCH. The two zero columns preserve the source spellings of numeric zero. All 422 completeness fields are null. The archive has zero duplicate IDs, zero reused reading lines and zero repeated ID and gate pairs. Repeated labels across gates provide no independent corroboration.

## Source and provenance

Repository `pjrny/dynamic-discovery-flywheel` · edition `fw-2026-12-09-r2`

Commit `ea91f118396c79199bc4e954ff6f593dbc3d37f8`

Tree `c4947176b76d5de9c18a905b09b9c565d89a74b3`

The historical assumption set and taxonomy are unrecorded in the supplied manifest. The archive retains the pool row in `source_row`, the verdict file and line in `source_verdict` and the result line in each reading’s `line` field. Row references use one-based numbering.

The first two digests were checked against the input bytes. Other digests are reproduced from the manifest. The second column counts archive references where available. A dash means no row count is asserted.

| File | References | SHA-256 |
| --- | --- | --- |
| benchmarks/archive.json | Input | bb6aeb6b8a3671620c00e94707580e494dad070de87a7ebba791efba3b3e8e35 |
| frameworks/native.json | Input | 6448be525a72f704552f58f3e6d6ca3e7b9353fc23536b5e92e0053d9b7a60d6 |
| EXPORT-MANIFEST.md | — | e15862e160abaab4140552b470b7be1cd215054372bda1e19b08b6b42b644928 |
| docs/governance-v2-enacted.md | — | 66a9b87e96540764f25c4d5e3bd238c6be50a6431691c7f2604061f40a91f052 |
| docs/ledger-exchange.md | — | d777fd13f601396b2818a1f7a182d3c3c5ceff6366a36b721a7d312163500b8a |
| docs/phase2-cost-addendum.md | — | b10f39284cdd78a5f925b8c27e4dc3218271d652da0e10346a6ecba83d60e417 |
| docs/phase2-design.md | — | 9fdfbbebd901ac22342cb7316f4e00c801980f2b827297fabb9a77aecce7e7cf |
| docs/risk-reward-layer.md | — | 370a7a9ea19991ae03629ae653ee2ef7bec7fb4cad3335a840c3418ea8061f3d |
| pool/clusters.jsonl | — | bc3667c6f70e57c1363843f7fa5019c7d2e59e57d573a59996d0447a7d0a0106 |
| pool/pool.jsonl | 600 | 51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0 |
| pool/qs-results/qs-alg-verdicts.jsonl | 55 | 1e3c5e08a902ba91973d496a9f9674e844c9f5fe428ffcadff04f9e1a8424354 |
| pool/qs-results/qs-desk-verdicts.jsonl | 177 | 8df403372e6bd5ffc62cc4008e7854e8e1f404ecfbd303267072ba43b022cca1 |
| pool/qs-results/qs-enum-a-verdicts.jsonl | 60 | adbeeccc45d8d0c26e66962faec3a82d9cfb250dabd9c758963fedc4e5a64bb1 |
| pool/qs-results/qs-enum-b-verdicts.jsonl | 60 | c7fcfbb3d04f280b6eacc37f9098387f25e31ac7802daf9233b7449faac83e6d |
| pool/qs-results/qs-opt-verdicts.jsonl | 77 | cea6a6402e755f8cc2b6beaf6b2a379b031b9b99e8e33e670b80a76fe41863b5 |
| pool/qs-results/qs-sdp-verdicts.jsonl | 16 | ab849c34fa89d5cf02eea10bcb525aeb261a31ca55bd8f43ad646b5f298cedda |
| pool/qs-results/qs-sieve-verdicts.jsonl | 78 | 22c92494931177456d05ef1c573e39b1bdb147bf562cc98909a1b6327b5229ef |
| pool/qs-results/qs-sim-verdicts.jsonl | 60 | ba6a1b0c9ff25dd550527d054f8cefdf42a417e26730a27cd2480a42e9dbdd40 |
| pool/qs-results/qs-small-verdicts.jsonl | 17 | 3708afa2d835908fb3e60cb6e08f2b02e2bea0052e40edb63b53a2759a8745e0 |
| pool/results.jsonl | 422 | 60c737517ebd35c8292c373e046efa58ed188cfdbc0c93377ec49e974cfa0fd5 |

## Reproduce

From the package root, use Python 3.11 or later. Both commands run offline with the standard library.

```text
python -B extensions/df-interval/history/report.py --check
python -B extensions/df-interval/history/test_report.py
```

Use `--write` in place of `--check` to regenerate HISTORY.md. Both scripts accept `--lab` followed by the directory containing benchmarks and frameworks.
