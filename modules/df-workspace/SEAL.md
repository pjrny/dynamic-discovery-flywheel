# Optional authenticated archive

**Private host only.** Keep the archive, key, host receipts, sealing code,
tests and index outside every projected workspace. The inputs are public
reference files excluded from the working surface. Encryption cannot make
already published information private.

[The host module](engine/seal.mjs) has two synchronous functions and no CLI.
It never creates keys, stores them in a file or accepts them through a command
line. A trusted caller provides its own 32-byte random key as a Node Buffer in
memory and manages custody, backup and disposal separately. Never place a key
in arguments, environment variables, logs, repository files or projections.

- `sealArchive(key, sourceRoot, outNewDirectory)` requires an immutable source
  and a separate, new destination directory under an existing private parent.
  Supply absolute paths without traversal or linked components. The function
  reads only the pinned index and the three categories beginning with
  `deny-`. It checks sizes and SHA-256 before encryption. If original bytes
  fail, only CRLF-to-LF conversion reproducing the exact pins is allowed.
  A successful seal includes an authenticated readback.
- `verifyArchive(key, directory)` checks the fixed format, authentication
  tag and every member digest in memory. It never extracts files. Both
  functions return aggregate counts, hashes and host protection status.
  Errors throw `archive-held` without returning keys, source paths, member
  data or partial receipts. A failed write can leave a new directory with
  incomplete ciphertext. Quarantine that directory and use a fresh path.
- Save the authenticated receipt separately. Compare `archive_sha256` with
  that trusted receipt when checking the exact sealed instance. A valid
  alternate sealing of the same content has a different ciphertext digest.

## Format and integrity

The [public reference index](registry/native-index.json) is pinned by SHA-256
in the module. Exactly 211 selected records total 3,836,207 bytes, including
five empty members. Their sorted paths and fixed lengths define unambiguous
offsets. The module concatenates canonical member bytes in memory. It never
writes plaintext files.

The only output file is `archive.gcm`. An eight-byte format marker
(`DFSEAL1` and a zero byte) and the 32-byte binary index digest form the
authenticated prefix. The next 12 bytes are a fresh random nonce followed
by AES-256-GCM ciphertext and the 16-byte tag. The content digest covers
the prefix and complete concatenated plaintext. The archive digest covers
the entire output file. A receipt grants no execution or admission authority.

## Host requirements

Use a dedicated, access-controlled parent with exclusive ownership throughout
the operation. The module checks links, real paths, file identity, byte limits
and hard-link counts. Path checks alone cannot isolate hostile concurrent
writers. Keep sources stable. On POSIX the file mode is 0400 and the directory
is set to 0500 after closing the file. Verification requires those modes.
On Windows the result reports `host-acl-unverified`. The host must arrange
and verify restrictive ACLs. No system permissions or source files are changed.

The caller owns the supplied key buffer. Working buffers are cleared where
practical. Runtime and operating-system memory copies, swap and crash dumps
remain host security concerns. The module supplies no recovery or key rotation
service.

## Software checks

Run `node --test modules/df-workspace/tests/seal.test.mjs` from the complete
public checkout on Node 24. To test a separate exact source tree set
`DF_SOURCE` to its absolute directory. The [tests](tests/seal.test.mjs)
generate temporary in-memory keys, use temporary ciphertext only and remove
the test outputs. They never execute any archived member.
