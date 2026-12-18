# Offline GPU and HPC receipts

[The protocol stub](engine/remote.mjs) exercises an issuer, a worker and a journal writer with one synthetic arithmetic control. The labels `gpu` and `hpc` select the intended target. Everything runs in memory on Node.js 24. The module has no transport, scheduler, command interpreter, model, file access or hardware interface.

Run the [tests](tests/remote.test.mjs) from this module directory.

```sh
node --test tests/remote.test.mjs
```

## Try the complete exchange

```js
import { syntheticRemoteFixture, verifyRemoteReceipt } from './engine/remote.mjs'

const seen = new Set()
const { task, receipt, trusted } = syntheticRemoteFixture('gpu')
const event = verifyRemoteReceipt(task, receipt, trusted, seen)
```

The fixture generates two transient Ed25519 key pairs and uses a fixed clock. Its second argument accepts a separately validated synthetic manifest digest. The default is a test digest. Fixture trust is suitable only for this demonstration.

For an independently constructed exchange, the trusted controller calls `createSyntheticRemoteTask(target, manifestDigest, issuerPrivate, worker, issuedMs)` and stores the returned `id` and `task` together. Use a fresh task for a distinct authorization and reuse the original bytes for a retry. Only the signed task bytes would cross the boundary. Keep both private keys isolated.

Supply `trusted` independently of the two wire frames.

| Field | Controller source |
| --- | --- |
| `issuer`, `worker` | Distinct pinned Ed25519 public KeyObjects |
| `manifestDigest` | SHA-256 of the reviewed synthetic run manifest used to open the journal |
| `taskId` | Stored content address from the issued task |
| `nowMs` | Trusted integer Unix time in milliseconds at verification |

The controller owns context validation and withdrawal. Refuse withdrawn tasks before verification. A digest alone cannot establish which inputs were approved.

## Wire contract

Each frame is a canonical UTF-8 [controller JSON](../df-session/canonical.mjs) object containing only `body` and `signature`. The cap is 2,048 bytes per frame. Use an unshared Uint8Array or Buffer with no BOM or trailing newline. Sign the canonical body bytes directly with Ed25519 and encode the 64 signature bytes as lowercase hex. Key fingerprints use SHA-256 of DER SubjectPublicKeyInfo. All other digests use the controller function `sha` on the indicated JSON value.

* The issuer signs `df.remote-task/1`. Its address is `sha(body)`. The fixed template binds both key fingerprints, manifest, target, 128-bit nonce, issue time, expiry, limits and the two fixture pins. The pins are `sha(['df.synthetic-input/1', 2, 3])` and `sha(['df.synthetic-control/1', 'sum', 'exact-integer'])`.
* The worker signs `df.remote-receipt/1` with fields `schema`, `taskId`, `manifestDigest`, `workerDigest`, `outputDigest`, `controlsPassed`, `startedMs`, `finishedMs` and `measurements`. The sole accepted answer digest is `sha(['df.synthetic-output/1', 5])` and the control flag must be true.
* The verifier enforces `issuedMs <= startedMs < finishedMs <= nowMs < issuedMs + 90000`. Measurements are integers. The interval must equal `wallMs` and last at most 30,000 ms. Aggregate `computeMs` must be positive and at most twice the interval, capped at 60,000 ms. `spendMicroUsd` must be zero. Extra fields fail closed.

## Journal boundary

A successful call returns a frozen `{id, payload}` with the task address, receipt digest, manifest digest, pins, times and signed measurements. The verifier records the task ID in the caller's Set only upon success. A failure throws `remote-held` and leaves the Set unchanged. Re-signing a different observation for the same task cannot bypass that Set.

Use a single trusted writer. Compare `event.payload.manifestDigest` with the journal's verified manifest digest before calling `journal.append(event)`. Retry a failed append with the retained event. After restart use durable task IDs or the journal's unique ID check for replay protection. Identical observations yield the same record even when verified later within the window. A conflicting observation must stay held. The Set alone provides no cross-process coordination.

A signature authenticates the worker's report. It cannot establish hardware use, actual cost, independence or scientific validity. All measurements here are simulated. Both activation and admission remain false.
