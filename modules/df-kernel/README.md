# Execution kernel 1.0.0

This module checks how an operation starts, stops and resumes. The example processes **one existing format fixture** through a reviewed Python tool and verifies a generated signed return. It does not run any of the 600 research problems. All records are operational controls and carry no admission authority.

From the repository root use Node 24.19+ in the 24 series and CPython 3.11+. Choose a trusted installation with `DDF_PYTHON` or use `python` on Windows and `python3` elsewhere. No package installation or account is needed.

~~~sh
cd modules/df-kernel
node example.mjs
node --test tests/kernel-sandbox.test.mjs
node --test tests/*.test.mjs
~~~

Expect `checked`, three events, a verified resume, a suppressed duplicate and zero research jobs. The example makes a fresh temporary journal and discards it on exit. The optional `--ramdisk-dir` argument selects an existing Linux tmpfs directory. The example also needs a supported disk-backed temporary directory. See the [journal requirements](JOURNAL.md).

## Follow the example

1. [Describe the control](engine/manifest.mjs). The [shared manifest](../df-workspace/engine/manifest.mjs) pins the original edition, domain, assumption profile and reviewed synthetic exchange. The new binding separately hashes the implementation, Node version, execution limits, optional selection digest, Python lock and test bytes. This keeps the existing exchange and its provenance intact. A changed selection, environment or implementation requires a different execution journal.
2. With trusted code and a separately approved binding digest, open a fresh journal. Before running the [Python serializer](harness/jcs.py), save the reservation. Compare the exact output to both the [Node encoder](engine/jcs.mjs) and the approved fixture digest. Preserve a failure as held. On resume a reservation with no completion is reported as interrupted and never automatically retried.
3. Check a [signed return](REMOTE.md) with a second role and the same execution digest. Save the [checkpoint](JOURNAL.md) independently. Close, reopen with that checkpoint and retry the same signed return. It resolves to the original event. Changed content under the same ID fails.
4. Keep this smoke test separate from research. Its local trust anchors and generated signing keys test the protocol. They cannot establish independent participants or hardware execution. The public PR workflow continues to accept only its existing reviewed format example.

## Select an execution boundary

| Input | Interface | Limits |
| --- | --- | --- |
| Reviewed, digest-pinned host utility | [Host profiles](PYTHON.md) | Network and the operator's file permissions remain available. Never send generated or untrusted scripts here. |
| Approved strict bundle for isolated execution | [Placement transport](PLACEMENT.md) | Requires a separately provisioned and tested host. No automatic network, download or host fallback. |
| Signed remote control | [Remote verifier](REMOTE.md) | Offline verification of a fixed challenge. The database stays on the coordinator. |
| Existing protected research | Keep its current pause and authority rules | No solver, training, model session, scheduler, promotion or result publication is enabled. |

## Interchange

The two adapters share the [controller encoders](../df-session/ENCODING.md). Use `parse` on size-bounded JSON text for binary64 ingestion, including escaped duplicate-key detection. Use `parseCanonical` or Python `parse_canonical` for an already canonical string. `canonicalFile` and `canonical_file` accept strict UTF-8 bytes and produce canonical bytes with one final LF. The digest of a framed file includes that LF. Signed controller records still use the stricter existing number policy. Preserve exact large integer identifiers as strings. The [interoperability tests](tests/kernel-sandbox.test.mjs) sample binary64 bit patterns, UTF-16 ordering and invalid inputs. They do not certify every runtime against [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html).

## Validation scope

The test suite includes an actual disposable interpreter environment and a short-lived subprocess tree. The placement tests substitute local fixtures for external commands. Test the real Linux or container environment separately before relying on it. A single transaction timing cannot guarantee a latency ceiling. The historical companion suite has its own acceptance gate.
