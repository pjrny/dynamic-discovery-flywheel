# Separate runner and builder workspaces

Start with a trusted copy of this release and choose two **new sibling directories** outside the checkout. Use Node 24.19 or later in the 24 series and Python 3.11 or newer. Run from the repository root.

~~~sh
node modules/df-workspace/scripts/project-workspace.mjs --role runner --out ../df-runner
node modules/df-workspace/scripts/project-workspace.mjs --role builder --out ../df-builder
node modules/df-workspace/scripts/project-workspace.mjs --role runner --out ../df-runner --verify
node modules/df-workspace/scripts/project-workspace.mjs --role builder --out ../df-builder --verify
~~~

Verify from the trusted source before running any file in a copy. The verifier reconstructs the expected tree from fixed inputs. A changed inventory alone cannot approve a modified file. Preserve the digest separately. Work on a stationary, access-controlled copy. A file verifier does not isolate processes or protect against concurrent writers.

| Output | Intended reader | Contents |
| --- | --- | --- |
| Runner | Subject-aware coordinator | 600 native titles, 12 family assignments by class, K3 hold, replay checks, five policy adapters, the disabled custom adapter contract and empty output templates |
| Builder | Implementation reviewer | Same runner content with separate policy tests, design notes and a simulated replay |
| Optional [encrypted archive](SEAL.md) | Separate custodian | The 211 historical files. Never place the archive or its key in either output. |

A runner contains names and case IDs. **Do not hand it to blind participants.** Use the [host handoff interface](../df-session/VAULT.md) in a separate process for minimal opaque packets. A recipient who already saw the public archive is exposed. Repackaging cannot restore independence.

## Reproduce the boundary

The [native inventory](registry/native-index.json) records the original 307-file Git snapshot at `ea91f118396c79199bc4e954ff6f593dbc3d37f8`. The [source allowlist](registry/projection.json) independently pins the much smaller subset read by the projector. The historical root README has since changed. Neither role imports it.

| Original group | Files | Treatment |
| --- | ---: | --- |
| Quick Sweep outputs | 26 | Exclude |
| Scripts containing historical parameters | 9 | Exclude |
| Other results, solver outputs, beliefs and queue state | 176 | Exclude |
| Specification documents, problem and pool descriptors, core harness, defaults, skeletons | 96 | Candidates only. Rebuild the minimum needed from reviewed fields and templates. |

The check rejects every restricted path and every complete nonempty restricted payload even under a different name. Five empty results share a digest with empty placeholders. Only the named placeholders are allowed. No raw output directory, prior belief, verdict, queue, evaluation pointer, pool note, individual tag or source document is copied. Defaults retain only family and rule. The derivative roster has its own identity. The original [domain pack](../df-packs/README.md) remains separate and contains historical notes.

## Verification and submissions

From either verified output, run `node ddf.mjs verify` and `python -I -B -S harness/check.py`. Expect matching inventory digests and no jobs. The builder includes [replay and adapter checks](templates/builder/builder-docs/adrs/001-separation.md). From the trusted repository root use `node --test modules/df-workspace/tests/*.test.mjs`. OS-dependent tests report unavailable platform features separately.

[Run manifest](MANIFEST.md) · [Data-only submission gate](ADMISSION.md) · [Role projector](scripts/project-workspace.mjs)

A proposed run occupies exactly `submissions/<run_sha256>/` with only `run-manifest.json` and `exchange.jsonl`, both new, non-executable regular files. No unrelated change may accompany it. The [Git reader](scripts/check-pr.mjs) accepts two full commit IDs in a trusted Git checkout. It inspects raw tree changes and reads two bounded blobs by object ID. It never checks out the proposed revision. The approved synthetic format control is the sole configured context. Approval of a new scientific context is a separate base change.

Use the trusted base revision for the gate and its tests. A proposed change to a workflow or gate needs independent code review. A workflow result alone never proves branch protection, provenance, unexposed participants, release rights, mathematical validity or ledger admission.
