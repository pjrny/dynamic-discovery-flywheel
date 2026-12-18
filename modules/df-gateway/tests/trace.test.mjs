import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs, {
  appendFileSync, linkSync, mkdtempSync, readFileSync, realpathSync, rmSync,
  symlinkSync, writeFileSync,
} from 'node:fs';
import { syncBuiltinESMExports } from 'node:module';
import { tmpdir } from 'node:os';
import { join, sep } from 'node:path';
import test from 'node:test';
import { REDACTED, scrub, scrubLog } from '../engine/secret-scrubber.mjs';
import { createThinkingStream, readTrace } from '../engine/thinking-stream.mjs';

function fixture(t) {
  const directory = realpathSync.native(mkdtempSync(join(tmpdir(), 'trace-check-')));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  return directory;
}

const pathOf = dir => join(dir, 'trace.ndjson');

function held(fn) {
  assert.throws(fn, e => /^trace-[a-z]+$/.test(e.message) && e.stack === e.message && !('cause' in e));
}

test('closed log vocabulary discards paths, headers, references, nested data and arbitrary fragments', () => {
  const publicPart = { category: 'output', outcome: 'held', bytes: 5, statusCode: 429, retryable: true };
  const safe = scrubLog({
    ...publicPart, headers: { authorization: 'synthetic-marker' }, path: '../sample',
    secret_ref: 'env:DEMO', payload: { bytes: 500 }, 'raw-field-name': 'private-marker',
    count: '1', attempts: -1, elapsed_ms: Infinity, duration_ms: 1.2,
  });
  assert.deepEqual({ ...safe }, publicPart);
  assert.equal(Object.isFrozen(safe), true);
  assert.equal(Object.getPrototypeOf(safe), null);
  for (const part of ['syn', 'thetic', '-marker', 'ok', 'output', '../', 'env:', 'DEMO']) {
    assert.equal(scrub(part), REDACTED);
    assert.equal(scrub({ bytes: part, message: part }), REDACTED);
  }
});

test('no getter, iterator, proxy trap, coercion, prototype value or toJSON is consulted', t => {
  const directory = fixture(t);
  let calls = 0;
  function trap() { calls++; throw new Error('synthetic-marker'); }
  const proxy = new Proxy({}, { get: trap, ownKeys: trap, getPrototypeOf: trap });
  const data = { get count() { return trap(); }, get directory() { return trap(); },
    outcome: proxy, toJSON: trap, toString: trap, [Symbol.iterator]: trap };
  data.nested = data;
  const revoked = Proxy.revocable([], {});
  revoked.revoke();
  const trace = createThinkingStream({ directory });
  try {
    for (const value of [data, proxy, revoked.proxy, Object.create({ bytes: 123 }), new Error(), [1], trap]) {
      assert.equal(scrub(value), REDACTED);
      held(() => trace.push(value));
      held(() => createThinkingStream(value));
    }
    const bytes = new Uint8Array([0, 1, 2]);
    Object.defineProperty(bytes, 'byteLength', { get: trap });
    trace.push(bytes);
    assert.equal(trace.status().pendingBytes, 3);
    assert.equal(calls, 0);
  } finally { trace.close(); }
});

test('first arrival arms a 250 ms batch, later arrivals cannot postpone it', t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const directory = fixture(t);
  const trace = createThinkingStream({ directory });
  try {
    trace.push(3);
    t.mock.timers.tick(249);
    trace.push(4);
    trace.push(2, 'input');
    assert.equal(readTrace(directory).records.length, 0);
    t.mock.timers.tick(1);
    const { records, anchor } = readTrace(directory);
    assert.equal(records.length, 1);
    assert.deepEqual(records[0].events, [
      { category: 'input', chunks: 1, bytes: 2 },
      { category: 'output', chunks: 2, bytes: 7 },
    ]);
    assert.equal(records[0].outcome, 'pending');
    assert.deepEqual(trace.flush(), anchor);
    assert.equal(trace.status().pendingChunks, 0);
    t.mock.timers.tick(1000);
    assert.deepEqual(trace.status().anchor, anchor);
  } finally { trace.close(); }
});

test('split and termination include the pending tail and expose no raw chunks or arbitrary strings', t => {
  const directory = fixture(t);
  const trace = createThinkingStream({ directory });
  trace.push('synthetic');
  trace.push(Buffer.from('-marker'));
  trace.push('ø', 'tool');
  const split = trace.split();
  assert.equal(split.count, 1);
  trace.push(1, 'other');
  const final = trace.close('timeout');
  assert.deepEqual(trace.close(), final);
  assert.equal(trace.status().state, 'closed');
  held(() => trace.push(10));
  const { anchor, records } = readTrace(directory, split);
  assert.deepEqual(anchor, final);
  assert.equal(records[0].head, records[1].prev);
  assert.deepEqual(records.map(row => row.outcome), ['split', 'timeout']);
  assert.deepEqual(records[0].events, [
    { category: 'output', chunks: 2, bytes: 16 },
    { category: 'tool', chunks: 1, bytes: 2 },
  ]);
  assert.deepEqual(records[1].events, [{ category: 'other', chunks: 1, bytes: 1 }]);
  for (const file of [pathOf(directory), join(directory, 'trace.owner')]) {
    assert.doesNotMatch(readFileSync(file, 'utf8'), /synthetic|marker|ø/);
  }
});

test('ordinary process exit checkpoints an interrupted synthetic counter and releases the lock', t => {
  const directory = fixture(t);
  const source = [
    "import { createThinkingStream } from './thinking-stream.mjs';",
    'const trace = createThinkingStream({ directory: process.argv[1] });',
    'trace.push(41); process.exit(0);',
  ].join('\n');
  const child = spawnSync(process.execPath, ['--input-type=module', '-e', source, directory], {
    cwd: new URL('../engine/', import.meta.url), timeout: 10000, env: {},
  });
  assert.equal(child.status, 0);
  const { anchor, records } = readTrace(directory);
  assert.equal(records.length, 1);
  assert.equal(records[0].outcome, 'cancelled');
  assert.equal(records[0].events[0].bytes, 41);
  const next = createThinkingStream({ directory, expected: anchor });
  assert.deepEqual(next.status().anchor, anchor);
  assert.equal(next.close().count, 2);
});

test('exclusive writer, verified restart, expected prefix, rollback and partial-tail detection', t => {
  const directory = fixture(t);
  const trace = createThinkingStream({ directory });
  held(() => createThinkingStream({ directory }));
  trace.push(2);
  const prefix = trace.flush();
  const before = readFileSync(pathOf(directory));
  const final = trace.close();
  held(() => readTrace(directory, { ...final, head: prefix.head }));
  const restart = createThinkingStream({ directory, expected: prefix });
  assert.deepEqual(restart.status().anchor, final);
  restart.close('held');
  writeFileSync(pathOf(directory), before);
  held(() => readTrace(directory, final));
  held(() => createThinkingStream({ directory, expected: final }));
  appendFileSync(pathOf(directory), '{"synthetic"');
  const corrupt = readFileSync(pathOf(directory));
  held(() => createThinkingStream({ directory, expected: prefix }));
  assert.deepEqual(readFileSync(pathOf(directory)), corrupt);
});

test('edited counters, added fields, duplicate keys and excessive input lines are rejected', t => {
  const directory = fixture(t);
  const trace = createThinkingStream({ directory });
  trace.push(5);
  trace.close();
  const original = readFileSync(pathOf(directory), 'utf8');
  for (const bad of [
    original.replace('"bytes":5', '"bytes":6'),
    original.replace('{', '{"extra":"synthetic-marker",'),
    original.replace('{', '{"v":1,'),
    ' '.repeat(1024) + original,
  ]) {
    writeFileSync(pathOf(directory), bad);
    held(() => readTrace(directory));
    held(() => createThinkingStream({ directory }));
  }
});

test('invalid values and caller-selected filenames cannot reach disk or errors', t => {
  const directory = fixture(t);
  for (const option of [
    { directory, filename: '../synthetic-marker' },
    { directory: '.' }, { directory: directory + sep + '..' + sep + 'synthetic-marker' },
    { directory: directory + '\0' }, { directory: join(directory, 'synthetic-marker') },
  ]) held(() => createThinkingStream(option));
  const trace = createThinkingStream({ directory });
  try {
    for (const value of [null, NaN, Infinity, -1, 0.5, 2 ** 53, {}, Symbol('synthetic-marker')]) {
      held(() => trace.push(value));
      held(() => trace.push(0, value));
      held(() => trace.close(value));
    }
    held(() => trace.push(1, 'synthetic-marker'));
    held(() => trace.close('synthetic-marker'));
    assert.equal(trace.status().pendingChunks, 0);
    trace.push(Number.MAX_SAFE_INTEGER);
    held(() => trace.push(1));
    assert.equal(trace.status().pendingChunks, 1);
  } finally { trace.close('held'); }
});

test('directory links, file aliases and orphaned lock sidecars fail closed', t => {
  const directory = fixture(t);
  const alias = join(fixture(t), 'alias');
  symlinkSync(directory, alias, process.platform === 'win32' ? 'junction' : 'dir');
  held(() => createThinkingStream({ directory: alias }));
  for (const file of ['trace.ndjson', 'trace.owner', 'trace.owner-wal']) {
    const target = fixture(t);
    const path = join(target, file);
    writeFileSync(path, '', { mode: 0o600 });
    if (!file.endsWith('-wal')) linkSync(path, join(directory, file));
    held(() => createThinkingStream({ directory: target }));
    assert.equal(readFileSync(path).length, 0);
  }
});

test('flush acknowledges only a successful sync and timer faults hold the writer', t => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const directory = fixture(t);
  const trace = createThinkingStream({ directory });
  const original = fs.fsyncSync;
  let syncs = 0;
  try {
    fs.fsyncSync = fd => {
      if (++syncs === 2) throw new Error('synthetic-marker');
      original(fd);
    };
    syncBuiltinESMExports();
    trace.push(3);
    const anchor = trace.flush();
    assert.equal(syncs, 1);
    trace.push(7);
    t.mock.timers.tick(250);
    assert.equal(syncs, 2);
    assert.equal(trace.status().state, 'failed');
    assert.deepEqual(trace.status().anchor, anchor);
    held(() => trace.push(1));
    held(() => trace.close());
  } finally {
    fs.fsyncSync = original;
    syncBuiltinESMExports();
    if (trace.status().state === 'open') trace.close('cancelled');
  }
});
