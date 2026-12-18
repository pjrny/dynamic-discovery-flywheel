// Canonical JSON for controller interchange. See ENCODING.md for numeric policy.
import { createHash } from 'node:crypto';
import { types } from 'node:util';

function requireValue(ok) {
  if (!ok) throw new TypeError('Unsupported canonical JSON value');
}

function quote(text) {
  requireValue(text.isWellFormed());
  return JSON.stringify(text);
}

function dataProperty(object, key) {
  const field = Object.getOwnPropertyDescriptor(object, key);
  requireValue(field?.enumerable && Object.hasOwn(field, 'value'));
  return field.value;
}

function encode(value, wide) {
  const parents = new Set();
  function write(item) {
    if (typeof item === 'string') return quote(item);
    if (item === null || typeof item === 'boolean') return JSON.stringify(item);
    if (typeof item === 'number') {
      requireValue(Number.isFinite(item));
      requireValue(wide || !Number.isInteger(item) || Number.isSafeInteger(item));
      return JSON.stringify(item);
    }
    requireValue(typeof item === 'object' && !types.isProxy(item));
    requireValue(parents.size < 128 && !parents.has(item));
    parents.add(item);
    const proto = Object.getPrototypeOf(item);
    const keys = Reflect.ownKeys(item);
    let result;
    if (Array.isArray(item)) {
      requireValue(proto === Array.prototype && keys.length === item.length + 1);
      const elements = [];
      for (let i = 0; i < item.length; i++) {
        elements.push(write(dataProperty(item, String(i))));
      }
      result = '[' + elements.join(',') + ']';
    } else {
      requireValue(proto === Object.prototype || proto === null);
      requireValue(keys.every(key => typeof key === 'string'));
      // Assemble directly. Stringifying a sorted object reorders array-index keys.
      const fields = keys.sort().map(key => quote(key) + ':' + write(dataProperty(item, key)));
      result = '{' + fields.join(',') + '}';
    }
    parents.delete(item);
    return result;
  }
  return write(value);
}

function decode(text, wide) {
  requireValue(typeof text === 'string');
  let value;
  try {
    value = JSON.parse(text);
  } catch {
    throw new SyntaxError('Invalid JSON');
  }
  // A collapsed duplicate, rounded number, alternate escape or whitespace cannot
  // round-trip to identical canonical text. Never hand the parsed value out first.
  if (encode(value, wide) !== text) throw new SyntaxError('Noncanonical JSON');
  return value;
}

function digest(text) {
  return createHash('sha256').update(text, 'utf8').digest('hex');
}

export const canonical = value => encode(value, false);
export const parse = text => decode(text, false);
export const sha = value => digest(canonical(value));

// Isolate full binary64 formatting from the default controller policy.
export const binary64 = Object.freeze({
  canonical: value => encode(value, true),
  parse: text => decode(text, true),
  sha: value => digest(encode(value, true)),
});
