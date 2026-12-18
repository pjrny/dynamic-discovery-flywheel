# Offline run manifest v1

[The manifest module](engine/manifest.mjs) validates a closed provenance record
against an independently reviewed context. It does no file I/O, launches no code
and never approves evidence. A successful receipt has `valid: true`,
`admission: false` and `activation: false`. Invalid input throws.

Run `node --test tests/manifest.test.mjs` from this directory on Node 24.
The [tests](tests/manifest.test.mjs) generate every record, including the
archive-shaped negative controls.

## Trusted caller procedure

1. Independently review the release files, exact cohort membership, execution
   locks, evidence class, model information and public suitability of every
   included digest. Obtain the approved public artifact's SHA-256 from a
   trusted source. Keep the review object outside the submission.
2. Call `buildManifest(input, trusted)` to construct a document or
   `validateManifest(value, trusted)` to verify an existing document and
   receive its `manifest_sha256`. Use the strict [canonical JSON
   functions](../df-session/ENCODING.md) for every object digest. Manifest
   digests exclude the framing newline. For a file, decode strict UTF-8 and
   remove exactly the required final LF before calling `parse`. Do not trim
   or parse permissively.
3. Check the actual bytes of `exchange.jsonl` against the approved output
   digest, including any newlines. Separately verify the exchange schema,
   membership and content. The manifest validator cannot inspect those bytes.

The builder input contains every manifest field except the generated
`schema`, `isolation_tier` and `independence_sha256`. Let `context` be the input
without `outputs`. The trusted object has exactly these keys.

| Field | Requirement |
| --- | --- |
| `schema` | `ddf-public-review/v1` |
| `context_sha256` | Canonical SHA-256 of the independently approved context |
| `outputs` | Exactly one key, `exchange.jsonl`, with the approved raw byte digest |
| `evidence_class` | `control` or `archive`, matching the context |
| `independence` | Null or the separately verified custody record described below |

Never construct the review by hashing untrusted submitted fields. The helper
`manifestFixture(outputs)` generates a synthetic singleton for tests. Its
default artifact digest is a placeholder. A static test admission check must
derive expected bytes from its own fixed fixture.

## Fields and source mapping

The wire schema is `ddf-run-manifest/v1`. The nine provenance coordinates are
`commit_sha`, `framework_version`, `registry_sha256`, `assumption_profile_sha256`,
`domain_pack_sha256`, `variant_id`, `stamina_profile`, `isolation_tier` and
`models_by_role`. The stamina field is the digest of the reviewed profile.
Additional pins distinguish taxonomy, axioms, implementation, runtime, method,
evaluator, controls, scope and run. `locks_verified` must be true.

| Public source | Bound fields |
| --- | --- |
| `modules/df-core/original.json` | `authority_sha256`, original commit and framework version |
| `pool/pool.jsonl`, `pool/clusters.jsonl` | `pool_sha256`, `clusters_sha256` |
| `docs/governance-v2-enacted.md`, `docs/risk-reward-layer.md` | `governance_sha256`, `rubric_sha256` |
| `modules/df-variants/engine/variant-adapter.mjs` | Domain digest constant and supported fixed/adaptive variant names |

The original commit identifies the pinned native edition. A distinct
`implementation_sha256` identifies the reviewed implementation. The validator
checks constants from the public snapshot. The caller must check source bytes
and actual runtime provenance. Historical records with unresolved coordinates
stay outside this profile. Never substitute a newer registry or assumption set.

Controls use a single synthetic member and the synthetic offline sandbox.
Archive metadata is restricted to named 100, 128, 191 or 600 member contracts
and listed network-isolated modes. The host authenticates the membership hash
and sandbox evidence. Archive metadata does not establish a new run or lift
an exchange hold.

## Isolation

Six role slots are mandatory. Unused slots are null. Used slots contain
only approved family, checkpoint and provider digests. Zero or one family
receives the conservative single-model tier. Heterogeneous classification
requires distinct families, checkpoints and providers. Ambiguous combinations
are held. Digest labels cannot establish identity by themselves.

Independent instance classification requires an externally verified record
with two distinct host commitments, two distinct operator commitments, a
receipt digest and a subject digest over the canonical array
`["ddf-run-manifest/v1", context_sha256, outputs]`. Only the record digest
appears in the manifest. The host must authenticate the evidence and ensure
each digest is cleared for sharing. This tier never automatically qualifies
a record for independent comparison. Additional text, paths, model settings,
raw inputs and arbitrary artifact names are excluded.
