# Reviewed Python tools

Use the [host runner](engine/python-runner.mjs) only inside an administered, stationary installation. These profiles constrain startup, resource use and logging. The process can still read host files and reach the network. Route untrusted bundles through a separately verified [placement](PLACEMENT.md) or keep them held.

| Profile | Interpreter flags | What to provision |
| --- | --- | --- |
| `stdlib-strict` | `-I -S -B -X utf8` | Trusted base executable, no site packages. |
| `venv-pinned` | `-I -B -X utf8` | An isolated environment created with `python -I -B -m venv --copies --without-pip <directory>`. Use independently reviewed offline dependencies only. |

The [CPython startup options](https://docs.python.org/3.12/using/cmdline.html) and [environment layout](https://docs.python.org/3.12/library/venv.html) are checked again inside the launched process. The venv must disable system site packages and refer to the same base. Lock all directory entries and file contents, including any installed wheels after extraction. Linked files, startup hooks, path configuration files, extra files and changed installations fail closed. The host OS, shared libraries, base standard library and the kernel checkout remain part of the trusted installation. Changing the interpreter path changes the binding. A lock identifies bytes and cannot establish their safety.

## Bind a utility

Pass a real absolute CPython executable as `base` and, only for the second profile, the real absolute environment directory as `venv`. Provision both in a restricted location. Run `describePython({base, profile, venv})` on the staging machine. Preserve the approved `lock_sha256` in a separate release record. Review the script and its dependencies and pin `script_sha256` from the exact file bytes. Verify the checkout independently before loading this module.

~~~js
import { runTrustedPython } from './engine/python-runner.mjs'

export async function checkedTool(approved, input) {
  const out = await runTrustedPython({
    ...approved, input, trust:'reviewed-host-tool',
    timeoutMs:5000, maxOutputBytes:65536, memoryMiB:256
  })
  if (!out.ok) throw new Error(out.reason)
  return out.stdout
}
~~~

The trusted caller supplies `base`, `profile`, optional `venv`, `lock_sha256`, absolute `script` and `script_sha256`. The script reads at most 1 MiB on stdin and runs in a disposable working directory with thread counts fixed at one. A successful return still needs an independent output check. Raw stderr and partial output on failure are discarded. The [fixed example](engine/manifest.mjs) has its own script and dependency pins. Never approve a runtime or a script merely because the source supplied a matching hash.

## Containment limits

Windows uses a [Job Object](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) with a non-inherited kill-on-close handle, a job commit limit, eight-process ceiling and a primary child working-set poller. A failed attachment prevents launch. This is `WINDOWS_JOBOBJECT_DEGRADED`. A working-set sample is not an aggregate peak measurement. Other trusted hosts use a process group with TERM and a 1.5 second grace before KILL on timeout. They report `DEGRADED_DEV_HOST` and apply no native memory ceiling. Use the isolated placement for enforced cgroup limits. A detached descendant on an untrusted host is outside this guarantee.
