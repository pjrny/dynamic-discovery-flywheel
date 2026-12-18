import assert from 'node:assert/strict';
import { existsSync, linkSync, mkdtempSync, readFileSync, realpathSync, rmSync, statfsSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import test from 'node:test';
import { sha } from '../../df-session/canonical.mjs';
import { openJournal, openTmpfsJournal, restoreJournal } from '../engine/journal.mjs';

const manifestDigest = sha(['synthetic', 'manifest']);
const event = { id: 'control:01', payload: { digest: sha('synthetic'), admitted: false } };
const next = { id: 'control:02', payload: { digest: sha('synthetic-2'), admitted: false } };

function fixture(t, parent = tmpdir()) {
  const dir = realpathSync.native(mkdtempSync(join(parent, 'kernel-test-')));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return { path: join(dir, 'events.sqlite'), manifestDigest };
}

function change(path, callback) {
  const db = new DatabaseSync(path);
  try { callback(db); } finally { db.close(); }
}

test('durable single writer, connection settings, receipt hash and idempotent retry', async t => {
  const options = fixture(t);
  const j = openJournal(options);
  try {
    assert.deepEqual(j.settings(), { mode: 'wal', busy_timeout: 5000, foreign_keys: 1, synchronous: 2 });
    assert.throws(() => openJournal(options), /writer/);
    const start = j.verify();
    assert.equal(start.count, 0);
    assert.equal(start.head, sha(['df-kernel-journal/1', 0, manifestDigest, '', '{}']));
    const first = j.append(event);
    assert.equal(first.duplicate, false);
    assert.equal(first.seq, 1);
    assert.equal(first.hash, sha(['df-kernel-journal/1', 1, start.head, event.id,
      JSON.stringify({ admitted: false, digest: event.payload.digest })]));
    assert.ok(first.transaction_ms >= 0 && Number.isFinite(first.transaction_ms));
    t.diagnostic(`Synthetic append transaction took ${first.transaction_ms.toFixed(3)} ms. Target <2 ms.`);
    assert.deepEqual(j.append({ payload: { admitted: false, digest: event.payload.digest }, id: event.id }),
      { ...first, duplicate: true, transaction_ms: 0 });
    assert.throws(() => j.append({ ...event, payload: next.payload }), /conflict/);
    assert.deepEqual(j.verify(), { count: 1, head: first.hash, manifestDigest });
    assert.deepEqual(j.lookup(event.id), { hash: first.hash, seq: 1, payload: event.payload });
    assert.equal(j.lookup(next.id), null);
  } finally { await j.close(); }
  assert.throws(() => j.append(next), /closed/);
  await j.close();
});

test('manifest binding protects even an empty database and rejects contradictory context', async t => {
  const options = fixture(t);
  const empty = await openJournal(options).close();
  assert.throws(() => openJournal({ ...options, manifestDigest: sha('changed') }), /chain/);
  const j = openJournal({ ...options, expected: empty });
  try {
    assert.throws(() => j.append({ id: event.id, payload: { manifestDigest: sha('other') } }), /manifest/);
    assert.deepEqual(j.verify(), empty);
    assert.equal(j.append({ id: event.id, payload: { manifestDigest } }).seq, 1);
  } finally { await j.close(); }
});

test('a verified prefix resumes with its intact suffix and no work repeated', async t => {
  const options = fixture(t);
  const j = openJournal(options);
  j.append(event);
  const saving = j.checkpoint();
  assert.throws(() => j.append(next), /checkpoint-active/);
  const expected = await saving;
  j.append(next);
  const tail = await j.close();
  const resumed = openJournal({ ...options, expected });
  try {
    assert.deepEqual(resumed.verify(), tail);
    assert.equal(resumed.append(next).duplicate, true);
    assert.equal(resumed.verify().count, 2);
  } finally { await resumed.close(); }
  assert.throws(() => openJournal({ ...options, expected: { ...expected, head: tail.head } }), /anchor/);
  assert.throws(() => openJournal({ ...options, expected: { ...tail, count: 3 } }), /anchor/);
  assert.throws(() => openJournal({ ...options, manifestDigest: sha('other') }), /chain/);
  assert.throws(() => openJournal({ ...fixture(t), expected }), /missing/);
});

test('restore requires an exact verified snapshot and a fresh destination', async t => {
  const options = fixture(t), destination = fixture(t);
  const j = openJournal(options);
  j.append(event);
  const prefix = await j.checkpoint();
  j.append(next);
  const expected = await j.close();
  const request = { ...destination, source: options.path, expected };
  await assert.rejects(restoreJournal({ ...request, expected: null }), /anchor/);
  await assert.rejects(restoreJournal({ ...request, expected: prefix }), /snapshot/);
  await assert.rejects(restoreJournal({ ...request, expected: { ...expected, head: prefix.head } }), /anchor/);
  assert.equal(existsSync(destination.path), false);
  assert.deepEqual(await restoreJournal(request), expected);
  await assert.rejects(restoreJournal(request), /destination/);
  const copy = openJournal({ ...destination, expected });
  try {
    assert.deepEqual(copy.verify(), expected);
    assert.equal(copy.append(event).duplicate, true);
  } finally { await copy.close(); }
});

test('arbitrary databases, paths, aliases and malformed events fail closed', async t => {
  const options = fixture(t);
  assert.throws(() => openJournal({ ...options, manifestDigest: '0'.repeat(64) }), /manifest/);
  for (const path of [':memory:', 'file:example.sqlite?mode=memory', 'NUL.sqlite', options.path + ':extra']) {
    assert.throws(() => openJournal({ ...options, path }));
  }
  change(options.path, db => db.exec('CREATE TABLE unrelated(x);'));
  const before = readFileSync(options.path);
  assert.throws(() => openJournal(options), /configuration|schema/);
  assert.deepEqual(readFileSync(options.path), before);
  const alias = fixture(t);
  linkSync(options.path, alias.path);
  assert.throws(() => openJournal(alias), /path/);
  const orphan = fixture(t);
  writeFileSync(orphan.path + '-wal', '');
  assert.throws(() => openJournal(orphan), /orphan/);
  const j = openJournal(fixture(t));
  try {
    for (const record of [
      { ...event, id: 'bad/id' }, { ...event, id: 'a'.repeat(129) }, { ...event, payload: [] },
      { ...event, payload: { x: 'α'.repeat(32768) } }, { ...event, payload: { x: NaN } },
      { ...event, extra: 1 },
    ]) assert.throws(() => j.append(record));
    assert.equal(j.verify().count, 0);
  } finally { await j.close(); }
});

test('SQL mutation guards and prefix verification independently reject tampering', async t => {
  const options = fixture(t);
  const j = openJournal(options);
  j.append(event);
  const expected = await j.close();
  change(options.path, db => {
    assert.throws(() => db.exec("UPDATE log SET body='{}' WHERE seq=1"), /immutable/);
    assert.throws(() => db.exec('DELETE FROM log WHERE seq=1'), /immutable/);
    assert.throws(() => db.exec("INSERT OR REPLACE INTO log SELECT 2,hash,id,body,'x' FROM log WHERE seq=1"), /sequence/);
    const triggers = db.prepare("SELECT sql FROM sqlite_schema WHERE type='trigger' ORDER BY rowid").all();
    db.exec("DROP TRIGGER deny_UPDATE; DROP TRIGGER deny_DELETE; DROP TRIGGER next_only; UPDATE log SET body='{}' WHERE seq=1");
    for (const { sql } of triggers) db.exec(sql);
  });
  assert.throws(() => openJournal(options), /chain/);
  await assert.rejects(restoreJournal({ ...fixture(t), source: options.path, expected }), /chain/);
});

test('external SQL writes invalidate the live writer and checkpoint', async t => {
  const options = fixture(t);
  const j = openJournal(options);
  j.append(event);
  change(options.path, db => db.exec('DROP TRIGGER deny_DELETE'));
  assert.throws(() => j.append(next), /external-change/);
  await assert.rejects(j.close(), /external-change/);
  assert.throws(() => openJournal(options), /schema/);
});

test('volatile mode refuses an unsupported platform or unsuitable mounts', async t => {
  const options = fixture(t);
  await assert.rejects(openTmpfsJournal({ ...options, tmpfsPath: options.path }), /linux-only|mount/);
  assert.equal(existsSync(options.path), false);
});

test('Linux tmpfs stages a verified disk backup and restores after close', async t => {
  if (process.platform !== 'linux' || !existsSync('/dev/shm') ||
      (statfsSync('/dev/shm').type >>> 0) !== 0x01021994 ||
      ![0xef53, 0x58465342, 0x9123683e].includes(statfsSync(tmpdir()).type >>> 0)) {
    return t.skip('requires Linux tmpfs and a separate supported disk mount');
  }
  const options = { ...fixture(t), tmpfsPath: fixture(t, '/dev/shm').path };
  const j = await openTmpfsJournal(options);
  j.append(event);
  const prefix = await j.checkpoint();
  j.append(next);
  const expected = await j.close();
  assert.equal(expected.count, prefix.count + 1);
  assert.equal(existsSync(options.tmpfsPath), false);
  const resumed = await openTmpfsJournal({ ...options, expected: prefix });
  try {
    assert.deepEqual(resumed.verify(), expected);
    assert.equal(resumed.append(event).duplicate, true);
  } finally { await resumed.close(); }
  const disturbed = await openTmpfsJournal({ ...options, expected });
  change(options.path, db => db.exec('DROP TRIGGER deny_DELETE'));
  await assert.rejects(disturbed.checkpoint(), /schema|sidecar/);
  assert.throws(() => disturbed.append(event), /schema|sidecar/);
  await assert.rejects(disturbed.close(), /schema|sidecar/);
  assert.equal(existsSync(options.tmpfsPath), true);
});
