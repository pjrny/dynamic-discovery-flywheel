// Optional local execution receipts. One trusted coordinator owns each file.
import { randomUUID } from 'node:crypto';
import {
  closeSync, fsyncSync, lstatSync, openSync, realpathSync, renameSync,
  statfsSync, unlinkSync,
} from 'node:fs';
import { basename, dirname, resolve } from 'node:path';
import { performance } from 'node:perf_hooks';
import { backup, DatabaseSync } from 'node:sqlite';
import { canonical, parse, sha } from '../../df-session/canonical.mjs';

const binding = 'df-kernel-journal/1';
const schema = [
  `CREATE TABLE log (
    seq INTEGER PRIMARY KEY, prev TEXT NOT NULL, id TEXT NOT NULL UNIQUE,
    body TEXT NOT NULL, hash TEXT NOT NULL UNIQUE
  ) STRICT`,
  ...['UPDATE', 'DELETE'].map(op =>
    `CREATE TRIGGER deny_${op} BEFORE ${op} ON log BEGIN SELECT RAISE(ABORT,'immutable'); END`),
  `CREATE TRIGGER next_only BEFORE INSERT ON log
    WHEN NEW.seq != coalesce((SELECT max(seq)+1 FROM log),0)
      OR NEW.prev != (SELECT hash FROM log ORDER BY seq DESC LIMIT 1)
      OR EXISTS(SELECT 1 FROM log WHERE id=NEW.id OR hash=NEW.hash)
    BEGIN SELECT RAISE(ABORT,'sequence'); END`,
];
const insert = 'INSERT INTO log (seq,prev,id,body,hash) VALUES (?,?,?,?,?)';
const tx = 'PRAGMA trusted_schema=OFF; PRAGMA busy_timeout=5000; PRAGMA foreign_keys=ON; PRAGMA synchronous=FULL;';
const sidecars = ['-wal', '-shm', '-journal'];
const stat = file => lstatSync(file, { throwIfNoEntry: false });

function need(ok, code) {
  if (!ok) throw new Error(`journal-${code}`);
}

function pin(value) {
  return typeof value === 'string' && /^[0-9a-f]{64}$/.test(value) && new Set(value).size > 1;
}

function validate(manifestDigest, expected) {
  need(pin(manifestDigest), 'manifest');
  if (expected === null) return null;
  need(expected && typeof expected === 'object', 'anchor');
  expected = parse(canonical(expected));
  need(Object.keys(expected).length === 3 && expected.manifestDigest === manifestDigest &&
    Number.isSafeInteger(expected.count) && expected.count >= 0 && pin(expected.head), 'anchor');
  return Object.freeze(expected);
}

function entry(id, payload, manifestDigest) {
  need(typeof id === 'string' && /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$/.test(id), 'id');
  need(payload && typeof payload === 'object' && !Array.isArray(payload), 'payload');
  need(!Object.hasOwn(payload, 'manifestDigest') || payload.manifestDigest === manifestDigest, 'manifest');
  const body = canonical(payload);
  need(Buffer.byteLength(body) <= 65536, 'size');
  return body;
}

function digest(seq, prev, id, body) {
  return sha([binding, seq, prev, id, body]);
}

function fileCheck(path) {
  const info = stat(path);
  if (info) need(info.isFile() && !info.isSymbolicLink() && info.nlink === 1, 'path');
  return Boolean(info);
}

function fileName(path) {
  need(typeof path === 'string' && !/^[\\/]{2}/.test(path) && !path.includes('\0'), 'path');
  const file = resolve(path);
  const parent = dirname(file);
  const actual = realpathSync.native(parent);
  need(/^[a-zA-Z0-9][a-zA-Z0-9_.-]*\.sqlite$/.test(basename(file)) &&
    !/^(con|prn|aux|nul|com[0-9]|lpt[0-9])\./i.test(basename(file)) &&
    (process.platform === 'win32' ? actual.toLowerCase() === parent.toLowerCase() : actual === parent), 'path');
  need(process.platform === 'win32' || (stat(parent).mode & 0o022) === 0, 'directory');
  const exists = fileCheck(file);
  for (const ext of sidecars) need(!fileCheck(file + ext) || exists, 'orphan');
  return file;
}

function fresh(file) {
  closeSync(openSync(file, 'wx', 0o600));
}

// SQLite releases this independent file lock even after process death. The
// marker has no data and no transaction remains open between calls.
function claim(file) {
  const owner = file + '.owner';
  if (!fileCheck(owner)) fresh(owner);
  for (const ext of sidecars) fileCheck(owner + ext);
  const lock = new DatabaseSync(owner, { allowExtension: false });
  try {
    lock.exec('PRAGMA trusted_schema=OFF; PRAGMA journal_mode=MEMORY; PRAGMA locking_mode=EXCLUSIVE; BEGIN EXCLUSIVE; COMMIT;');
    need(!lock.isTransaction && !lock.prepare('SELECT 1 FROM sqlite_schema').get(), 'owner');
    return lock;
  } catch {
    lock.close();
    throw new Error('journal-writer');
  }
}

function settings(db) {
  return {
    mode: db.prepare('PRAGMA journal_mode').get().journal_mode,
    busy_timeout: db.prepare('PRAGMA busy_timeout').get().timeout,
    foreign_keys: db.prepare('PRAGMA foreign_keys').get().foreign_keys,
    synchronous: db.prepare('PRAGMA synchronous').get().synchronous,
  };
}

function audit(db, manifestDigest, expected = null) {
  const config = settings(db);
  need(config.mode === 'wal' && config.busy_timeout === 5000 && config.foreign_keys === 1 &&
    config.synchronous === 2, 'configuration');
  const ddl = db.prepare('SELECT sql FROM sqlite_schema WHERE sql IS NOT NULL ORDER BY rowid').all();
  need(canonical(ddl.map(row => row.sql)) === canonical(schema), 'schema');
  need(db.prepare('PRAGMA integrity_check').get().integrity_check === 'ok', 'integrity');
  let count = -1, head = manifestDigest;
  for (const { seq, prev, id, body, hash, bad } of db.prepare(
    'SELECT *, instr(prev || id || body || hash,char(0)) AS bad FROM log ORDER BY seq').iterate()) {
    need(!bad && seq === ++count && prev === head && hash === digest(seq, prev, id, body), 'chain');
    need(seq === 0 ? id === '' && body === '{}' : entry(id, parse(body), manifestDigest) === body, 'record');
    if (seq === expected?.count) need(hash === expected.head, 'anchor');
    head = hash;
  }
  need(count >= 0 && (!expected || expected.count <= count), 'anchor');
  return Object.freeze({ manifestDigest, count, head });
}

function connect(file, manifestDigest, expected, create) {
  const exists = fileCheck(file);
  if (!exists) {
    need(create && !expected, 'missing');
    fresh(file);
  }
  const db = new DatabaseSync(file, { allowExtension: false });
  try {
    db.exec(tx);
    if (!exists) {
      db.exec('PRAGMA journal_mode=WAL; BEGIN IMMEDIATE');
      for (const sql of schema) db.exec(sql);
      db.prepare(insert).run(0, manifestDigest, '', '{}', digest(0, manifestDigest, '', '{}'));
      db.exec('COMMIT');
    }
    const version = db.prepare('PRAGMA data_version');
    const initial = version.get().data_version;
    const state = audit(db, manifestDigest, expected);
    function stable() {
      need(version.get().data_version === initial, 'external-change');
    }
    stable();
    return { db, stable, state };
  } catch (error) {
    db.close();
    throw error;
  }
}

function flush(db) {
  const result = db.prepare('PRAGMA wal_checkpoint(TRUNCATE)').get();
  need(result.busy === 0 && result.log === 0 && result.checkpointed === 0, 'checkpoint');
}

function syncFile(file) {
  const fd = openSync(file, process.platform === 'win32' ? 'r+' : 'r');
  try { fsyncSync(fd); } finally { closeSync(fd); }
}

// Publish only a verified full snapshot on the same filesystem as its target.
async function publish(db, destination, anchor, previous = null) {
  const stage = resolve(dirname(destination), randomUUID() + '.sqlite');
  fresh(stage);
  try {
    await backup(db, stage);
    const copy = connect(stage, anchor.manifestDigest, anchor, false);
    try {
      need(copy.state.count === anchor.count, 'snapshot');
      flush(copy.db);
    } finally { copy.db.close(); }
    syncFile(stage);
    need(fileCheck(destination) === Boolean(previous), 'destination');
    need(sidecars.every(ext => !stat(destination + ext) && !stat(stage + ext)), 'sidecar');
    if (previous) {
      const disk = connect(destination, anchor.manifestDigest, previous, false);
      disk.db.close();
      need(disk.state.count === previous.count && sidecars.every(ext => !stat(destination + ext)), 'snapshot');
    }
    renameSync(stage, destination);
    if (process.platform === 'linux') syncFile(dirname(destination));
  } finally {
    for (const suffix of ['', ...sidecars]) if (stat(stage + suffix)) unlinkSync(stage + suffix);
  }
}

async function copyJournal(source, destination, manifestDigest, expected, exact = true) {
  need(!stat(destination), 'destination');
  const { db, state } = connect(source, manifestDigest, expected, false);
  try {
    if (exact) need(state.count === expected.count, 'snapshot');
    await publish(db, destination, state);
    return state;
  } finally { db.close(); }
}

export async function restoreJournal({ source, path, manifestDigest, expected }) {
  expected = validate(manifestDigest, expected);
  need(expected !== null, 'anchor');
  const src = fileName(source), dst = fileName(path);
  need(src !== dst && fileCheck(src) && !stat(dst), 'destination');
  const from = claim(src);
  try {
    const to = claim(dst);
    try { return await copyJournal(src, dst, manifestDigest, expected); }
    finally { to.close(); }
  } finally { from.close(); }
}

function controller({ db, state, stable }, release, save) {
  const { manifestDigest } = state;
  const add = db.prepare(insert);
  const find = db.prepare('SELECT seq,body,hash FROM log WHERE id=?');
  let closing, pending, fault, timer;
  function ready() {
    need(!closing, 'closed');
    if (fault) throw fault;
    stable();
  }

  function append(record) {
    const event = parse(canonical(record));
    need(event && Object.keys(event).length === 2, 'record');
    const { id, payload } = event;
    const body = entry(id, payload, manifestDigest);
    ready();
    need(!pending, 'checkpoint-active');
    const prior = find.get(id);
    if (prior) {
      need(prior.body === body, 'conflict');
      return { seq: prior.seq, hash: prior.hash, duplicate: true, transaction_ms: 0 };
    }
    const seq = state.count + 1, prev = state.head;
    const hash = digest(seq, prev, id, body);
    const start = performance.now();
    db.exec('BEGIN IMMEDIATE');
    try {
      stable();
      add.run(seq, prev, id, body, hash);
      db.exec('COMMIT');
    } catch (error) {
      if (db.isTransaction) db.exec('ROLLBACK');
      throw error;
    }
    const transaction_ms = performance.now() - start;
    state = Object.freeze({ manifestDigest, count: seq, head: hash });
    return { seq, hash, duplicate: false, transaction_ms };
  }

  function verify() {
    ready();
    const checked = audit(db, manifestDigest, state);
    stable();
    need(checked.count === state.count, 'tail');
    return checked;
  }

  function checkpoint() {
    if (pending) return pending;
    pending = (async () => {
      const checked = verify();
      flush(db);
      if (save) await save(db, checked);
      return checked;
    })().catch(error => {
      fault = error;
      throw error;
    }).finally(() => { pending = undefined; });
    return pending;
  }

  function close() {
    if (closing) return closing;
    clearInterval(timer);
    closing = checkpoint().finally(() => {
      try { db.close(); } finally { release(!fault); }
    });
    return closing;
  }

  if (save) {
    timer = setInterval(() => {
      checkpoint().catch(() => clearInterval(timer));
    }, 60_000);
    timer.unref();
  }
  return Object.freeze({
    append, verify, checkpoint, close,
    settings() { ready(); return settings(db); },
    lookup(id) {
      entry(id, {}, manifestDigest);
      ready();
      const row = find.get(id);
      return row ? { seq: row.seq, hash: row.hash, payload: parse(row.body) } : null;
    },
  });
}

export function openJournal({ path, manifestDigest, expected = null }) {
  expected = validate(manifestDigest, expected);
  const file = fileName(path);
  const lock = claim(file);
  let opened;
  try {
    opened = connect(file, manifestDigest, expected, true);
    return controller(opened, () => lock.close());
  } catch (error) {
    opened?.db.close();
    lock.close();
    throw error;
  }
}

export async function openTmpfsJournal({ path, tmpfsPath, manifestDigest, expected = null }) {
  expected = validate(manifestDigest, expected);
  need(process.platform === 'linux', 'linux-only');
  const durable = fileName(path), active = fileName(tmpfsPath);
  const type = file => statfsSync(dirname(file)).type >>> 0;
  // Accept only known disk filesystem types for the backup. A mount type
  // alone cannot establish hardware persistence or usable space.
  need(type(active) === 0x01021994 && [0xef53, 0x58465342, 0x9123683e].includes(type(durable)), 'mount');
  need(!stat(active) && (!expected || fileCheck(durable)), 'destination');
  const disk = claim(durable);
  let ram, opened;
  try {
    ram = claim(active);
    let previous = fileCheck(durable)
      ? await copyJournal(durable, active, manifestDigest, expected, false)
      : null;
    opened = connect(active, manifestDigest, expected, true);
    async function save(db, anchor) {
      await publish(db, durable, anchor, previous);
      previous = anchor;
    }
    if (!previous) await save(opened.db, opened.state);
    return controller(opened, ok => {
      try { if (ok) unlinkSync(active); }
      finally { ram.close(); disk.close(); }
    }, save);
  } catch (error) {
    opened?.db.close();
    ram?.close();
    disk.close();
    throw error;
  }
}
