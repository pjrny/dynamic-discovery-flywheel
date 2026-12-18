import assert from 'node:assert/strict';
import test from 'node:test';
import { randomBytes, createHash } from 'node:crypto';
import { chmodSync, copyFileSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, readdirSync,
  realpathSync, rmdirSync, symlinkSync, unlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { sealArchive, verifyArchive } from '../engine/seal.mjs';

const source = process.env.DF_SOURCE || fileURLToPath(new URL('../../../', import.meta.url));
const win = process.platform === 'win32';
const fail = fn => assert.throws(fn, {message: 'archive-held'});
function scope(t) {
  const dir = mkdtempSync(join(realpathSync.native(tmpdir()), 'archive-check-'));
  const key = randomBytes(32);
  t.after(() => {
    key.fill(0);
    // Remove only the freshly created test files. Never follow directory links.
    for (const name of readdirSync(dir)) {
      const p = join(dir, name);
      if (lstatSync(p).isSymbolicLink()) {
        if (win) rmdirSync(p);
        else unlinkSync(p);
      } else {
        if (!win) chmodSync(p, 0o700);
        for (const child of readdirSync(p)) unlinkSync(join(p, child));
        rmdirSync(p);
      }
    }
    rmdirSync(dir);
  });
  return { key, dir };
}

test('all pinned public members, including empty records, authenticate under fresh nonces', t => {
  const { key, dir } = scope(t);
  const a = join(dir, 'one'), b = join(dir, 'two');
  const first = sealArchive(key, source, a);
  const second = sealArchive(key, source, b);
  assert.deepEqual(first, verifyArchive(key, a));
  assert.equal(first.files, 211);
  assert.equal(first.bytes, 3836207);
  assert.equal(first.activation, false);
  assert.equal(first.content_sha256, second.content_sha256);
  assert.notEqual(first.archive_sha256, second.archive_sha256);
  assert.deepEqual(readdirSync(a), ['archive.gcm']);
  const raw = readFileSync(join(a, 'archive.gcm'));
  assert.equal(raw.length, first.bytes + 68);
  assert.equal(createHash('sha256').update(raw).digest('hex'), first.archive_sha256);
  assert.equal(raw.includes(key), false);
  assert.equal(first.protection, win ? 'host-acl-unverified' : 'posix-0500');
  if (!win) {
    assert.equal(lstatSync(a).mode & 0o777, 0o500);
    assert.equal(lstatSync(join(a, 'archive.gcm')).mode & 0o777, 0o400);
  }
  fail(() => verifyArchive(randomBytes(32), a));
  fail(() => sealArchive(key, source, a));
  assert.deepEqual(verifyArchive(key, a), first);
});

test('header, nonce, ciphertext, tag, truncation and unlisted files fail closed', t => {
  const { key, dir } = scope(t);
  const initial = join(dir, 'original');
  sealArchive(key, source, initial);
  const raw = readFileSync(join(initial, 'archive.gcm'));
  for (const index of [0, 10, 42, 100, raw.length - 1, raw.length]) {
    const target = join(dir, 'changed-' + index);
    mkdirSync(target);
    const altered = Buffer.from(raw);
    if (index < raw.length) altered[index] ^= 1;
    const file = join(target, 'archive.gcm');
    writeFileSync(file, index === raw.length ? altered.subarray(0, -1) : altered);
    if (!win) { chmodSync(file, 0o400); chmodSync(target, 0o500); }
    fail(() => verifyArchive(key, target));
  }
  const extra = join(dir, 'extra');
  mkdirSync(extra);
  copyFileSync(join(initial, 'archive.gcm'), join(extra, 'archive.gcm'));
  writeFileSync(join(extra, 'other'), Buffer.alloc(0));
  if (!win) chmodSync(extra, 0o500);
  fail(() => verifyArchive(key, extra));
});

test('no source modification, relative paths, reused directories or linked roots', t => {
  const { key, dir } = scope(t);
  const target = join(dir, 'new');
  fail(() => sealArchive(Buffer.alloc(31), source, target));
  fail(() => sealArchive(key, '.', target));
  fail(() => sealArchive(key, dir, target));
  const empty = join(dir, 'empty');
  mkdirSync(empty);
  fail(() => sealArchive(key, empty, target));
  assert.deepEqual(readdirSync(dir), ['empty']);
  const link = join(dir, 'link');
  symlinkSync(empty, link, win ? 'junction' : 'dir');
  fail(() => sealArchive(key, source, join(link, 'nested')));
  fail(() => sealArchive(key, link, target));
  fail(() => verifyArchive(key, link));
  assert.deepEqual(readdirSync(empty), []);
});
