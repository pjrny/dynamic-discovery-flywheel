import assert from 'node:assert/strict';
import { mkdtempSync, realpathSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { sha } from '../../df-session/canonical.mjs';
import { openJournal } from '../../df-kernel/engine/journal.mjs';
import { openBudget } from '../engine/budget.mjs';

const configDigest = sha('synthetic campaign');
const route = sha('synthetic route'), other = sha('other route');
const request = (n, patch) => ({
  id: sha(['attempt', n]), requestDigest: sha(['request', n]), routeDigest: route,
  maxMicroUsd: 0, shadow: true, nowMs: 10, ...patch,
});
const result = (n, patch) => ({ id: sha(['attempt', n]), status: 'ok', costMicroUsd: 0, nowMs: 10, ...patch });

function options(t, patch) {
  const dir = realpathSync.native(mkdtempSync(join(tmpdir(), 'budget-test-')));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return { path: join(dir, 'synthetic.sqlite'), configDigest, budgetMicroUsd: 0, maxRequests: 50, ...patch };
}

async function withBudget(opts, use) {
  const b = openBudget(opts);
  try { await use(b); } finally { await b.close(); }
  assert.throws(() => b.snapshot(), /closed/);
}

function held(b, data, reason) {
  const before = b.snapshot();
  assert.deepEqual(b.reserve(data), { status: 'held', dispatch: false, reason });
  assert.deepEqual(b.snapshot(), before);
}

test('single writer, exact replay and route, input, cap and configuration conflicts', async t => {
  const opts = options(t);
  let expected;
  await withBudget(opts, async b => {
    assert.throws(() => openBudget(opts), /writer/);
    const r = request(1);
    assert.deepEqual(b.reserve(r), { status: 'reserved', dispatch: true });
    r.routeDigest = other;
    for (const patch of [{ routeDigest: other }, { requestDigest: sha('changed') },
      { maxMicroUsd: 1 }, { shadow: false }, { nowMs: 11 }]) {
      assert.throws(() => b.reserve(request(1, patch)), /conflict/);
    }
    assert.throws(() => b.settle(result(2)), /unknown/);
    assert.deepEqual(b.settle(result(1)), { status: 'settled' });
    assert.deepEqual(b.settle(result(1)), { status: 'duplicate' });
    assert.throws(() => b.settle(result(1, { costMicroUsd: 1 })), /conflict/);
    expected = await b.checkpoint();
    assert.equal(expected.count, 2);
    assert.equal(expected.manifestDigest, b.snapshot().manifestDigest);
    assert.equal(b.snapshot().configDigest, configDigest);
  });
  for (const patch of [{ configDigest: sha('changed') }, { budgetMicroUsd: 1 }, { maxRequests: 51 }]) {
    assert.throws(() => openBudget({ ...opts, ...patch }), /chain/);
  }
  assert.throws(() => openBudget({ ...opts, expected: { ...expected, head: sha('wrong') } }), /anchor/);
  await withBudget({ ...opts, expected }, b => {
    assert.deepEqual(b.reserve(request(1)), { status: 'duplicate', dispatch: false });
    assert.equal(b.settle(result(1)).status, 'duplicate');
  });
});

test('an active checkpoint prevents dispatch and settlement until the append commits', async t => {
  await withBudget(options(t), async b => {
    const first = b.checkpoint();
    assert.throws(() => b.reserve(request(1)), /checkpoint-active/);
    assert.equal(b.snapshot().attempts, 0);
    assert.equal((await first).count, 0);
    assert.equal(b.reserve(request(1)).dispatch, true);
    const second = b.checkpoint();
    assert.throws(() => b.settle(result(1)), /checkpoint-active/);
    assert.equal(b.snapshot().outstanding, 1);
    assert.equal((await second).count, 1);
    assert.equal(b.settle(result(1)).status, 'settled');
  });
});

test('unfinished work holds money and a request across restart, including a suffix after a saved prefix', async t => {
  const opts = options(t, { budgetMicroUsd: 10, maxRequests: 3 });
  const first = request(1, { maxMicroUsd: 7 });
  let prefix;
  await withBudget(opts, async b => {
    assert.equal(b.reserve(first).dispatch, true);
    prefix = await b.checkpoint();
    held(b, request(2, { maxMicroUsd: 4 }), 'budget');
    assert.equal(b.reserve(request(2, { maxMicroUsd: 3 })).dispatch, true);
    b.settle(result(2, { costMicroUsd: 2 }));
  });
  await withBudget({ ...opts, expected: prefix }, b => {
    const s = b.snapshot();
    assert.equal(s.attempts, 2);
    assert.equal(s.outstanding, 1);
    assert.equal(s.spentMicroUsd, 2);
    assert.equal(s.reservedMicroUsd, 7);
    assert.equal(s.remainingMicroUsd, 1);
    assert.equal(b.reserve(first).dispatch, false);
    held(b, request(3, { maxMicroUsd: 2 }), 'budget');
    b.settle(result(1, { status: 'timeout', costMicroUsd: 1 }));
    assert.equal(b.reserve(first).dispatch, false);
    assert.equal(b.reserve(request(3, { maxMicroUsd: 7 })).dispatch, true);
    assert.equal(b.snapshot().remainingMicroUsd, 0);
    held(b, request(4), 'requests');
  });
});

test('zero-spend campaign denies paid reservations and latches unexpected billing', async t => {
  const opts = options(t);
  await withBudget(opts, b => {
    held(b, request(1, { maxMicroUsd: 1 }), 'budget');
    assert.equal(b.reserve(request(1)).dispatch, true);
    b.settle(result(1, { costMicroUsd: 1 }));
    assert.equal(b.snapshot().spentMicroUsd, 1);
    assert.equal(b.snapshot().overrun, true);
    assert.equal(b.snapshot().shadowHalted, true);
  });
  await withBudget(opts, b => held(b, request(2, { shadow: false }), 'billing'));
  await withBudget(options(t, { maxRequests: 0 }), b => held(b, request(1), 'requests'));
});

test('unknown cost holds the ceiling, accepts pending settlements and never grants a second dispatch', async t => {
  const opts = options(t, { budgetMicroUsd: 100 });
  await withBudget(opts, b => {
    b.reserve(request(1, { maxMicroUsd: 8 }));
    b.reserve(request(2, { maxMicroUsd: 9 }));
    b.settle(result(1, { status: 'timeout', costMicroUsd: null }));
    assert.equal(b.snapshot().billingUncertain, true);
    assert.equal(b.snapshot().reservedMicroUsd, 17);
    assert.equal(b.snapshot().remainingMicroUsd, 0);
    b.settle(result(2, { status: 'uncertain', costMicroUsd: 3 }));
    assert.equal(b.snapshot().reservedMicroUsd, 14);
    assert.equal(b.snapshot().spentMicroUsd, 3);
    assert.equal(b.snapshot().outstanding, 0);
  });
  await withBudget(opts, b => {
    assert.equal(b.snapshot().circuitOpen, true);
    held(b, request(3), 'billing');
    assert.equal(b.reserve(request(1, { maxMicroUsd: 8 })).dispatch, false);
  });
});

test('a single reservation overrun stops even with spare funds, huge final bills retain exact totals', async t => {
  await withBudget(options(t, { budgetMicroUsd: Number.MAX_SAFE_INTEGER }), b => {
    b.reserve(request(1, { maxMicroUsd: 1 }));
    b.reserve(request(2, { maxMicroUsd: Number.MAX_SAFE_INTEGER - 1 }));
    b.settle(result(1, { costMicroUsd: 2 }));
    assert.equal(b.snapshot().overrun, true);
    held(b, request(3), 'billing');
    b.settle(result(2, { costMicroUsd: Number.MAX_SAFE_INTEGER - 1 }));
    assert.equal(b.snapshot().spentMicroUsd, null);
    assert.equal(b.snapshot().spentMicroUsdExact, '9007199254740992');
  });
});

test('429 cooldown survives restart, never shortens, leaves other routes open and requires a new ID', async t => {
  const opts = options(t);
  await withBudget(opts, b => {
    b.reserve(request(1));
    b.reserve(request(2));
    b.settle(result(1, { status: 'rate_limited', retryAfterMs: 60 }));
    b.settle(result(2, { status: 'rate_limited', nowMs: 20, retryAfterMs: 5 }));
    assert.equal(b.snapshot().cooldowns[route], 70);
    b.snapshot().cooldowns[route] = 0;
    held(b, request(3, { nowMs: 69 }), 'cooldown');
    assert.equal(b.reserve(request(4, { routeDigest: other, nowMs: 30 })).dispatch, true);
  });
  await withBudget(opts, b => {
    assert.equal(b.reserve(request(1)).dispatch, false);
    held(b, request(3, { nowMs: 69 }), 'cooldown');
    assert.equal(b.reserve(request(3, { nowMs: 70 })).dispatch, true);
    assert.deepEqual(b.snapshot().cooldowns, {});
    b.settle(result(3, { status: 'rate_limited', nowMs: 70 }));
    held(b, request(5, { nowMs: 90000 }), 'cooldown');
    assert.equal(b.snapshot().cooldowns[route], null);
  });
});

function complete(b, n, status, shadow = true) {
  assert.equal(b.reserve(request(n, { shadow })).dispatch, true);
  assert.equal(b.settle(result(n, { status })).status, 'settled');
}

test('strict rolling schema threshold excludes main traffic, drops old events and latches on restart', async t => {
  const opts = options(t);
  await withBudget(opts, b => {
    complete(b, 1, 'schema_failure');
    complete(b, 2, 'timeout', false);
    for (let n = 3; n <= 21; n++) complete(b, n, 'ok');
    assert.deepEqual(b.snapshot().shadowWindow, { count: 20, schemaFailures: 1, timeouts: 0 });
    assert.equal(b.snapshot().shadowHalted, false);
    complete(b, 22, 'schema_failure');
    assert.equal(b.snapshot().shadowHalted, false);
    complete(b, 23, 'schema_failure');
    assert.equal(b.snapshot().shadowHalted, true);
    held(b, request(24), 'shadow');
    complete(b, 24, 'ok', false);
  });
  await withBudget(opts, b => held(b, request(25), 'shadow'));
});

test('one timeout in twenty shadow completions halts, safety halts immediately', async t => {
  await withBudget(options(t), b => {
    complete(b, 1, 'timeout');
    for (let n = 2; n <= 19; n++) complete(b, n, 'ok');
    assert.equal(b.snapshot().shadowHalted, false);
    complete(b, 20, 'ok');
    held(b, request(21), 'shadow');
  });
  await withBudget(options(t), b => {
    complete(b, 1, 'safety');
    held(b, request(2), 'shadow');
    assert.equal(b.snapshot().circuitOpen, false);
  });
});

test('malformed, negative, unbounded, backward and unknown fields cannot change accounting', async t => {
  const opts = options(t);
  for (const n of [null, -1, 0.1, '0', NaN, Infinity, Number.MAX_SAFE_INTEGER + 1]) {
    assert.throws(() => openBudget({ ...opts, maxRequests: n }));
    assert.throws(() => openBudget({ ...opts, budgetMicroUsd: n }));
  }
  assert.throws(() => openBudget({ ...opts, unlimited: true }));
  assert.throws(() => openBudget({ ...opts, configDigest: '0'.repeat(64) }));
  await withBudget(opts, async b => {
    b.reserve(request(1));
    const before = b.snapshot();
    for (const patch of [{ nowMs: 9 }, { id: 'not-an-id' }, { shadow: 1 }, { maxMicroUsd: -1 },
      { maxMicroUsd: Infinity }, { requestDigest: '' }, { routeDigest: '0'.repeat(64) }, { extra: 'x' }]) {
      assert.throws(() => b.reserve(request(2, patch)));
    }
    for (const patch of [{ nowMs: 9 }, { status: 'unknown' }, { costMicroUsd: -1 },
      { costMicroUsd: 1.1 }, { costMicroUsd: Infinity }, { retryAfterMs: 1 }, { extra: 'x' },
      { status: 'rate_limited', retryAfterMs: 0 }, { status: 'rate_limited', retryAfterMs: Number.MAX_SAFE_INTEGER }]) {
      assert.throws(() => b.settle(result(1, patch)));
    }
    assert.deepEqual(b.snapshot(), before);
    assert.equal((await b.checkpoint()).count, 1);
  });
});

test('a valid journal chain cannot bypass semantic replay checks', async t => {
  const opts = options(t);
  const { manifestDigest } = await openBudget(opts).close();
  const j = openJournal({ path: opts.path, manifestDigest });
  try {
    j.append({ id: 'event-1', payload: { op: 'reserve', data: request(1, { maxMicroUsd: 1 }) } });
  } finally { await j.close(); }
  assert.throws(() => openBudget(opts), /history/);
});
