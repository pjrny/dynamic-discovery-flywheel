// One local campaign per durable journal. A reservation is the only dispatch grant.
import { openJournal } from '../../df-kernel/engine/journal.mjs';
import { canonical, parse, sha } from '../../df-session/canonical.mjs';

const outcomes = new Set(['ok', 'schema_failure', 'timeout', 'rate_limited', 'error', 'uncertain', 'safety']);
const amount = n => Number.isSafeInteger(n) && n >= 0;
const pin = v => typeof v === 'string' && /^[0-9a-f]{64}$/.test(v) && new Set(v).size > 1;
const copy = value => parse(canonical(value));

function need(ok, code) {
  if (!ok) throw new Error(`budget-${code}`);
}

function fields(value, names, optional) {
  need(value && typeof value === 'object' && !Array.isArray(value) &&
    names.every(k => Object.hasOwn(value, k)) &&
    Object.keys(value).every(k => names.includes(k) || k === optional), 'fields');
}

function validate(op, data) {
  if (op === 'reserve') {
    fields(data, ['id', 'routeDigest', 'requestDigest', 'maxMicroUsd', 'shadow', 'nowMs']);
    need(pin(data.routeDigest) && pin(data.requestDigest), 'pin');
    need(amount(data.maxMicroUsd) && typeof data.shadow === 'boolean', 'reservation');
  } else {
    need(op === 'settle', 'operation');
    fields(data, ['id', 'status', 'costMicroUsd', 'nowMs'], 'retryAfterMs');
    need(outcomes.has(data.status) && (data.costMicroUsd === null || amount(data.costMicroUsd)), 'outcome');
    if (Object.hasOwn(data, 'retryAfterMs')) {
      need(data.status === 'rate_limited' && amount(data.retryAfterMs) && data.retryAfterMs > 0 &&
        amount(data.nowMs + data.retryAfterMs), 'cooldown');
    }
  }
  need(pin(data.id) && amount(data.nowMs), 'identity');
}

export function openBudget(options) {
  const settings = copy(options);
  fields(settings, ['path', 'configDigest', 'budgetMicroUsd', 'maxRequests'], 'expected');
  const { path, configDigest, budgetMicroUsd, maxRequests, expected = null } = settings;
  need(pin(configDigest) && amount(budgetMicroUsd) && amount(maxRequests) &&
    Number.isSafeInteger(2 * maxRequests), 'configuration');
  const manifestDigest = sha(['df-gateway-budget/1', configDigest, budgetMicroUsd, maxRequests]);
  const journal = openJournal({ path, manifestDigest, expected });
  const attempts = new Map(), cooldowns = new Map(), recent = [];
  let count = 0, now = 0, settled = 0, reserved = 0, spent = 0n;
  let overrun = false, billingUncertain = false, shadowStop = false;

  const circuitOpen = () => overrun || billingUncertain;
  const remaining = () => circuitOpen() ? 0 : budgetMicroUsd - reserved - Number(spent);
  const window = () => ({
    count: recent.length,
    schemaFailures: recent.filter(s => s === 'schema_failure').length,
    timeouts: recent.filter(s => s === 'timeout').length,
  });

  function blocked({ routeDigest, maxMicroUsd, shadow, nowMs }) {
    if (circuitOpen()) return 'billing';
    if (shadow && shadowStop) return 'shadow';
    if (attempts.size >= maxRequests) return 'requests';
    if (maxMicroUsd > remaining()) return 'budget';
    const until = cooldowns.get(routeDigest);
    if (until === null || (until !== undefined && nowMs < until)) return 'cooldown';
  }

  function finish(record, data) {
    const { routeDigest, shadow, maxMicroUsd } = record.reserve;
    const { status, costMicroUsd, nowMs, retryAfterMs } = data;
    const known = costMicroUsd ?? 0;
    const uncertain = status === 'uncertain' || costMicroUsd === null;
    spent += BigInt(known);
    reserved -= uncertain ? Math.min(known, maxMicroUsd) : maxMicroUsd;
    billingUncertain ||= uncertain;
    overrun ||= known > maxMicroUsd;
    if (status === 'rate_limited') {
      const previous = cooldowns.get(routeDigest);
      // A second in-flight response cannot shorten a previously observed hold.
      cooldowns.set(routeDigest, previous === null || retryAfterMs === undefined
        ? null : Math.max(previous ?? 0, nowMs + retryAfterMs));
    }
    if (status === 'safety') shadowStop = true;
    if (shadow) {
      recent.push(status);
      if (recent.length > 20) recent.shift();
      const { count, schemaFailures, timeouts } = window();
      if (count === 20 && (100 * schemaFailures > 5 * count || 100 * timeouts > 3 * count)) {
        shadowStop = true;
      }
    }
    record.settle = data;
    settled++;
  }

  // Live and replayed events pass through the same state machine. Only a
  // newly committed reservation can authorize the caller's external effect.
  function apply(op, data, replay = false) {
    validate(op, data);
    const record = attempts.get(data.id);
    if (record?.[op]) {
      need(!replay && canonical(record[op]) === canonical(data), 'conflict');
      return op === 'reserve' ? { status: 'duplicate', dispatch: false } : { status: 'duplicate' };
    }
    need(data.nowMs >= now, 'time');
    if (op === 'reserve') {
      const reason = blocked(data);
      if (reason) {
        need(!replay, 'history');
        return { status: 'held', dispatch: false, reason };
      }
    } else {
      need(record, 'unknown');
    }
    if (!replay) {
      const ack = journal.append({ id: `event-${count + 1}`, payload: { op, data } });
      need(!ack.duplicate && ack.seq === count + 1, 'sequence');
    }
    count++;
    now = data.nowMs;
    if (op === 'reserve') {
      attempts.set(data.id, { reserve: data });
      reserved += data.maxMicroUsd;
      return { status: 'reserved', dispatch: true };
    }
    finish(record, data);
    return { status: 'settled' };
  }

  try {
    const tip = journal.verify();
    need(tip.count <= 2 * maxRequests, 'history');
    for (let seq = 1; seq <= tip.count; seq++) {
      const event = journal.lookup(`event-${seq}`);
      need(event?.seq === seq, 'sequence');
      fields(event.payload, ['op', 'data']);
      apply(event.payload.op, event.payload.data, true);
    }
  } catch (error) {
    journal.close().catch(() => {});
    throw error;
  }

  function submit(op, value) {
    journal.settings(); // Also reject reads after close, external changes or a failed checkpoint.
    return apply(op, copy(value));
  }

  function snapshot() {
    journal.settings();
    const safe = spent <= BigInt(Number.MAX_SAFE_INTEGER);
    return {
      manifestDigest, configDigest, budgetMicroUsd, maxRequests,
      attempts: attempts.size, settled, outstanding: attempts.size - settled,
      spentMicroUsd: safe ? Number(spent) : null, spentMicroUsdExact: String(spent),
      reservedMicroUsd: reserved, remainingMicroUsd: remaining(),
      overrun, billingUncertain, circuitOpen: circuitOpen(),
      shadowHalted: shadowStop || circuitOpen(), shadowWindow: window(),
      cooldowns: Object.fromEntries([...cooldowns].filter(([, until]) => until === null || until > now)),
    };
  }

  return Object.freeze({
    reserve: data => submit('reserve', data),
    settle: data => submit('settle', data),
    seen(id,requestDigest) {
      journal.settings()
      need(pin(id) && pin(requestDigest), 'identity')
      const record=attempts.get(id)
      if (record) need(record.reserve.requestDigest===requestDigest, 'conflict')
      return !!record
    },
    snapshot,
    checkpoint: journal.checkpoint,
    close: journal.close,
  });
}
