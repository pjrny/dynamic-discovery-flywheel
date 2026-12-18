# Split vault, version 1

Node 24, built-ins only. The trusted host owns the key, the context and the encrypted lookup table. **Send only `packet` to the blind worker.** A worker needs no vault code. This module has no persistence, network, environment, command-line key handling or dispatch. Run `node --test test-vault.mjs` for synthetic checks.

## Host API

All four exports are synchronous. Pass a 32-byte Node `Buffer` held in trusted host memory, without shared backing storage. Use unpredictable, dedicated keys and separate them by trust boundary. Never put key bytes in arguments to a process, files, logs, packets or source code. The caller manages key generation, retention, rotation and disposal. Loss of the key makes recovery impossible.

Use a trusted, separately retained 64-character lowercase hexadecimal context digest. Bind the intended purpose, run, recipient, version pins and a fresh issuance identifier in the host's unambiguous context encoding. Never take the expected context from the worker.

| Function | Output |
|---|---|
| `seal(key, payload, context)` | Compact JSON envelope string for an object |
| `unseal(key, envelope, context)` | Authenticated JSON object |
| `handoff(key, references, context)` | Object with a minimal `packet` and a host-only `envelope` string |
| `openHandoff(key, packet, envelope, context)` | Authenticated array of `{handle, type, id}` in packet order for the host |

This example keeps both sides local. Only the serialized packet is appropriate for a screened blind channel.

```js
import {randomBytes} from 'node:crypto'
import {handoff, openHandoff} from './vault.mjs'

function syntheticRoundTrip(context) {
  const key = randomBytes(32)
  try {
    const {packet, envelope} = handoff(key, [
      {type: 'case', id: 'toy-1'},
      {type: 'control', id: 'toy-2'}
    ], context)
    const wire = JSON.stringify(packet)
    const rows = openHandoff(key, JSON.parse(wire), envelope, context)
    return rows.length === packet.items.length
  } finally {
    key.fill(0)
  }
}
```

Supply 1 through 128 references with exactly two fields each. A type is one of `case`, `method`, `premise`, `control`, `evaluator`, `artifact`, `scope`, `measurement`. An ID matches `^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$`. Each type and ID pair must be unique. A packet contains `schema` equal to `df.blind/1` and an `items` array of `{handle, type}` only. Each call creates random 128-bit lowercase hex handles and shuffles the references. The host should retain the issued packet and compare it exactly in sequence using `openHandoff`. No result, score, label, source ID or prior state is a packet field.

The type mix and count remain visible. Withhold identifiable combinations or small groups. The mapping does not authenticate a worker response or prevent repeating an unchanged packet. Check response shape and issued handles separately, bind responses to an authenticated channel, and track consumed issuance IDs outside this module. No result is admitted by decryption.

## Wire contract and limits

The envelope is compact UTF-8 JSON produced by `JSON.stringify` in this exact field order. Preserve the string intact.

| Field | Encoding |
|---|---|
| schema | `df.vault/1` |
| alg | `A256GCM` |
| nonce | Fresh random 12 bytes |
| ciphertext | Encrypted object, 2 through 65,536 bytes |
| tag | 16 bytes |

The three binary fields use unpadded canonical base64url. AES-256-GCM authenticates the ASCII sequence `df.vault/1`, `A256GCM`, purpose and context separated by single NUL bytes with no trailing delimiter. The context stays outside the envelope. Purpose is `payload` for ordinary objects and `handoff` for the internal `{rows}` mapping. These formats reject cross-use. Opening fails with `Vault verification failed` on bad framing, key, context, tag, purpose or packet. Discard the failed input without a plaintext fallback.

Use ordinary JSON objects with compact UTF-8 output at most 65,536 bytes, up to 8,192 visited values and depth 24 from root depth zero. The envelope string limit is 88,000 characters. Payloads exclude sparse arrays, custom prototypes, accessors, symbols, proxies, hidden fields, malformed Unicode, unsafe integer values, negative zero, nonfinite numbers and keys `__proto__`, `constructor`, `prototype`, `toJSON`. Use decimal strings when integer precision exceeds JavaScript's safe range.

The host must isolate memory and trusted code. JavaScript may retain serialized plaintext in memory. Clearing a caller-owned key after use does not guarantee erasure of process memory. Envelope size reveals approximate plaintext size. Keep envelopes on the trusted side.
