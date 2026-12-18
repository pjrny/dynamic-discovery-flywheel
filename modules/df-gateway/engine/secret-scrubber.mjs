// Project onto a closed data vocabulary. No free text, caller-supplied
// field names or fragments are eligible for a log, even across calls.
import { types } from 'node:util';

export const REDACTED = '[REDACTED]';
export const categories = Object.freeze(['input', 'output', 'tool', 'other']);
export const outcomes = Object.freeze(['ok', 'error', 'cancelled', 'timeout', 'held']);

const counts = ['bytes', 'chunks', 'count', 'attempts', 'elapsed_ms', 'duration_ms', 'at_ms'];
const allowed = {
  category: value => categories.includes(value),
  outcome: value => outcomes.includes(value),
  ...Object.fromEntries(counts.map(key => [key, value => Number.isSafeInteger(value) && value >= 0])),
  statusCode: value => Number.isInteger(value) && value >= 100 && value <= 599,
  retryable: value => typeof value === 'boolean',
};

// Reject proxies before reflection. Never invoke getters, iterators,
// coercion hooks, toJSON or a caller-provided inspection function.
export function scrubLog(value) {
  if (!value || typeof value !== 'object' || types.isProxy(value)) return REDACTED;
  const proto = Object.getPrototypeOf(value);
  if (proto !== Object.prototype && proto !== null) return REDACTED;

  const safe = Object.create(null);
  for (const [key, accepts] of Object.entries(allowed)) {
    const field = Object.getOwnPropertyDescriptor(value, key);
    if (field?.enumerable && Object.hasOwn(field, 'value') && accepts(field.value)) {
      safe[key] = field.value;
    }
  }
  return Object.keys(safe).length ? Object.freeze(safe) : REDACTED;
}

export const scrub = scrubLog;
