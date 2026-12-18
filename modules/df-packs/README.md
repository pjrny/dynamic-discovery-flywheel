# Review a domain pack

Reconstruct the original 600-row input and check [five arithmetic controls](MATH.md) locally. From the repository root with Node 24, choose an unused directory under an existing parent.

~~~sh
node modules/df-packs/engine/domain-pack-loader.mjs create-math math-open-fw-2026-12-09-r2
node modules/df-packs/engine/domain-pack-loader.mjs inspect math-open-fw-2026-12-09-r2 a751b376fb5bc39774a25b674fc4aeda65baca90f2a4a42c145d19bb858a5e26
node --test modules/df-packs/test-math.mjs modules/df-packs/tests/domain-packs.test.mjs
~~~

Expect 600 rows, one mandatory K3 hold, five passing **control pairs** and zero jobs or scores. The generator uses symlink-free copies of the [original pool and clusters](../df-domain/README.md) and checks the original source binding. The derived manifest preserves its parent digest. A different control suite gets its own digest. It cannot silently revise the historical roster.

## What the receipt means

`domain_pack_sha256` hashes canonical JSON mapping each relative file path to its SHA-256 digest, including `pack.json`. Member bytes are UTF-8 with CRLF converted to LF and a final newline. The manifest itself pins every other file. Scratch directories named `.local` and `__pycache__` are ignored. An expected digest must come from a separate trusted release. An inspection without one reports `pinned: false`. See the [controller encoding](../df-session/ENCODING.md).

`loadDomain(path, expected)` returns a coordinator receipt, local records and `opaque()`. The record hashes cover the exact UTF-8 field value and the complete line without the terminator. The native roster provides titles, so `statementKind` is `title-only`. A title is insufficient for statement fidelity. The optional shape preview returns fresh random handles with no links, names, hashes, outcomes, notes or family labels. Its length reveals cohort size. Keep all outputs with the coordinator. No routing, independent custody or case certification is implied.

## Bring a new review domain

Use a frozen, trusted local copy outside the tracked tree. Work on a separate ID, keep the parent digest, set `roster` to `review-statement` and use a three-part version. The [example in the tests](tests/domain-packs.test.mjs) builds a one-question pack and rehashes its members.

| Member | Contract |
| --- | --- |
| `pack.json` | `df.drop-in/1`, exact member hashes, positive count, unique holds, family to measurement class mapping and both activation flags false |
| `pool.jsonl` and `clusters.jsonl` | Canonical rows with `id, statement, note` and `id, family` respectively. Exactly one of each per ID. Use a new context for every changed question. |
| `assumptions.json` | Acyclic parent links, explicit requirements, no default premise and no historical inference |
| `controls/*.json` | Canonical objects or JSON with two-space indentation. Pin expected passes and known failures separately. |
| `evaluators/index.json` | Enumerate fixture stems and any inert Python source stems. Execution stays false. |
| `backprop_spec.json` | Named references with source digests, guards and matching holds. Neither automatic changes nor ledger writes are allowed. |

Only the exact built-in arithmetic suite runs during native inspection. An extension receives `controls: null`, even if its files are internally consistent. A trusted host must separately verify its own checker and evidence. The loader never imports code from a domain, follows document references or treats a self-reported pass as a certificate. Keep the copy quiescent during verification. This file validator does not sandbox concurrent writers.
