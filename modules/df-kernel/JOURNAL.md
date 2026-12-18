# Manifest-bound execution journal

The optional [SQLite journal](engine/journal.mjs) stores small execution receipts under one validated manifest. It has no dispatcher, scientific scoring, network transport or admission authority. Use Node.js 24 and a private local directory owned by a single trusted coordinator. Run the [synthetic tests](tests/journal.test.mjs) from this module.

```sh
node --test tests/journal.test.mjs
```

## Record and resume

Pass the `manifest_sha256` returned by the [manifest validator](../df-workspace/engine/manifest.mjs). The journal checks the binding. The caller verifies provenance, eligibility and receipt semantics before writing. Keep inputs, identifying metadata and secrets out of these plaintext records.

```js
import { openJournal } from './engine/journal.mjs'

async function record(path, validated, expected, id, receiptDigest) {
  const j = openJournal({ path, manifestDigest: validated.manifest_sha256, expected })
  try {
    const ack = j.append({ id, payload: { receipt_sha256: receiptDigest } })
    const anchor = await j.checkpoint()
    return { ack, anchor }
  } finally {
    await j.close()
  }
}
```

Use a stable opaque ID for each logical operation. IDs start with a letter or digit and use up to 128 ASCII letters, digits, underscores, dots, hyphens or colons. The payload must be an object in [canonical JSON](../df-session/ENCODING.md) of at most 65,536 UTF-8 bytes. If present, its top-level `manifestDigest` must match the journal binding. An identical retry returns the original sequence and hash with `duplicate: true`. Conflicting content for an existing ID throws. The caller owns idempotency of any separate computation or external effect.

* Save the returned `{ manifestDigest, count, head }` anchor independently of the database. Pass it as `expected` on reopen. A longer verified chain with that prefix can resume. A missing journal, shorter history or different prefix fails. With no anchor the API can initialize a file or check internal consistency only.
* `j.lookup(id)` returns a detached record or `null`. Check it before dispatching work. `j.verify()` scans the schema, SQLite integrity and every link. Genesis binds the manifest and has sequence zero. Each SHA-256 digest covers the format, sequence, predecessor, ID and canonical body. SQL triggers reject edits, deletions, replacements and sequence gaps.
* `await j.checkpoint()` verifies the chain and truncates the WAL. During a checkpoint an append throws `journal-checkpoint-active`. Await that checkpoint before retrying. Failed checkpoints block further writes and surface on close. Always await `j.close()`.
* To restore a closed journal into a **new** file, call `await restoreJournal({ source, path, manifestDigest, expected })` from the same module. Restore requires the exact trusted tip. SQLite copies the source to a fresh staging file, reopens and checks it, flushes the file and renames it into place. Linux also syncs the parent directory. Keep the source until recovery is verified. A live main file alone can omit committed WAL pages.

## Locking and timing

The event database uses WAL, full synchronous commits, foreign keys and a 5,000 ms busy timeout. Inspect them with `j.settings()`. An empty SQLite ownership marker beside each file holds an exclusive OS lock with no long-running transaction. Leave the marker in place. The OS releases its lock on process exit.

The coordinator serializes appends and performs canonicalization, hashing and duplicate checks before beginning the write. The write transaction checks for outside changes, inserts one row and commits. No user callbacks or external work run inside it. `transaction_ms` measures elapsed time from before lock acquisition through commit. An identical retry opens no transaction and reports zero. The test prints one observation against the sub-2 ms target. Lock contention, storage latency and WAL maintenance can exceed that target.

## Optional Linux tmpfs

Call `await openTmpfsJournal({ path, tmpfsPath, manifestDigest, expected })` explicitly. Use a fresh `tmpfsPath` on Linux tmpfs and a separate durable `path` on a supported local ext, XFS or Btrfs filesystem. Existing volatile files are left in place for recovery. Unsupported mounts fail closed. The ordinary `openJournal` uses the storage supplied by the caller.

The volatile writer initializes or restores from a verified disk snapshot and schedules SQLite backup every 60 seconds. Explicit checkpoints and clean close also back up to disk. Replacement requires a verified new snapshot and an unchanged previous disk tip. A successful close removes the volatile database. A failed backup retains the working file for investigation. The timer does not keep the process alive. A crash, busy event loop or insufficient disk space can cost every change since the last successful backup. Checkpoint before relying on a receipt. The Linux test runs only with both supported filesystems available.

## Trust boundary

Use simple `.sqlite` names in real, access-controlled directories. The module checks links and SQLite sidecars and rejects group or world writable parent directories on POSIX. Use private ACLs on Windows. Keep the directory free of other writers, remote mounts, untrusted files and path substitutions. Filesystem type checks cannot prove physical durability or free space. The hash chain detects inconsistency against a trusted anchor. It offers neither confidentiality nor authentication of a newly supplied history.
