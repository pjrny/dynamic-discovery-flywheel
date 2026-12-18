# Local Python placement

[Sandbox transport](engine/sandbox-transport.mjs) accepts reviewed, digest-pinned Python bundles on explicit calls. Importing the module starts nothing. A successful receipt describes execution only. It grants no scientific admission or permission to dispatch more work.

## Caller contract

A trusted caller obtains expected digests and exactly one runtime pin from its independently approved inventory. Computing expected digests from the submitted bundle would defeat this check. Keep untrusted requests away from the host API. Never accept a job's choice of interpreter, container image or allowlist as approval.

```js
import { runSandboxedPython } from './engine/sandbox-transport.mjs'

// The host supplies reviewedPins, approvedImageId and the named file bytes.
const result = await runSandboxedPython({
  files: { 'main.py': scriptBytes, 'data.csv': dataBytes },
  digests: reviewedPins,
  entry: 'main.py',
  input: Buffer.alloc(0),
  backend: 'docker',
  image: approvedImageId,
  timeoutMs: 10000,
  memoryMiB: 256,
  maxOutputBytes: 65536
})
if (!result.cleanupVerified) throw new Error('check local runtime before continuing')
if (!result.ok) throw new Error(result.reason)
```

Use flat filenames and Node Buffers. The digest map has the same keys as the file map and bare lowercase SHA-256 hex values. The entry must be a `.py` file. Other allowed suffixes are `.txt`, `.json`, `.jsonl`, `.csv`, `.tsv` and `.toml`. The transport stages a temporary snapshot of up to 32 files totaling 4 MiB. The mounted directory also contains the transport's `.pins` map. The strict interpreter excludes the working directory from module search.

| Limit | Default | Accepted range |
| --- | --- | --- |
| Wall time including setup | 10 s | 100–60,000 ms |
| Memory | 256 MiB | 128–2,048 MiB |
| Combined stdout and stderr | 64 KiB | 1 byte–1 MiB |
| Standard input | Empty | 0–1 MiB |
| CPU quota, task count and swap | One CPU, 64 tasks and zero swap | Fixed |

The guard checks CPython 3.11 or later, isolation flags, non-root identity, effective capabilities, no-new-privileges, network interfaces, read-only root and work mounts, and the pinned file bytes. It sets a secondary alarm and executes the named entry with `-I -S -B -X utf8`. OpenBLAS, OMP, MKL and NumExpr each receive a one-thread limit. Memory enforcement uses cgroup v2. System mounts such as `/dev` can have their own permissions.

## Placements

| Backend | Runtime pin | Host requirements |
| --- | --- | --- |
| `bwrap` | `pythonSha256` for `/usr/bin/python3` | Non-root Linux with a user systemd manager, delegated cgroup v2 controllers, bubblewrap with unprivileged namespaces and a compatible merged library layout |
| `docker` | `image` as the full local image ID `sha256:<64 lowercase hex digits>` | A trusted local Linux container engine on Linux, macOS or Windows with read-only bind mounts, private cgroup v2 and a reviewed image providing `/usr/local/bin/python3` |
| `auto` | One of the above | Selects by pin only. A failure never retries through another backend. |

On Linux the trusted host checks the transient scope's memory, swap, process and CPU limits before entering bubblewrap. The guest receives the interpreter and read-only system libraries, a private PID and network namespace and the isolated work directory. The interpreter digest covers the executable. The operating system, host libraries and installed launch tools remain trusted dependencies.

Docker uses the standard Linux socket, the Docker Desktop user socket on macOS or the Windows local engine pipe. It passes an empty configuration directory and disables image pulls. Use a minimal reviewed image without extra volumes, embedded secrets or helper processes. The container checks effective cgroup limits before running the bundle. Only the temporary work folder is bind-mounted. A stopped container is created first and the launcher attaches to its exact ID.

## Interpreting results

Malformed requests reject with `TypeError`. Missing placement or failed checks return `ok: false`, `sandbox_mode: "DEGRADED_DEV_HOST"` and empty output buffers. No host fallback runs. Keep degraded development work limited to separately trusted fixtures. [The host runner](engine/python-runner.mjs) is a separate explicit API.

Success reports `bwrap-net-off` or `container-net-off`, the process exit code and two output Buffers. The caller must independently validate any output. Timeout and combined output overflow trigger termination, a 1.5 second grace period and forced cleanup. The launcher checks scope inactivity or container removal and deletes the temporary bundle. `elapsedMs` includes cleanup and may exceed the requested time. If `cleanupVerified` is false, hold further local dispatch and inspect the runtime. `executionReason` retains the original failure when cleanup also fails. A host crash or abrupt controller termination can leave artifacts and requires separate operational recovery.

## Test scope

Run `node --test tests/placement.test.mjs` with Node 24. The suite intercepts all subprocess and signal calls. It checks request rejection, command construction, local endpoints, file staging, guard acknowledgment, timeout, output limits and cleanup. These tests provide no live isolation attestation. Validate each target host separately with inert controls for network denial, read-only mounts, cgroup enforcement and process-tree cleanup before depending on it. Native Windows Job Objects and virtual environments belong to the trusted host profile. This transport does not start WSL, install tools or provision a runtime.
