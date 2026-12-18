// Local operational counters only. No prompt or response buffer is created.
import { createHash } from 'node:crypto';
import {
  closeSync, constants, fsyncSync, fstatSync, lstatSync, openSync, readFileSync,
  realpathSync, writeFileSync,
} from 'node:fs';
import { isAbsolute, join, resolve } from 'node:path';
import { performance } from 'node:perf_hooks';
import { DatabaseSync } from 'node:sqlite';
import { types } from 'node:util';
import { categories, outcomes } from './secret-scrubber.mjs';

const fileName = 'trace.ndjson';
const ownerName = 'trace.owner';
const maxBytes = 32 * 1024 * 1024;
const maxLine = 1024;
const hash = text => createHash('sha256').update(text).digest('hex');
const initial = Object.freeze({ count: 0, head: hash('df-gateway/trace/v1') });
const sizeOf = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(Uint8Array.prototype), 'byteLength').get;
const unsigned = n => Number.isSafeInteger(n) && n >= 0;
const windows = process.platform === 'win32';
const comparablePath = value => windows ? value.toLowerCase() : value;

// Never propagate filesystem errors, malformed input, stacks or causes.
function failure(code) {
  const error = new Error('trace-' + code);
  error.stack = error.message;
  return error;
}

function requireValue(ok) {
  if (!ok) throw failure('invalid');
}

function data(value, names, required) {
  requireValue(value && typeof value === 'object' && !types.isProxy(value));
  const proto = Object.getPrototypeOf(value);
  requireValue(proto === Object.prototype || proto === null);
  const result = Object.create(null);
  for (const key of Reflect.ownKeys(value)) {
    requireValue(names.includes(key));
    const field = Object.getOwnPropertyDescriptor(value, key);
    requireValue(Object.hasOwn(field, 'value'));
    result[key] = field.value;
  }
  for (const key of required) requireValue(Object.hasOwn(result, key));
  return result;
}

function checkedDirectory(directory) {
  requireValue(typeof directory === 'string' && isAbsolute(directory) &&
    !/^[\\/]{2}/.test(directory) && !directory.includes('\0') &&
    (!windows || /^[a-z]:\\[^:]*$/i.test(directory)) && resolve(directory) === directory);
  const info = lstatSync(directory);
  requireValue(info.isDirectory() && comparablePath(realpathSync.native(directory)) === comparablePath(directory));
  requireValue(windows || (info.mode & 0o077) === 0);
  return directory;
}

function checkFile(file) {
  const info = lstatSync(file, { throwIfNoEntry: false });
  if (info) {
    requireValue(info.isFile() && info.nlink === 1 && (windows || (info.mode & 0o077) === 0));
  }
  return info;
}

function sameFile(fd, file, size) {
  const info = checkFile(file);
  const opened = fstatSync(fd);
  requireValue(info && info.dev === opened.dev && info.ino === opened.ino &&
    info.size === size && opened.size === size);
}

// An independent, empty SQLite database provides a crash-released OS lock.
function claim(directory) {
  const file = join(directory, ownerName);
  for (const suffix of ['-wal', '-shm', '-journal']) requireValue(!checkFile(file + suffix));
  if (!checkFile(file)) closeSync(openSync(file, 'wx', 0o600));
  const lock = new DatabaseSync(file, { allowExtension: false });
  try {
    lock.exec('PRAGMA trusted_schema=OFF; PRAGMA journal_mode=MEMORY; PRAGMA locking_mode=EXCLUSIVE; BEGIN EXCLUSIVE; COMMIT;');
    requireValue(!lock.prepare('SELECT 1 FROM sqlite_schema').get());
    return lock;
  } catch {
    lock.close();
    throw failure('storage');
  }
}

function encode(anchor, at_ms, elapsed_ms, outcome, events) {
  requireValue(unsigned(at_ms) && unsigned(elapsed_ms) &&
    (outcomes.includes(outcome) || outcome === 'pending' || outcome === 'split'));
  requireValue(Array.isArray(events) && events.length <= categories.length &&
    (events.length > 0 || outcome !== 'pending'));
  let last = -1;
  const checked = events.map(({ category, chunks, bytes }) => {
    const index = categories.indexOf(category);
    requireValue(index > last && unsigned(chunks) && chunks > 0 && unsigned(bytes));
    last = index;
    return Object.freeze({ category, chunks, bytes });
  });
  const row = {
    v: 1, seq: anchor.count + 1, prev: anchor.head, at_ms, elapsed_ms, outcome,
    events: Object.freeze(checked),
  };
  const head = hash(JSON.stringify(row));
  const record = Object.freeze({ ...row, head });
  return {
    anchor: Object.freeze({ count: row.seq, head }),
    record, line: JSON.stringify(record) + '\n',
  };
}

function audit(fd, size, expected, collect) {
  if (expected !== null) {
    expected = data(expected, ['count', 'head'], ['count', 'head']);
    requireValue(unsigned(expected.count) && typeof expected.head === 'string');
  }
  let anchor = initial;
  const records = [];
  const bytes = readFileSync(fd);
  requireValue(bytes.length === size);
  if (expected?.count === 0) requireValue(expected.head === initial.head);
  for (let start = 0; start < size;) {
    const end = bytes.indexOf(10, start);
    requireValue(end > start && end - start < maxLine);
    const line = bytes.toString('utf8', start, end + 1);
    const { at_ms, elapsed_ms, outcome, events } = JSON.parse(line);
    const next = encode(anchor, at_ms, elapsed_ms, outcome, events);
    requireValue(next.line === line);
    anchor = next.anchor;
    if (expected?.count === anchor.count) requireValue(expected.head === anchor.head);
    if (collect) records.push(next.record);
    start = end + 1;
  }
  requireValue(expected === null || anchor.count >= expected.count);
  return Object.freeze({ anchor, records: Object.freeze(records) });
}

function openTrace(directory, expected, writer) {
  const file = join(checkedDirectory(directory), fileName);
  const info = checkFile(file);
  requireValue(info ? info.size <= maxBytes : writer && expected === null);
  const flags = writer ? constants.O_RDWR | constants.O_APPEND |
    (info ? 0 : constants.O_CREAT | constants.O_EXCL) : constants.O_RDONLY;
  const fd = openSync(file, flags | (constants.O_NOFOLLOW ?? 0), 0o600);
  const size = info?.size ?? 0;
  try {
    sameFile(fd, file, size);
    const checked = audit(fd, size, expected, !writer);
    if (writer) {
      fsyncSync(fd);
      if (!windows) {
        const parent = openSync(directory, 'r');
        try { fsyncSync(parent); } finally { closeSync(parent); }
      }
    }
    return { fd, file, size, checked };
  } catch {
    closeSync(fd);
    throw failure('storage');
  }
}

export function readTrace(directory, expected = null) {
  try {
    const { fd, checked } = openTrace(directory, expected, false);
    closeSync(fd);
    return checked;
  } catch {
    throw failure('storage');
  }
}

function byteLength(chunk) {
  if (unsigned(chunk)) return chunk;
  if (typeof chunk === 'string') return Buffer.byteLength(chunk, 'utf8');
  if (types.isUint8Array(chunk)) return sizeOf.call(chunk);
  throw failure('chunk');
}

const writers = new Set();
function terminate() {
  for (const close of writers) {
    try { close('cancelled'); } catch { process.exitCode ||= 1; }
  }
}

function stream(directory, lock, { fd, file, size, checked }) {
  let anchor = checked.anchor;
  let state = 'open';
  let timer, started;
  let pendingBytes = 0, pendingChunks = 0;
  const pending = new Map();

  function ready() {
    if (state !== 'open') throw failure(state);
  }

  function release(finalState) {
    clearTimeout(timer);
    writers.delete(close);
    if (!writers.size) process.off('exit', terminate);
    state = finalState;
    try { closeSync(fd); } catch { state = 'failed'; }
    try { lock.close(); } catch { state = 'failed'; }
    if (state === 'failed') throw failure('failed');
  }

  function commit(outcome) {
    ready();
    clearTimeout(timer);
    if (!pendingChunks && outcome === 'pending') return anchor;
    const events = categories.filter(key => pending.has(key)).map(key => pending.get(key));
    const elapsed = pendingChunks ? Math.floor(performance.now() - started) : 0;
    try {
      const next = encode(anchor, Date.now(), elapsed, outcome, events);
      const length = Buffer.byteLength(next.line);
      requireValue(length <= maxLine && size + length <= maxBytes);
      checkedDirectory(directory);
      sameFile(fd, file, size);
      writeFileSync(fd, next.line);
      fsyncSync(fd);
      size += length;
      sameFile(fd, file, size);
      anchor = next.anchor;
      pending.clear();
      pendingBytes = pendingChunks = 0;
      return anchor;
    } catch {
      release('failed');
    }
  }

  function onTimer() {
    // Keep callback failures observable through status() and subsequent calls.
    try { commit('pending'); } catch { /* release marked this stream failed */ }
  }

  function push(chunk, category = 'output') {
    ready();
    if (!categories.includes(category)) throw failure('category');
    const length = byteLength(chunk);
    if (!unsigned(pendingBytes + length) || !unsigned(pendingChunks + 1)) throw failure('size');
    if (!pendingChunks) {
      started = performance.now();
      timer = setTimeout(onTimer, 250);
    }
    const event = pending.get(category) ?? { category, chunks: 0, bytes: 0 };
    event.chunks++;
    event.bytes += length;
    pending.set(category, event);
    pendingChunks++;
    pendingBytes += length;
  }

  function close(outcome = 'ok') {
    if (state === 'closed') return anchor;
    ready();
    if (!outcomes.includes(outcome)) throw failure('outcome');
    commit(outcome);
    release('closed');
    return anchor;
  }

  if (!writers.size) process.once('exit', terminate);
  writers.add(close);
  return Object.freeze({
    push, close,
    flush: () => commit('pending'),
    split: () => commit('split'),
    status: () => Object.freeze({ state, anchor, pendingChunks, pendingBytes }),
  });
}

export function createThinkingStream(options) {
  let lock, opened;
  try {
    const { directory, expected = null } = data(options, ['directory', 'expected'], ['directory']);
    lock = claim(checkedDirectory(directory));
    opened = openTrace(directory, expected, true);
    return stream(directory, lock, opened);
  } catch {
    if (opened) try { closeSync(opened.fd); } catch {}
    try { lock?.close(); } catch {}
    throw failure('storage');
  }
}
