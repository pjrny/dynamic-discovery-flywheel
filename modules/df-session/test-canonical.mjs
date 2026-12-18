import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { canonical, parse, sha, binary64 } from './canonical.mjs';

const samples = [
  [null, 'null'], [true, 'true'], [false, 'false'], [-0, '0'],
  [Number.MIN_VALUE, '5e-324'], [1.2e-7, '1.2e-7'], [-1e-6, '-0.000001'],
  [1.2345678901234567e-5, '0.000012345678901234568'],
  [9007199254740991, '9007199254740991'], [-9007199254740991, '-9007199254740991'],
  ['\b\t\n\f\r\u000f"\\/', '"\\b\\t\\n\\f\\r\\u000f\\"\\\\/"'],
  ['\u2028\u2029', '"\u2028\u2029"'],
  [{ 2: 1, 10: 0 }, '{"10":0,"2":1}'],
  [{ '\ue000': 'z', '😀': [true, null], '\r': 'a', '€': 2 },
   '{"\\r":"a","€":2,"😀":[true,null],"\ue000":"z"}'],
  [{ é: 1, 'e\u0301': 2 }, '{"e\u0301":2,"é":1}'],
  [{ ['__proto__']: 3, nested: [{ z: 1, a: 2 }] }, '{"__proto__":3,"nested":[{"a":2,"z":1}]}'],
];
const wide = [
  [2 ** 53, '9007199254740992'], [1e20, '100000000000000000000'],
  [1e21, '1e+21'], [-1e30, '-1e+30'], [Number.MAX_VALUE, '1.7976931348623157e+308'],
];
const bad = [
  '', ' 1', '1\n', '\ufeff{}', '[] ', '-0', '0.0', '1e-06', '1e+0', '1e-999',
  '1e309', 'NaN', 'Infinity', '-Infinity', '1.0000000000000001', '9007199254740993',
  '"\\u0061"', '"\\/"', '"\\ud800"', '"\udfff"', '{"\\udc00":1}',
  '{"z":1,"a":2}', '{"x":1,"x":1}', '{"x":[{"a":1,"\\u0061":2}]}',
  '[1,]', '[false,null, true]', '['.repeat(129) + ']'.repeat(129),
];

test('canonical strings, UTF-16 order, escaping and digests', () => {
  for (const [value, expected] of samples) {
    assert.equal(canonical(value), expected);
    assert.equal(canonical(parse(expected)), expected);
  }
  assert.equal(sha({}), '44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a');
  assert.notEqual(sha('é'), sha('e\u0301'));
  assert.equal(sha(-0), sha(0));
  const shared = Object.create(null);
  assert.equal(canonical([shared, shared]), '[{},{}]');
});

test('unsafe integral values require explicit binary64 handling', () => {
  for (const [value, expected] of wide) {
    assert.throws(() => canonical(value));
    assert.throws(() => parse(expected));
    assert.equal(binary64.canonical(value), expected);
    assert.equal(binary64.parse(expected), value);
  }
});

test('malformed, duplicate, inexact and noncanonical texts fail closed', () => {
  for (const input of [...bad, undefined, Buffer.from('{}')]) {
    assert.throws(() => parse(input));
    assert.throws(() => binary64.parse(input));
  }
  const edge = '['.repeat(128) + ']'.repeat(128);
  assert.equal(canonical(parse(edge)), edge);
});

test('no coercions, callbacks, hidden keys, cycles or sparse arrays', () => {
  let invoked = false;
  const accessor = { get x() { invoked = true; return 1; } };
  const cyclic = [];
  cyclic.push(cyclic);
  for (const value of [
    NaN, Infinity, -Infinity, undefined, 1n, Symbol(), new Date(0), new Map(),
    accessor, { toJSON() { invoked = true; } }, Object.defineProperty({}, 'x', { value: 1 }),
    { [Symbol()]: 1 }, new Proxy({}, { ownKeys() { invoked = true; return []; } }),
    '\ud800', { '\udfff': false }, [undefined], Array(2), cyclic, Object.assign([], { x: 1 }),
  ]) {
    assert.throws(() => canonical(value));
    assert.throws(() => binary64.canonical(value));
  }
  assert.equal(invoked, false);
});

// Feed identical raw bits to both runtimes. No decimals cross the test harness
// before each implementation has independently formatted its value.
function vectors() {
  const hex = new Set();
  let seed = 131n;
  for (let i = 0; i < 4096; i++) {
    seed = BigInt.asUintN(64, seed * 6364136223846793005n + 1442695040888963407n);
    hex.add(seed.toString(16).padStart(16, '0'));
  }
  for (const base of [0, Number.MIN_VALUE, 1e-7, 1e-6, 0.1, 1, 2 ** 53, 1e16, 1e20,
                      1e21, 1e23, 1e30, Number.MAX_VALUE, -0, -1e-6, -1e21, -Infinity, NaN]) {
    const buf = Buffer.alloc(8);
    buf.writeDoubleBE(base);
    for (const offset of [-1n, 0n, 1n]) {
      hex.add(BigInt.asUintN(64, buf.readBigUInt64BE() + offset).toString(16).padStart(16, '0'));
    }
  }
  return [...hex];
}

const pythonCheck = String.raw`
import importlib.util, json, struct, sys
spec = importlib.util.spec_from_file_location("canonical", sys.argv[1])
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
batch = json.loads(sys.stdin.buffer.read())

def rejects(fn, value):
    try:
        fn(value)
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid input accepted")

cycle = []
cycle.append(cycle)
for api in [c, c.binary64]:
    for text in batch["bad"]:
        rejects(api.parse, text)
    for value in [b"abc", (1,), cycle, {3: 1}, "\ud800", {"\udfff": 1},
                  float("inf"), float("-inf"), float("nan"), 2**53+1]:
        rejects(api.canonical, value)
    rejects(api.parse, b"{}")
    edge = "[" * 128 + "]" * 128
    assert api.canonical(api.parse(edge)) == edge
for text in batch["wide"]:
    rejects(c.parse, text)
    assert c.binary64.canonical(c.binary64.parse(text)) == text
rejects(c.canonical, 2**53)

def encode(api, value):
    try:
        wire = api.canonical(value)
    except ValueError:
        return None
    assert api.canonical(api.parse(wire)) == wire
    return wire

out = {"samples": [[c.canonical(x), c.sha(x)] for x in batch["samples"]], "bits": []}
for bits in batch["bits"]:
    v = struct.unpack(">d", bytes.fromhex(bits))[0]
    out["bits"].append([encode(c, v), encode(c.binary64, v)])
sys.stdout.buffer.write(json.dumps(out, ensure_ascii=True).encode("ascii"))
`;

test('Python and Node agree on the wire, digests, rejection and double vectors', t => {
  const python = process.env.DDF_PYTHON;
  assert.ok(python, 'Set DDF_PYTHON to the Python 3.11+ executable');
  const bits = vectors();
  const batch = { samples: samples.map(([x]) => x), wide: wide.map(([, x]) => x), bad, bits };
  const modulePath = fileURLToPath(new URL('./canonical.py', import.meta.url));
  const child = spawnSync(python, ['-I', '-B', '-S', '-c', pythonCheck, modulePath], {
    input: JSON.stringify(batch), encoding: 'utf8', timeout: 20000, windowsHide: true,
  });
  assert.ifError(child.error);
  assert.equal(child.status, 0, child.stderr);
  const output = JSON.parse(child.stdout);
  assert.deepEqual(output.samples, batch.samples.map(x => [canonical(x), sha(x)]));
  assert.equal(output.bits.length, bits.length);
  bits.forEach((hex, i) => {
    const number = Buffer.from(hex, 'hex').readDoubleBE();
    const text = Number.isFinite(number) ? JSON.stringify(number) : null;
    const safe = !Number.isInteger(number) || Number.isSafeInteger(number);
    assert.deepEqual(output.bits[i], [safe ? text : null, text], hex);
  });
  t.diagnostic(bits.length + ' double bit patterns, including boundary neighbors');
});
