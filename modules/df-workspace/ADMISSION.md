# Static checks for submitted ledgers

A pass means the two data files match an independently pinned example on the trusted base. The only configured example is **SYN-001**, a synthetic format control outside the research pool. It supplies no scientific observation. The gate never authorizes admission, publication, activation, comparison, a score or a merge.

## Use a trusted checkout

Run either command from the repository root with Node 24. Substitute one absolute directory path containing only the extracted data. In automated review, use the base revision for the CLI, validators, dependencies, trust file and tests. Treat the submitted tree as untrusted throughout.

~~~sh
node modules/df-workspace/scripts/check-submission.mjs /absolute/submission
node modules/df-workspace/engine/registry-validator.mjs --mode prospective-strict /absolute/submission
node --test modules/df-workspace/tests/gate.test.mjs
~~~

The CLI writes a bounded JSON summary and exits with 0 for `PASS` or 2 for `HOLD`. Rejection output omits filenames, supplied values and parser messages. The gate reads only two fixed leaves. It never follows an artifact reference or loads submitted code.

Use a new extraction with exclusive access and no concurrent writers. Inspect tree names, modes, sizes and changes against the base before extracting. Reject modifications outside the single proposed run. A base policy change must be made separately. No checkout of the proposed revision is needed. The parent process must use a trusted working directory, interpreter, environment and dependencies. Local file checks cannot authenticate the submitter or prevent concurrent replacement by another process.

## Data contract

| Leaf | Limit in bytes | Format |
|---|---:|---|
| `run-manifest.json` | 16,384 | One canonical manifest with a final LF |
| `exchange.jsonl` | 262,144 | 1–600 canonical rows, each up to 1,024 bytes before LF |

Both files require printable ASCII plus the declared LF framing. The gate excludes blank lines, duplicate keys, escaped text, alternate numeric spellings, unknown fields, executable modes on POSIX, symlinks, hard links and extra entries. The public profile restricts references to short repository-relative data or documentation paths. It filters path, contact and credential markers and checks exact approved bytes. Pattern checks alone cannot establish that material is suitable for publication.

Each row has the nine required columns of the [native exchange specification](../../docs/ledger-exchange.md). There is no optional tenth field in this profile. Serialize using [the repository canonical encoder](../df-session/ENCODING.md).

| Column | Accepted vocabulary |
|---|---|
| `pool_id` | Unique string matching the ordered base roster |
| `verdict` | CONTINUE, PARK, RETIRED, DESK, PRIOR |
| `q` | Numeric 0, 0.25, 0.5, 0.8 or 1 |
| `completeness_tag` | bound, sieve, sampled or n/a |
| `margin_statistic`, `margin_threshold` | Both null for exact measurements, both finite numbers for a statistical comparison |
| `evaluator_family` | ENUM, SIEVE, OPT, ALG, SIM, SDP, DP, GRAPHON, QEC, TDA, OTHER, DESK |
| `framework_version` | fw-2026-12-09-r2 |
| `artefact_ref` | Reviewed relative reference under `artifacts/` or `modules/` |

PARK and RETIRED require a substantive completeness tag. SIM accepts sampled or n/a. DESK requires n/a in the native vocabulary and is held at the run gate because the numeric exchange profile cannot represent an unscored desk observation. Historical aliases receive no automatic rewrites. A native shape check by itself grants no authority.

## Bind the context independently

[submission-contexts.json](engine/submission-contexts.json) is base-only configuration. Its synthetic example is an inert format reference. The manifest digest covers canonical JSON without the framing LF. The output digest covers every byte of `exchange.jsonl`, including the final LF. The cohort digest covers the canonical array of IDs in row order. The trusted member list additionally fixes each family and measurement kind. The [manifest validator](engine/manifest.mjs) checks the underlying context and permitted declarations.

For a future reviewed context, independently verify the source, scope, exposure, controls, cohort and public clearance. Prepare one distinct entry on the trusted base with the reviewed manifest digest, trust record, output pin and complete ordered member list. Review those bytes independently of the proposed submission. Never compute the trusted record from a contributor's declaration. No such research entry is included here. Supported archive shapes alone cannot make a submission eligible.

## Exercise the positive path

From the repository root, the following prints the two expected byte counts in memory. The tests also exercise a temporary directory, reject a self-rehashed change and check that invalid content is never echoed.

~~~sh
node --input-type=module -e "import {syntheticSubmission} from './modules/df-workspace/engine/registry-validator.mjs'; for (const [file, bytes] of Object.entries(syntheticSubmission())) console.log(file, bytes.length)"
~~~
